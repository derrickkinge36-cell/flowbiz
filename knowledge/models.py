"""Versioned SOPs, templates, client knowledge and the decision register."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from core.models import Confidence, BaseRecord


class KnowledgeItem(BaseRecord):
    class Kind(models.TextChoices):
        SOP = "sop", "Global SOP"
        TEMPLATE = "template", "Message/document template"
        CLIENT_KNOWLEDGE = "client_knowledge", "Client knowledge / runbook"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEWED = "reviewed", "Reviewed (not yet approved)"
        APPROVED = "approved", "Approved for live use"
        RETIRED = "retired", "Retired"

    kind = models.CharField(max_length=20, choices=Kind.choices)
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT,
                               help_text="Required for client knowledge. Empty for global SOPs.")
    service = models.ForeignKey("delivery.Service", null=True, blank=True, on_delete=models.SET_NULL)
    key = models.SlugField(help_text="Stable name shared by all versions, e.g. whatsapp-followup-day2")
    title = models.CharField(max_length=200)
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    effective_date = models.DateField(null=True, blank=True)
    review_date = models.DateField(null=True, blank=True)
    body = models.TextField()
    change_note = models.TextField(blank=True)
    sources = models.TextField(blank=True, help_text="Where the content comes from (policies, client docs, interviews).")
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    drafted_by_agent = models.BooleanField(default=False, help_text="Agent edits stay drafts until a human approves.")

    class Meta:
        ordering = ["kind", "key", "-version"]
        unique_together = [("key", "client", "version")]
        permissions = [("approve_knowledge", "Can approve SOPs and templates for live use")]

    def clean(self):
        if self.kind == self.Kind.CLIENT_KNOWLEDGE and not self.client_id:
            raise ValidationError("Client knowledge must belong to a client.")
        if self.kind == self.Kind.SOP and self.client_id:
            raise ValidationError("Global SOPs must not be tied to a client. Use client knowledge instead.")

    def __str__(self):
        return f"{self.title} v{self.version} [{self.status}]"


class Decision(BaseRecord):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        PROPOSED = "proposed", "Proposed"
        DECIDED = "decided", "Decided"
        ASSUMED = "assumed", "Reversible assumption"
        REVISITED = "revisited", "Superseded"

    ref = models.CharField(max_length=12, unique=True, help_text="e.g. D-001")
    title = models.CharField(max_length=200)
    decision = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    owner = models.CharField(max_length=60, default="Derrick")
    decided_on = models.DateField(null=True, blank=True)
    rationale = models.TextField(blank=True)
    affects = models.CharField(max_length=255, blank=True)
    review_on = models.DateField(null=True, blank=True)
    source = models.CharField(max_length=255, blank=True, help_text="Where the evidence for this decision is.")
    confidence = models.CharField(max_length=10, choices=Confidence.choices, default=Confidence.UNKNOWN)

    class Meta:
        ordering = ["ref"]

    def __str__(self):
        return f"{self.ref} {self.title} [{self.status}]"
