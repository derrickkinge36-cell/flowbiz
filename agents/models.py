from django.conf import settings
from django.db import models

from core.models import BaseRecord
from core.workflow import TransitionError, transition

from .roles import ROLES


class AgentTask(BaseRecord):
    class State(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running / waiting for manual result"
        DRAFT_READY = "draft_ready", "Draft ready (validated)"
        NEEDS_INFO = "needs_information", "Needs information"
        BLOCKED = "blocked", "Blocked"
        REVIEW = "review", "In human review"
        ACCEPTED = "accepted", "Accepted by human"
        REJECTED = "rejected", "Rejected by human"
        NEEDS_CHANGES = "needs_changes", "Needs changes (human review)"
        ARCHIVED = "archived", "Archived"

    S = State
    TRANSITIONS = {
        S.QUEUED: [S.RUNNING, S.BLOCKED, S.ARCHIVED],
        S.RUNNING: [S.DRAFT_READY, S.NEEDS_INFO, S.BLOCKED],
        S.DRAFT_READY: [S.REVIEW],
        S.NEEDS_INFO: [S.QUEUED, S.ARCHIVED],
        S.BLOCKED: [S.QUEUED, S.ARCHIVED],
        S.REVIEW: [S.ACCEPTED, S.REJECTED, S.NEEDS_CHANGES],
        S.NEEDS_CHANGES: [S.QUEUED, S.ARCHIVED],
        S.ACCEPTED: [S.ARCHIVED],
        S.REJECTED: [S.QUEUED, S.ARCHIVED],
        S.ARCHIVED: [],
    }
    HUMAN_ONLY = {S.ACCEPTED, S.REJECTED, S.NEEDS_CHANGES}

    task_type = models.CharField(max_length=60)
    role = models.CharField(max_length=30, choices=[(r.code, r.name) for r in ROLES.values()], editable=False)
    provider = models.CharField(max_length=20, default="manual")
    instructions = models.TextField(blank=True, help_text="What Derrick wants. Treated as trusted.")
    purpose = models.CharField(max_length=255, blank=True, help_text="Why this task needs these records (data minimisation).")
    context_data_class = models.CharField(max_length=20, blank=True, editable=False, help_text="Highest data class in the context.")
    context_summary = models.JSONField(null=True, blank=True, editable=False)
    contains_real_data = models.BooleanField(default=False, editable=False, help_text="Context includes non-synthetic records.")
    input_refs = models.JSONField(default=list, help_text='e.g. [{"type": "lead", "id": "..."}]')
    state = models.CharField(max_length=20, choices=State.choices, default=State.QUEUED, editable=False)
    prompt = models.TextField(blank=True, editable=False)
    context_flags = models.JSONField(default=list, blank=True, editable=False)
    result = models.JSONField(null=True, blank=True, editable=False)
    validation_errors = models.TextField(blank=True, editable=False)
    qa = models.JSONField(null=True, blank=True, editable=False)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False)
    reviewed_at = models.DateTimeField(null=True, blank=True, editable=False)
    review_note = models.TextField(blank=True, editable=False)
    approval_request = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL, editable=False)

    class Meta:
        ordering = ["-created_at"]
        permissions = [("review_agent_task", "Can accept or reject assistant drafts")]

    def __str__(self):
        return f"{self.task_type} ({self.role}) [{self.get_state_display()}]"

    @property
    def role_obj(self):
        return ROLES[self.role]

    def move_to(self, to_state, actor, reason):
        def guard(obj, to):
            if to in self.HUMAN_ONLY:
                if not (actor and getattr(actor, "is_authenticated", False) and actor.has_perm("agents.review_agent_task")):
                    raise TransitionError("Only a human reviewer can accept, reject or return assistant output.")
        transition(self, "state", to_state, actor, reason, self.TRANSITIONS, guard=guard)
