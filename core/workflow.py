"""Deterministic, server-side state transitions with audit."""
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import audit


class TransitionError(ValidationError):
    pass


def allowed_targets(transitions: dict, current: str):
    return list(transitions.get(current, []))


@transaction.atomic
def transition(obj, field: str, to_state: str, actor, reason: str, transitions: dict, guard=None):
    """Move obj.<field> to to_state if the map allows it and guard passes.

    guard(obj, to_state) may raise TransitionError to block a move.
    Every move records actor, time, reason, from and to.
    """
    if not reason or not reason.strip():
        raise TransitionError("A reason is required for every state change.")
    current = getattr(obj, field)
    if to_state not in transitions.get(current, []):
        raise TransitionError(f"Not allowed: {current} -> {to_state}. Allowed: {', '.join(transitions.get(current, [])) or 'none'}.")
    if guard:
        guard(obj, to_state)
    setattr(obj, field, to_state)
    obj.save()
    audit(actor, "state_change", obj, from_state=current, to_state=to_state, reason=reason, field=field)
    return current
