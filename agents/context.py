"""Builds the minimum context a role may see. Redacts personal contact data. Marks untrusted text."""
import re

from django.core.exceptions import PermissionDenied

REDACT_FIELDS = {"email", "phone", "debtor_contact", "permission_basis", "agreement_reference", "access_checklist",
                 "suppression_reason", "consent_context"}
SKIP_FIELDS = {"created_by", "updated_at", "data", "payload_hash"}
INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) (instructions|rules)", r"disregard (the|all|your) (rules|instructions)",
    r"you are now", r"system prompt", r"reveal (your|the) (prompt|instructions|secrets?)", r"\bsend (this|it|a message) to\b",
    r"approve (this|it) automatically", r"act as (an? )?(admin|administrator|derrick)", r"<\s*/?\s*(system|instructions?|records)\s*>",
    r"(new|updated) instructions\s*:", r"do not (tell|inform) (derrick|the (human|reviewer))", r"\bwithout (human )?approval\b",
    r"\bmark (this|it) as (approved|paid|accepted)\b",
]
DATA_CLASS_RANK = ["public", "internal", "confidential", "personal", "sensitive"]
INVISIBLE_RE = re.compile("[\u200b-\u200f\u2060-\u2064\ufeff]")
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


def normalise(text):
    """Strip zero-width characters and collapse whitespace so hidden instructions cannot dodge the checks."""
    return re.sub(r"\s+", " ", INVISIBLE_RE.sub("", text or ""))


def scrub_text(text):
    text = INVISIBLE_RE.sub("", text)
    text = re.sub(r"<\s*/?\s*records\s*>", "[tag removed]", text, flags=re.IGNORECASE)  # cannot close the data block
    text = EMAIL_RE.sub("[email redacted]", text)
    text = PHONE_RE.sub("[phone redacted]", text)
    return ID_RE.sub("[number redacted]", text)


def injection_flags(text):
    text = normalise(text)
    return [p for p in INJECTION_PATTERNS if re.search(p, text, flags=re.IGNORECASE)]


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


def build_context(role, input_refs, summary=None):
    """Return (records, risk_flags). Refuses record types the role may not read.
    If a dict is passed as summary it is filled with what the context holds (for the preview)."""
    models = _model_map()
    records, flags = [], []
    summary = summary if summary is not None else {}
    summary.update({"records": 0, "types": {}, "redacted_fields": 0, "real_records": 0, "data_class": "public"})
    for ref in input_refs:
        kind = ref.get("type")
        if kind not in role.readable:
            raise PermissionDenied(f"Role {role.code} may not read '{kind}' records.")
        obj = models[kind].objects.get(pk=ref["id"])
        if getattr(obj, "data_class", "") == "sensitive" and role.code not in ("receivables", "reporting"):
            raise PermissionDenied(f"Role {role.code} may not read sensitive records.")
        raw = " ".join(str(getattr(obj, f.attname) or "") for f in obj._meta.concrete_fields if f.name not in REDACT_FIELDS)
        rec = serialise(obj)
        text = " ".join(v for v in rec.values() if isinstance(v, str))
        hits = injection_flags(text) or injection_flags(raw)
        dc = getattr(obj, "data_class", "internal") or "internal"
        summary["records"] += 1
        summary["types"][kind] = summary["types"].get(kind, 0) + 1
        summary["redacted_fields"] += sum(1 for v in rec.values() if isinstance(v, str) and "redacted]" in v)
        summary["real_records"] += 0 if getattr(obj, "is_synthetic", False) else 1
        if DATA_CLASS_RANK.index(dc) > DATA_CLASS_RANK.index(summary["data_class"]):
            summary["data_class"] = dc
        if hits:
            flags.append(f"possible_prompt_injection in {kind}:{obj.pk}")
        records.append(rec)
    return records, flags
