"""Incidents, data requests (export/deletion/correction) and risks. Every decision is human; nothing auto-deletes."""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseRecord, audit
from core.workflow import TransitionError, transition

PAUSE_CATEGORIES = {"misdelivery", "wrong_recipient", "loss_theft", "unauthorised_access", "client_instruction"}


class Incident(BaseRecord):
    class Category(models.TextChoices):
        MISDELIVERY = "misdelivery", "Message or file sent to the wrong place"
        WRONG_RECIPIENT = "wrong_recipient", "Wrong recipient contacted"
        LOSS_THEFT = "loss_theft", "Device or data lost or stolen"
        UNAUTHORISED = "unauthorised_access", "Suspected unauthorised access"
        CLIENT_INSTRUCTION = "client_instruction", "Client asked us to stop"
        COMPLAINT = "complaint", "Complaint"
        DATA_QUALITY = "data_quality", "Data quality problem"
        OTHER = "other", "Other"

    class State(models.TextChoices):
        RECEIVED = "received", "Received"
        CONTAINED = "contained", "Contained / paused"
        ASSESSED = "assessed", "Assessed"
        DECIDED = "decision_recorded", "Human decision recorded"
        ACTIONED = "action_recorded", "Action recorded"
        CLOSED = "closed", "Closed"

    S = State
    TRANSITIONS = {S.RECEIVED: [S.CONTAINED, S.ASSESSED], S.CONTAINED: [S.ASSESSED], S.ASSESSED: [S.DECIDED],
                   S.DECIDED: [S.ACTIONED], S.ACTIONED: [S.CLOSED], S.CLOSED: []}

    category = models.CharField(max_length=30, choices=Category.choices)
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT, related_name="incidents")
    project = models.ForeignKey("delivery.Project", null=True, blank=True, on_delete=models.PROTECT)
    summary = models.CharField(max_length=255, help_text="Facts only. No copies of the leaked content.")
    detected_at = models.DateTimeField(default=timezone.now)
    state = models.CharField(max_length=20, choices=State.choices, default=State.RECEIVED, editable=False)
    paused_client = models.BooleanField(default=False, editable=False)
    assessment = models.TextField(blank=True, help_text="What data, how many people, likely harm. No sensitive content.")
    decision = models.TextField(blank=True, help_text="Human decision, e.g. notify client, notify affected people, seek advice.")
    action_taken = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["-detected_at"]
        permissions = [("decide_incident", "Can record incident decisions and close incidents")]

    def __str__(self):
        return f"{self.get_category_display()}: {self.summary[:60]} [{self.get_state_display()}]"

    def save(self, *args, **kwargs):
        new = self._state.adding
        super().save(*args, **kwargs)
        if new:
            audit(self.created_by, "incident_received", self, category=self.category)
            if self.category in PAUSE_CATEGORIES and self.client_id:
                self.pause_client(self.created_by)

    def pause_client(self, actor):
        from clients.models import Client
        c = self.client
        if c.status != Client.Status.PAUSED:
            old = c.status
            c.status = Client.Status.PAUSED
            c.save(update_fields=["status", "updated_at"])
            audit(actor, "client_paused_by_incident", c, from_state=old, to_state="paused", reason=str(self.pk))
        Incident.objects.filter(pk=self.pk).update(paused_client=True)
        self.paused_client = True

    def move_to(self, to_state, actor, reason):
        def guard(obj, to):
            if to in (self.S.DECIDED, self.S.ACTIONED, self.S.CLOSED) and not actor.has_perm("governance.decide_incident"):
                raise TransitionError("Only an approver can record decisions and close incidents.")
            if to == self.S.ASSESSED and not self.assessment.strip():
                raise TransitionError("Write the assessment first.")
            if to == self.S.DECIDED and not self.decision.strip():
                raise TransitionError("Write the decision first.")
            if to == self.S.ACTIONED and not self.action_taken.strip():
                raise TransitionError("Record the action taken first.")
        transition(self, "state", to_state, actor, reason, self.TRANSITIONS, guard=guard)


class DataRequest(BaseRecord):
    class Kind(models.TextChoices):
        EXPORT = "export", "Export / return data"
        DELETION = "deletion", "Delete data"
        CORRECTION = "correction", "Correct data"
        ACCESS = "access", "Access request"
        RETENTION = "retention", "Retention date reached"

    class State(models.TextChoices):
        RECEIVED = "received", "Received"
        AUTHORITY_CHECKED = "authority_checked", "Authority checked by human"
        SCOPED = "scoped", "Records scoped"
        APPROVED = "approved", "Approved"
        ACTIONED = "action_recorded", "Export/deletion done by human and recorded"
        CLOSED = "closed", "Closed"
        REFUSED = "refused", "Refused (reason recorded)"

    S = State
    TRANSITIONS = {S.RECEIVED: [S.AUTHORITY_CHECKED, S.REFUSED], S.AUTHORITY_CHECKED: [S.SCOPED, S.REFUSED],
                   S.SCOPED: [S.APPROVED, S.REFUSED], S.APPROVED: [S.ACTIONED], S.ACTIONED: [S.CLOSED],
                   S.REFUSED: [S.CLOSED], S.CLOSED: []}

    kind = models.CharField(max_length=12, choices=Kind.choices)
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT, related_name="data_requests")
    requester = models.CharField(max_length=200, help_text="Who asked (role/organisation). Minimal.")
    received_on = models.DateField(default=timezone.localdate)
    due_on = models.DateField(null=True, blank=True)
    state = models.CharField(max_length=20, choices=State.choices, default=State.RECEIVED, editable=False)
    authority_note = models.TextField(blank=True, help_text="How the requester's authority was checked.")
    scoped_assets = models.ManyToManyField("clients.DataAsset", blank=True)
    scope_note = models.TextField(blank=True, help_text="Which records/files are in scope.")
    action_note = models.TextField(blank=True, help_text="What the human did, where, when. FLOWBIZ never auto-deletes.")

    class Meta:
        ordering = ["due_on", "-received_on"]
        permissions = [("decide_data_request", "Can approve and record data requests")]

    def __str__(self):
        return f"{self.get_kind_display()} for {self.client or 'FLOWBIZ'} [{self.get_state_display()}]"

    def move_to(self, to_state, actor, reason):
        def guard(obj, to):
            if to in (self.S.AUTHORITY_CHECKED, self.S.APPROVED, self.S.ACTIONED, self.S.REFUSED) \
                    and not actor.has_perm("governance.decide_data_request"):
                raise TransitionError("Only an approver can check authority, approve, record or refuse.")
            if to == self.S.AUTHORITY_CHECKED and not self.authority_note.strip():
                raise TransitionError("Record how authority was checked.")
            if to == self.S.SCOPED and not (self.scope_note.strip() or self.scoped_assets.exists()):
                raise TransitionError("Scope the records first.")
            if to == self.S.ACTIONED and not self.action_note.strip():
                raise TransitionError("Record what was done.")
        transition(self, "state", to_state, actor, reason, self.TRANSITIONS, guard=guard)
        if to_state == self.S.ACTIONED and self.kind in (self.Kind.DELETION, self.Kind.RETENTION):
            for a in self.scoped_assets.all():
                a.deletion_status = "done"
                a.save(update_fields=["deletion_status", "updated_at"])
                audit(actor, "data_asset_deletion_recorded", a, reason=f"Data request {self.pk}")
        if to_state == self.S.ACTIONED and self.kind == self.Kind.EXPORT:
            for a in self.scoped_assets.all():
                a.deletion_status = a.deletion_status or "exported"
                a.save(update_fields=["deletion_status", "updated_at"])


class Risk(BaseRecord):
    class Level(models.TextChoices):
        L = "L", "Low"
        M = "M", "Medium"
        H = "H", "High"

    ref = models.CharField(max_length=12, unique=True)
    title = models.CharField(max_length=255)
    likelihood = models.CharField(max_length=1, choices=Level.choices, default="M")
    impact = models.CharField(max_length=1, choices=Level.choices, default="M")
    mitigation = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="open", choices=[("open", "Open"), ("designed", "Mitigation designed"),
                                                                      ("closed", "Closed")])
    owner = models.CharField(max_length=60, default="Derrick")
    review_on = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["ref"]

    def __str__(self):
        return f"{self.ref} {self.title} [{self.likelihood}/{self.impact}]"
