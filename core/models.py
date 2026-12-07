"""Shared building blocks: base record, audit trail, approval requests."""
import hashlib
import json
import uuid
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import models
from django.utils import timezone


class DataClass(models.TextChoices):
    PUBLIC = "public", "Public"
    INTERNAL = "internal", "Internal"
    CONFIDENTIAL = "confidential", "Confidential"
    PERSONAL = "personal", "Personal"
    SENSITIVE = "sensitive", "Sensitive personal or financial"


class Confidence(models.TextChoices):
    UNKNOWN = "unknown", "Unknown"
    LOW = "low", "Low (single unverified source or inference)"
    MEDIUM = "medium", "Medium (one reliable source or several weak ones)"
    HIGH = "high", "High (multiple reliable sources or first-hand record)"


class BaseRecord(models.Model):
    """Stable UUID, timestamps, ownership, data class and synthetic flag."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="+", editable=False,
    )
    data_class = models.CharField(max_length=20, choices=DataClass.choices, default=DataClass.INTERNAL)
    is_synthetic = models.BooleanField(
        default=False, help_text="True for demo/test records. Never mix with real client data.")

    class Meta:
        abstract = True


class AuditEvent(models.Model):
    """Append-only log of consequential actions. Stores references, not content."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    at = models.DateTimeField(default=timezone.now, db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=60, db_index=True)
    object_type = models.CharField(max_length=80)
    object_id = models.CharField(max_length=64, db_index=True)
    from_state = models.CharField(max_length=40, blank=True)
    to_state = models.CharField(max_length=40, blank=True)
    reason = models.TextField(blank=True)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-at"]

    def __str__(self):
        return f"{self.at:%Y-%m-%d %H:%M} {self.action} {self.object_type}:{self.object_id}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Audit events are append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Audit events cannot be deleted.")


def audit(actor, action, obj=None, *, object_type="", object_id="", from_state="", to_state="", reason="", **details):
    if obj is not None:
        object_type = object_type or obj._meta.label
        object_id = object_id or str(obj.pk)
    return AuditEvent.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action, object_type=object_type, object_id=str(object_id),
        from_state=from_state, to_state=to_state, reason=reason, details=details,
    )


class ApprovalRequest(BaseRecord):
    """Approval for ONE exact external action. Bound to payload, recipient,
    channel, client and expiry. Any edit to a bound field voids approval."""

    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"
        REVOKED = "revoked", "Revoked"
        EXECUTED = "executed_by_human", "Executed by human"

    class Channel(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"
        PHONE = "phone", "Phone call"
        GOOGLE_REVIEW_REPLY = "google_review_reply", "Google review reply"
        DOCUMENT = "document", "Document delivered to client"
        OTHER = "other", "Other"

    BOUND_FIELDS = ("action_type", "payload", "recipient", "channel", "client_id", "scope_note", "expires_at")

    action_type = models.CharField(max_length=60, help_text="e.g. send_outreach, send_proposal, publish_review_reply, send_client_report")
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT)
    recipient = models.CharField(max_length=255, help_text="Exact recipient (name and address/number).")
    channel = models.CharField(max_length=30, choices=Channel.choices)
    payload = models.TextField(help_text="Exact content to be sent or published.")
    scope_note = models.CharField(max_length=255, blank=True)
    payload_hash = models.CharField(max_length=64, editable=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED, editable=False)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="approval_requests_made")
    requested_by_agent_role = models.CharField(max_length=60, blank=True, help_text="Set when an agent drafted this.")
    expires_at = models.DateTimeField()
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False)
    decided_at = models.DateTimeField(null=True, blank=True, editable=False)
    decision_reason = models.TextField(blank=True, editable=False)
    executed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False)
    executed_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]
        permissions = [("decide_approval", "Can approve, reject or revoke approval requests"),
                       ("record_execution", "Can record that a human executed an approved action")]

    def __str__(self):
        return f"{self.action_type} to {self.recipient} via {self.channel} [{self.status}]"

    def compute_hash(self):
        bound = {f: str(getattr(self, f) or "") for f in self.BOUND_FIELDS}
        return hashlib.sha256(json.dumps(bound, sort_keys=True).encode()).hexdigest()

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=settings.FLOWBIZ_APPROVAL_DEFAULT_HOURS)
        new_hash = self.compute_hash()
        if self.payload_hash and new_hash != self.payload_hash and self.status in (self.Status.APPROVED, self.Status.REQUESTED):
            if self.status == self.Status.APPROVED:
                # Edit after approval: void it and require a fresh decision.
                old = self.status
                self.status = self.Status.REQUESTED
                self.decided_by = None
                self.decided_at = None
                self.decision_reason = ""
                self.payload_hash = new_hash
                super().save(*args, **kwargs)
                audit(None, "approval_invalidated_by_edit", self, from_state=old, to_state=self.status,
                      reason="Bound field changed after approval.")
                return
        if self.status in (self.Status.EXECUTED, self.Status.REJECTED, self.Status.REVOKED, self.Status.EXPIRED) \
                and self.payload_hash and new_hash != self.payload_hash:
            raise ValidationError("A closed approval request cannot be edited. Create a new one.")
        self.payload_hash = new_hash
        super().save(*args, **kwargs)

    # --- state changes (server-side, permission-checked, audited) ---
    def _require(self, user, perm):
        if not (user and user.is_authenticated and user.has_perm(perm)):
            raise PermissionDenied(f"Missing permission {perm}.")

    def refresh_expiry(self):
        if self.status in (self.Status.REQUESTED, self.Status.APPROVED) and timezone.now() >= self.expires_at:
            old = self.status
            self.status = self.Status.EXPIRED
            super().save(update_fields=["status", "updated_at"])
            audit(None, "approval_expired", self, from_state=old, to_state=self.status)
        return self.status

    def is_valid_for_execution(self):
        self.refresh_expiry()
        return self.status == self.Status.APPROVED and self.payload_hash == self.compute_hash()

    def _decide(self, user, new_status, reason, allowed_from):
        self._require(user, "core.decide_approval")
        self.refresh_expiry()
        if self.status not in allowed_from:
            raise ValidationError(f"Cannot move approval from {self.status} to {new_status}.")
        if new_status != self.Status.APPROVED and not (reason or "").strip():
            raise ValidationError("A reason is required.")
        old = self.status
        self.status = new_status
        self.decided_by = user
        self.decided_at = timezone.now()
        self.decision_reason = reason
        super().save(update_fields=["status", "decided_by", "decided_at", "decision_reason", "updated_at"])
        audit(user, f"approval_{new_status}", self, from_state=old, to_state=new_status, reason=reason,
              payload_hash=self.payload_hash, recipient=self.recipient, channel=self.channel)

    def approve(self, user, reason=""):
        self._decide(user, self.Status.APPROVED, reason, [self.Status.REQUESTED])

    def reject(self, user, reason):
        self._decide(user, self.Status.REJECTED, reason, [self.Status.REQUESTED])

    def revoke(self, user, reason):
        self._decide(user, self.Status.REVOKED, reason, [self.Status.APPROVED, self.Status.REQUESTED])

    def record_human_execution(self, user, note=""):
        """Derrick (or an authorised human) records that THEY sent it manually."""
        self._require(user, "core.record_execution")
        if self.client_id and self.client.is_paused:
            raise ValidationError("Client is paused. No external action may be recorded until the pause is lifted.")
        if not self.is_valid_for_execution():
            raise ValidationError("Not executable: approval missing, expired, revoked or content changed.")
        old = self.status
        self.status = self.Status.EXECUTED
        self.executed_by = user
        self.executed_at = timezone.now()
        super().save(update_fields=["status", "executed_by", "executed_at", "updated_at"])
        audit(user, "human_executed_approved_action", self, from_state=old, to_state=self.status, reason=note,
              payload_hash=self.payload_hash)
