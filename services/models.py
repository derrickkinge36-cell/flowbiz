"""Service packs (productised offers, DRAFT until Derrick approves) and the service-specific working records."""
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseRecord, Confidence, DataClass, audit
from core.workflow import TransitionError, transition


class ServicePack(BaseRecord):
    class Status(models.TextChoices):
        DRAFT = "draft", "DRAFT (not approved)"
        APPROVED = "approved", "Approved by Derrick"
        RETIRED = "retired", "Retired"

    service = models.ForeignKey("delivery.Service", on_delete=models.PROTECT, related_name="packs")
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, editable=False)
    summary = models.TextField()
    ideal_fit = models.TextField(help_text="Signals that a business is a good fit.")
    exclusions = models.TextField(help_text="Who/what we do not take on.")
    intake_questions = models.TextField()
    data_fields = models.TextField(help_text="Minimum data needed and what we never collect.")
    scope_boundaries = models.TextField()
    workflow_summary = models.TextField()
    human_roles = models.TextField()
    qa_checklist = models.TextField()
    escalations = models.TextField()
    deliverables = models.TextField()
    metric_definitions = models.JSONField(default=list, help_text='[{"name","definition","unit","denominator"}]')
    sample_timeline = models.TextField()
    client_responsibilities = models.TextField()
    not_promised = models.TextField(help_text="What we do not promise.")
    open_decisions = models.TextField(blank=True, help_text="Price, terms, legal review etc. still open.")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False)
    approved_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["service", "-version"]
        unique_together = [("service", "version")]

    def __str__(self):
        return f"{self.service.name} pack v{self.version} [{self.get_status_display()}]"

    def approve(self, actor, note):
        if not actor.has_perm("delivery.approve_template"):
            raise PermissionDenied("Only Derrick can approve a service pack.")
        if self.status != self.Status.DRAFT:
            raise ValidationError("Only drafts can be approved.")
        if not note.strip():
            raise ValidationError("Record why this pack is ready (e.g. price and terms approved, counsel review done).")
        for old in ServicePack.objects.filter(service=self.service, status=self.Status.APPROVED).exclude(pk=self.pk):
            old.status = self.Status.RETIRED
            old.save(update_fields=["status", "updated_at"])
        self.status, self.approved_by, self.approved_at = self.Status.APPROVED, actor, timezone.now()
        self.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
        audit(actor, "service_pack_approved", self, reason=note)


class EnquirySample(BaseRecord):
    """WhatsApp baseline sample: one enquiry, no names or numbers."""
    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="enquiry_samples")
    received_at = models.DateTimeField()
    source = models.CharField(max_length=60, help_text="e.g. WhatsApp click-to-chat, Instagram link, walk-in referral")
    enquiry_type = models.CharField(max_length=60)
    within_hours = models.BooleanField(default=True)
    first_response_minutes = models.PositiveIntegerField(null=True, blank=True, help_text="Blank = never answered")
    followed_up = models.BooleanField(default=False)
    qualified = models.BooleanField(null=True, blank=True)
    outcome = models.CharField(max_length=20, choices=[("unknown", "Unknown"), ("order", "Order/booking"), ("lost", "Lost"),
                                                       ("open", "Still open")], default="unknown")
    period = models.CharField(max_length=20, default="baseline", choices=[("baseline", "Baseline"), ("pilot", "Pilot")])

    class Meta:
        ordering = ["client", "received_at"]


class ProspectAccount(BaseRecord):
    """B2B research candidate for a CLIENT's outreach (not FLOWBIZ's own leads)."""
    class Status(models.TextChoices):
        CANDIDATE = "candidate", "Candidate (researched)"
        APPROVED = "approved_for_outreach", "Approved for outreach by client/Derrick"
        REJECTED = "rejected", "Rejected (fit)"
        SUPPRESSED = "suppressed", "Suppressed / do not contact"
        DRAFTED = "drafted", "Outreach drafted"
        SENT = "sent_by_human", "Sent by human"
        REPLIED = "replied", "Replied"
        BOOKED = "appointment_booked", "Appointment booked"
        HELD = "appointment_held", "Appointment held"
        OPTED_OUT = "opted_out", "Opted out"

    S = Status
    TRANSITIONS = {S.CANDIDATE: [S.APPROVED, S.REJECTED, S.SUPPRESSED], S.APPROVED: [S.DRAFTED, S.SUPPRESSED],
                   S.DRAFTED: [S.SENT, S.APPROVED, S.SUPPRESSED], S.SENT: [S.REPLIED, S.OPTED_OUT, S.SUPPRESSED],
                   S.REPLIED: [S.BOOKED, S.OPTED_OUT, S.SUPPRESSED], S.BOOKED: [S.HELD, S.REPLIED],
                   S.HELD: [], S.REJECTED: [S.CANDIDATE], S.SUPPRESSED: [], S.OPTED_OUT: []}

    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="prospect_accounts")
    company_name = models.CharField(max_length=200)
    sector = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True)
    source = models.CharField(max_length=255, help_text="Permitted public source (URL or directory name).")
    accessed_on = models.DateField(default=timezone.localdate)
    fit_evidence = models.TextField(help_text="Facts from the source that match the approved ICP.")
    inference_notes = models.TextField(blank=True, help_text="Anything inferred, clearly marked.")
    confidence = models.CharField(max_length=10, choices=Confidence.choices, default=Confidence.LOW)
    role_to_contact = models.CharField(max_length=120, blank=True, help_text="Role only. Do not guess private contact details.")
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.CANDIDATE, editable=False)
    approval = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL, editable=False)

    class Meta:
        ordering = ["client", "company_name"]
        permissions = [("approve_prospect_batch", "Can approve prospect accounts for outreach")]

    def __str__(self):
        return f"{self.company_name} [{self.get_status_display()}]"

    def move_to(self, to_state, actor, reason):
        def guard(obj, to):
            if to == self.S.APPROVED and not actor.has_perm("services.approve_prospect_batch"):
                raise TransitionError("Only an approver can approve accounts for outreach.")
            if to in (self.S.APPROVED, self.S.DRAFTED, self.S.SENT) and self.client.is_paused:
                raise TransitionError("Client is paused.")
            if to == self.S.SENT and (not self.approval or self.approval.status != "executed_by_human"):
                raise TransitionError("Approve the exact message and record the human send first.")
            if to == self.S.APPROVED and not (self.source.strip() and self.fit_evidence.strip()):
                raise TransitionError("Record the source and fit evidence first.")
        transition(self, "status", to_state, actor, reason, self.TRANSITIONS, guard=guard)


class ListingAudit(BaseRecord):
    """Dated baseline audit of a client's own Google Business Profile (entered by a human)."""
    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="listing_audits")
    audited_on = models.DateField(default=timezone.localdate)
    ownership_confirmed = models.BooleanField(default=False, help_text="Client confirmed they own/manage the listing.")
    category_ok = models.BooleanField(null=True)
    hours_ok = models.BooleanField(null=True)
    services_listed = models.BooleanField(null=True)
    contact_ok = models.BooleanField(null=True)
    photos_count = models.PositiveIntegerField(null=True, blank=True)
    duplicates_found = models.BooleanField(null=True)
    review_count = models.PositiveIntegerField(null=True, blank=True)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["client", "-audited_on"]

    def clean(self):
        if not self.ownership_confirmed:
            raise ValidationError("Confirm the client owns or manages this listing before auditing it.")


class ReviewItem(BaseRecord):
    class Theme(models.TextChoices):
        SERVICE = "service", "Service"
        PRICE = "price", "Price"
        QUALITY = "quality", "Quality"
        WAIT = "wait", "Waiting time"
        STAFF = "staff", "Staff"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NEW = "new", "New"
        DRAFTED = "reply_drafted", "Reply drafted, awaiting approval"
        PUBLISHED = "published_by_human", "Reply published by human"
        ESCALATED = "escalated", "Escalated"
        NO_REPLY = "no_reply", "No reply needed"

    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="reviews")
    platform = models.CharField(max_length=40, default="Google")
    received_on = models.DateField()
    rating = models.PositiveSmallIntegerField(null=True, blank=True)
    excerpt = models.TextField(help_text="Short excerpt. No reviewer names or personal details.")
    theme = models.CharField(max_length=10, choices=Theme.choices, default=Theme.OTHER)
    urgent = models.BooleanField(default=False, help_text="Allegation, safety issue, legal threat, compensation request.")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW, editable=False)
    approval = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL, editable=False)

    class Meta:
        ordering = ["client", "-received_on"]

    def draft_reply(self, actor, text):
        from core.models import ApprovalRequest
        from agents.qa import PROHIBITED_CLAIMS
        import re
        if self.urgent:
            raise TransitionError("Urgent reviews are escalated to a human, not answered from a draft.")
        if self.client.is_paused:
            raise TransitionError("Client is paused.")
        bad = [p for p in PROHIBITED_CLAIMS if re.search(p, text, flags=re.IGNORECASE)]
        if bad or re.search(r"\b(discount|voucher|free|refund)\b.*\b(review|rating)\b|\b(update|change|remove) (your|the) review\b", text, re.I):
            raise ValidationError("Reply fails QA: no incentives, no requests to change/remove reviews, no prohibited claims.")
        self.approval = ApprovalRequest.objects.create(action_type="publish_review_reply", client=self.client,
                                                       recipient=f"{self.platform} review {self.received_on}", channel="google_review_reply",
                                                       payload=text, requested_by=actor, is_synthetic=self.is_synthetic, created_by=actor)
        self.status = self.Status.DRAFTED
        self.save(update_fields=["approval", "status", "updated_at"])
        audit(actor, "review_reply_drafted", self)
        return self.approval

    def record_published(self, actor):
        if not self.approval or self.approval.status != "executed_by_human":
            raise TransitionError("Approve the exact reply and record that a human published it.")
        self.status = self.Status.PUBLISHED
        self.save(update_fields=["status", "updated_at"])
        audit(actor, "review_reply_published_by_human", self)
