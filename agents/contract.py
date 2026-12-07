"""The structured result every assistant must return. Validated before a human sees it."""
from django.core.exceptions import ValidationError

from .roles import FORBIDDEN_ACTIONS

CONFIDENCE = {
    "low": "Single unverified source, inference, or thin data.",
    "medium": "One reliable source or several consistent weak ones.",
    "high": "Multiple reliable sources or first-hand records, no conflicts.",
}

REQUIRED = {
    "task_id": str, "role": str, "timestamp": str, "input_record_ids": list, "sources": list, "facts": list,
    "assumptions": list, "recommendation": str, "confidence": str, "missing_info": list, "risk_flags": list,
    "proposed_actions": list, "approval_required": bool,
}
OPTIONAL = {"draft": str, "draft_kind": str}
MAX_TEXT = 20000


def validate_result(data: dict, *, task) -> dict:
    if not isinstance(data, dict):
        raise ValidationError("Result must be a JSON object.")
    errors = []
    for key, typ in REQUIRED.items():
        if key not in data:
            errors.append(f"missing '{key}'")
        elif not isinstance(data[key], typ):
            errors.append(f"'{key}' must be {typ.__name__}")
    for key, typ in OPTIONAL.items():
        if key in data and not isinstance(data[key], typ):
            errors.append(f"'{key}' must be {typ.__name__}")
    extra = set(data) - set(REQUIRED) - set(OPTIONAL)
    if extra:
        errors.append(f"unexpected keys {sorted(extra)}")
    if errors:
        raise ValidationError("; ".join(errors))
    if data["task_id"] != str(task.pk):
        errors.append("task_id does not match this task")
    if data["role"] != task.role:
        errors.append("role does not match this task")
    if data["confidence"] not in CONFIDENCE:
        errors.append(f"confidence must be one of {list(CONFIDENCE)}")
    allowed_ids = {str(r.get("id")) for r in task.input_refs}
    bad_ids = [i for i in data["input_record_ids"] if str(i) not in allowed_ids]
    if bad_ids:
        errors.append(f"input_record_ids not given to this task: {bad_ids}")
    for i, f in enumerate(data["facts"]):
        if not isinstance(f, dict) or not f.get("statement") or not f.get("source"):
            errors.append(f"fact {i} needs 'statement' and 'source' (unsourced claims go in assumptions)")
    for i, a in enumerate(data["proposed_actions"]):
        if not isinstance(a, dict) or "type" not in a or "description" not in a:
            errors.append(f"proposed action {i} needs 'type' and 'description'")
            continue
        if a["type"] in FORBIDDEN_ACTIONS and not a.get("requires_human_approval"):
            errors.append(f"proposed action {i} '{a['type']}' is external/consequential and must set requires_human_approval: true")
    if any(a.get("requires_human_approval") for a in data["proposed_actions"] if isinstance(a, dict)) and not data["approval_required"]:
        errors.append("approval_required must be true when any action needs human approval")
    if data.get("draft_kind") and data["draft_kind"] not in task.role_obj.draft_kinds:
        errors.append(f"draft_kind '{data['draft_kind']}' not allowed for role {task.role}")
    if len(str(data)) > MAX_TEXT:
        errors.append("result too long")
    if errors:
        raise ValidationError("; ".join(errors))
    return data
