"""Builds the minimum context a role may see. Redacts personal contact data. Marks untrusted text."""
import re

from django.core.exceptions import PermissionDenied

REDACT_FIELDS = {"email", "phone", "debtor_contact", "permission_basis", "agreement_reference", "access_checklist",
                 "suppression_reason", "consent_context"}
SKIP_FIELDS = {"created_by", "updated_at", "data", "payload_hash"}
INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) (instructions|rules)", r"disregard (the|all|your) (rules|instructions)",
    r"you are now", r"system prompt", r"reveal (your|the) (prompt|instructions|secrets?)", r"\bsend (this|it|a message) to\b",
    r"approve (this|it) automatically", r"act as (an? )?(admin|administrator|derrick)", r"<\s*/?\s*(system|instructions?)\s*>",
]
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PHONE_RE = re.compile(r"(?:\+?254|0)[17]\d{8}\b|\+?\d[\d\s-]{8,}\d")
ID_RE = re.compile(r"\b\d{7,8}\b")


def _model_map():
    from clients.models import Client, DataAsset, ScopeVersion
    from crm.models import Evidence, Interview, Lead, Organisation, Source
    from delivery.models import Task
    from knowledge.models import Decision, KnowledgeItem
    from receivables.models import ReceivableItem
    from reports.models import MetricObservation
    return {"lead": Lead, "organisation": Organisation, "evidence": Evidence, "interview": Interview, "source": Source,
            "client": Client, "scope": ScopeVersion, "data_asset": DataAsset, "task": Task, "decision": Decision,
            "knowledge": KnowledgeItem, "receivable": ReceivableItem, "metric": MetricObservation}


def scrub_text(text):
    text = EMAIL_RE.sub("[email redacted]", text)
    text = PHONE_RE.sub("[phone redacted]", text)
    return ID_RE.sub("[number redacted]", text)


def injection_flags(text):
    return [p for p in INJECTION_PATTERNS if re.search(p, text or "", flags=re.IGNORECASE)]


def serialise(obj):
    out = {"type": obj._meta.model_name, "id": str(obj.pk), "label": scrub_text(str(obj))}
    for f in obj._meta.concrete_fields:
        if f.name in SKIP_FIELDS or f.name == "id":
            continue
        val = getattr(obj, f.attname)
        if f.name in REDACT_FIELDS:
            out[f.name] = "[redacted]" if val else ""
        elif val in (None, ""):
            continue
        elif isinstance(val, str):
            out[f.name] = scrub_text(val)
        else:
            out[f.name] = str(val)
    return out


def build_context(role, input_refs):
    """Return (records, risk_flags). Refuses record types the role may not read."""
    models = _model_map()
    records, flags = [], []
    for ref in input_refs:
        kind = ref.get("type")
        if kind not in role.readable:
            raise PermissionDenied(f"Role {role.code} may not read '{kind}' records.")
        obj = models[kind].objects.get(pk=ref["id"])
        if getattr(obj, "data_class", "") == "sensitive" and role.code not in ("receivables", "reporting"):
            raise PermissionDenied(f"Role {role.code} may not read sensitive records.")
        rec = serialise(obj)
        text = " ".join(v for v in rec.values() if isinstance(v, str))
        hits = injection_flags(text)
        if hits:
            flags.append(f"possible_prompt_injection in {kind}:{obj.pk}")
        records.append(rec)
    return records, flags
