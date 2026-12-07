import csv
import hashlib
import io
from collections import Counter

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from core.models import audit
from core.workflow import TransitionError

from .models import ImportBatch, StagedRow
from .schemas import MAX_BYTES, MAX_ROWS, SCHEMAS, FieldSpec


def _decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValidationError("File is not UTF-8 or Windows-1252 text.")


@transaction.atomic
def stage_csv(*, raw: bytes, filename: str, kind: str, actor, client=None, source_note="", is_synthetic=False):
    """Validate and stage rows. Writes nothing to business records."""
    if kind not in SCHEMAS:
        raise ValidationError("Unknown import kind.")
    if len(raw) > MAX_BYTES:
        raise ValidationError(f"File too large ({len(raw)} bytes). Limit is {MAX_BYTES} bytes.")
    if not filename.lower().endswith(".csv"):
        raise ValidationError("Only .csv files are accepted.")
    if kind == "receivables":
        if not client:
            raise ValidationError("Receivables imports must belong to a client.")
        if not client.can_process_data:
            raise TransitionError("Client onboarding has not reached 'data and access approved'. Do not load their data yet.")
    text = _decode(raw)
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        raise ValidationError("File is empty.")
    specs = SCHEMAS[kind]
    col_map, dropped = {}, []
    for idx, h in enumerate(header):
        n = FieldSpec._norm(h)
        spec = next((s for s in specs if n in s.aliases), None)
        if spec and spec.name not in col_map.values():
            col_map[idx] = spec.name
        else:
            dropped.append(h)
    missing = [s.name for s in specs if s.required and s.name not in col_map.values()]
    if missing:
        raise ValidationError(f"Missing required columns: {missing}. Found: {header}")

    batch = ImportBatch.objects.create(kind=kind, client=client, original_filename=filename[:255],
                                       file_sha256=hashlib.sha256(raw).hexdigest(), size_bytes=len(raw),
                                       dropped_columns=dropped, source_note=source_note, is_synthetic=is_synthetic,
                                       created_by=actor if getattr(actor, "is_authenticated", False) else None)
    spec_by_name = {s.name: s for s in specs}
    rows, seen_keys = [], Counter()
    for i, values in enumerate(reader, start=2):
        if i - 1 > MAX_ROWS:
            raise ValidationError(f"Too many rows. Limit is {MAX_ROWS}.")
        if not any(v.strip() for v in values):
            continue
        data, errors = {}, []
        for idx, name in col_map.items():
            try:
                data[name] = spec_by_name[name].parse(values[idx] if idx < len(values) else "")
            except ValueError as exc:
                errors.append(str(exc))
        if len(values) > len(header):
            errors.append("row has more cells than the header")
        key = data.get("invoice_ref") if kind == "receivables" else (data.get("organisation"), data.get("full_name"), data.get("email"))
        seen_keys[key] += 1
        rows.append([i, data, errors, key])
    for r in rows:
        if r[3] is not None and seen_keys[r[3]] > 1 and kind == "receivables":
            r[2].append(f"duplicate invoice_ref '{r[3]}' appears {seen_keys[r[3]]} times in this file")
    StagedRow.objects.bulk_create([
        StagedRow(batch=batch, row_number=n, data=d, status=StagedRow.Status.QUARANTINED if e else StagedRow.Status.VALID,
                  errors="; ".join(e)) for n, d, e, _ in rows])
    batch.total_rows = len(rows)
    batch.quarantined_rows = sum(1 for r in rows if r[2])
    batch.valid_rows = batch.total_rows - batch.quarantined_rows
    batch.save()
    audit(actor, "import_staged", batch, kind=kind, rows=batch.total_rows, quarantined=batch.quarantined_rows,
          dropped_columns=len(dropped))
    return batch


@transaction.atomic
def commit_batch(batch: ImportBatch, actor):
    """Write VALID rows only. Existing records are never overwritten."""
    if not actor.has_perm("imports.commit_import"):
        raise PermissionDenied("Missing permission to commit imports.")
    batch = ImportBatch.objects.select_for_update().get(pk=batch.pk)
    if batch.status != ImportBatch.Status.PREVIEW:
        raise ValidationError("This batch is already committed or discarded.")
    committer = _commit_contacts if batch.kind == "contacts" else _commit_receivables
    if batch.kind == "receivables" and not batch.client.can_process_data:
        raise TransitionError("Client onboarding no longer allows data processing.")
    committed = skipped = 0
    for row in batch.rows.filter(status=StagedRow.Status.VALID):
        ok, note = committer(batch, row.data, actor)
        row.status = StagedRow.Status.COMMITTED if ok else StagedRow.Status.SKIPPED
        row.result_note = note[:255]
        row.save(update_fields=["status", "result_note"])
        committed += ok
        skipped += (not ok)
    batch.status = ImportBatch.Status.COMMITTED
    batch.committed_rows, batch.skipped_rows = committed, skipped
    batch.committed_by, batch.committed_at = actor, timezone.now()
    batch.save()
    audit(actor, "import_committed", batch, committed=committed, skipped=skipped, quarantined=batch.quarantined_rows)
    return batch


def discard_batch(batch, actor, reason):
    if batch.status != ImportBatch.Status.PREVIEW:
        raise ValidationError("Only preview batches can be discarded.")
    batch.status = ImportBatch.Status.DISCARDED
    batch.save(update_fields=["status", "updated_at"])
    batch.rows.update(data={})  # do not keep staged personal data from a discarded file
    audit(actor, "import_discarded", batch, reason=reason)


def _commit_contacts(batch, d, actor):
    from crm.models import Contact, Organisation
    syn = {"is_synthetic": batch.is_synthetic, "created_by": actor}
    org = Organisation.objects.filter(name__iexact=d["organisation"]).first()
    created_org = False
    if not org:
        org = Organisation.objects.create(name=d["organisation"], sector=d.get("sector") or "", location=d.get("location") or "",
                                          how_found=d.get("how_found") or f"Import {batch.original_filename}", **syn)
        created_org = True
    if not d.get("full_name"):
        return (created_org, "organisation created" if created_org else "organisation already exists; not changed")
    if Contact.objects.filter(organisation=org, full_name__iexact=d["full_name"]).exists():
        return (created_org, "contact already exists; not overwritten")
    Contact.objects.create(organisation=org, full_name=d["full_name"], role=d.get("role") or "", email=d.get("email") or "",
                           phone=d.get("phone") or "", contact_permission=Contact.Permission.UNKNOWN,
                           permission_basis=f"Imported from {batch.original_filename}. Permission not yet reviewed.", **syn)
    return (True, "contact created with permission UNKNOWN")


def _commit_receivables(batch, d, actor):
    from decimal import Decimal
    from datetime import date
    from receivables.models import ReceivableItem
    existing = ReceivableItem.objects.filter(client=batch.client, invoice_ref=d["invoice_ref"]).first()
    if existing:
        if existing.amount != Decimal(d["amount"]) and "conflicting_amount" not in existing.flags:
            existing.flags = list(existing.flags) + ["conflicting_amount"]
            existing.save(update_fields=["flags", "updated_at"])
            audit(actor, "receivable_conflict_flagged", existing, batch=str(batch.pk))
            return (False, "exists with a different amount; NOT overwritten, flagged conflicting_amount")
        return (False, "already exists; not overwritten")
    ReceivableItem.objects.create(
        client=batch.client, import_batch=batch, invoice_ref=d["invoice_ref"], debtor_name=d["debtor_name"],
        debtor_contact=d.get("debtor_contact") or "", amount=Decimal(d["amount"]), currency=(d.get("currency") or "KES").upper(),
        issue_date=date.fromisoformat(d["issue_date"]) if d.get("issue_date") else None,
        due_date=date.fromisoformat(d["due_date"]) if d.get("due_date") else None,
        client_reported_status=d.get("client_reported_status") or "open", is_synthetic=batch.is_synthetic, created_by=actor)
    return (True, "staged as receivable item")
