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
        READY = "ready_for_derrick", "READY FOR DERRICK"
        NEEDS_REVIEW = "needs_professional_review", "NEEDS PROFESSIONAL REVIEW"
        APPROVED = "approved", "Approved by Derrick"
        RETIRED = "retired", "Retired"

    service = models.ForeignKey("delivery.Service", on_delete=models.PROTECT, related_name="packs")
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT, editable=False)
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
    proposal_scope = models.TextField(blank=True, help_text="Scope paragraph a proposal may reuse (draft).")
    review_note = models.TextField(blank=True, editable=False)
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
        if self.status == self.Status.NEEDS_REVIEW:
            raise ValidationError("This pack needs professional review first. Record the review, then mark it ready for Derrick.")
        if self.status not in (self.Status.DRAFT, self.Status.READY):
            raise ValidationError("Only drafts or packs ready for Derrick can be approved.")
        if not note.strip():
            raise ValidationError("Record why this pack is ready (e.g. price and terms approved, counsel review done).")
        for old in ServicePack.objects.filter(service=self.service, status=self.Status.APPROVED).exclude(pk=self.pk):
            old.status = self.Status.RETIRED
            old.save(update_fields=["status", "updated_at"])
        self.status, self.approved_by, self.approved_at = self.Status.APPROVED, actor, timezone.now()
        self.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
        audit(actor, "service_pack_approved", self, reason=note)


    def set_review_status(self, actor, status, note):
        """Operator or Derrick: move between DRAFT, READY FOR DERRICK and NEEDS PROFESSIONAL REVIEW (never to approved)."""
        allowed = (self.Status.DRAFT, self.Status.READY, self.Status.NEEDS_REVIEW)
        if status not in allowed or self.status not in allowed:
            raise ValidationError("Use approve() for approval; approved or retired packs cannot change status here.")
        if not note.strip():
            raise ValidationError("Add a note (what changed, or which professional review is needed or done).")
        if self.status == self.Status.NEEDS_REVIEW and status != self.Status.NEEDS_REVIEW and "review" not in note.lower():
            raise ValidationError("Say which professional review was done (the note must mention the review).")
        self.status, self.review_note = status, note
        self.save(update_fields=["status", "review_note", "updated_at"])
        audit(actor, "service_pack_status", self, status=status, reason=note)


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


PLACEHOLDER = "TBD - Derrick to decide"


class PilotBrief(BaseRecord):
    """Draft pilot terms. Nothing here is offered until Derrick approves it and the client agrees in writing."""
    class Mode(models.TextChoices):
        SYNTHETIC = "synthetic_demo", "Synthetic demo (no client data)"
        REAL = "real_client", "Real-client pilot"

    class PriceStatus(models.TextChoices):
        TBD = "tbd", "TBD - Derrick to decide"
        FREE_PROPOSED = "free_proposed", "Free pilot (proposed, not approved)"
        FREE_APPROVED = "free_approved", "Free pilot (approved by Derrick)"
        PAID_PROPOSED = "paid_proposed", "Paid (proposed, not approved)"
        PAID_APPROVED = "paid_approved", "Paid (approved by Derrick)"

    class Status(models.TextChoices):
        DRAFT = "draft", "DRAFT (not offered)"
        APPROVED = "approved_by_derrick", "Terms approved by Derrick (not yet agreed with client)"
        AGREED = "client_agreed", "Agreed in writing with client"
        RUNNING = "running", "Pilot running"
        CLOSED = "closed", "Closed (exit checklist complete)"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class Counsel(models.TextChoices):
        NOT_ASSESSED = "not_assessed", "Not assessed"
        REQUIRED_PENDING = "required_pending", "Required, pending"
        DONE = "done", "Review done"
        NOT_REQUIRED = "not_required", "Not required (reason recorded)"

    class Decision(models.TextChoices):
        UNDECIDED = "undecided", "Undecided"
        STOP = "stop", "Stop"
        EXTEND = "extend", "Extend"
        PAID = "paid", "Move to paid (terms separately approved)"

    S = Status
    TRANSITIONS = {S.DRAFT: [S.APPROVED, S.WITHDRAWN], S.APPROVED: [S.DRAFT, S.AGREED, S.WITHDRAWN],
                   S.AGREED: [S.RUNNING, S.WITHDRAWN], S.RUNNING: [S.CLOSED], S.CLOSED: [], S.WITHDRAWN: [S.DRAFT]}
    TERMS_FIELDS = ("problem", "scope_summary", "included_work", "excluded_work", "duration", "price_status", "price_amount",
                    "eligibility", "workload_cap", "success_measures", "data_handling", "channels", "approvers",
                    "response_expectations", "review_schedule", "exit_and_retention")

    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="pilot_briefs")
    service = models.ForeignKey("delivery.Service", on_delete=models.PROTECT)
    service_pack = models.ForeignKey(ServicePack, null=True, blank=True, on_delete=models.PROTECT, help_text="Pack version this pilot follows.")
    mode = models.CharField(max_length=20, choices=Mode.choices)
    problem = models.TextField(help_text="The client problem in their words.")
    scope_summary = models.TextField()
    included_work = models.TextField()
    excluded_work = models.TextField()
    duration = models.CharField(max_length=120, default=PLACEHOLDER)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    price_status = models.CharField(max_length=20, choices=PriceStatus.choices, default=PriceStatus.TBD)
    price_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="Leave blank until Derrick decides.")
    currency = models.CharField(max_length=3, default="KES")
    eligibility = models.TextField(default=PLACEHOLDER)
    workload_cap = models.TextField(default=PLACEHOLDER)
    success_measures = models.TextField(default=PLACEHOLDER, help_text="Outcome criteria. Use agreed metric definitions.")
    data_handling = models.TextField(help_text="What data, where kept, who sees it, retention.")
    channels = models.TextField()
    approvers = models.TextField()
    response_expectations = models.TextField(default=PLACEHOLDER)
    review_schedule = models.TextField(default="Weekly check-in; end-of-pilot review")
    exit_and_retention = models.TextField(default=PLACEHOLDER)
    human_contacts = models.TextField(blank=True, help_text="Named people on both sides (real pilots).")
    counsel_review = models.CharField(max_length=20, choices=Counsel.choices, default=Counsel.NOT_ASSESSED)
    counsel_note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, editable=False)
    terms_hash = models.CharField(max_length=64, blank=True, editable=False)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False)
    approved_at = models.DateTimeField(null=True, blank=True, editable=False)
    client_agreement_ref = models.CharField(max_length=255, blank=True, help_text="Where the client's written agreement is stored.")
    # Exit checklist
    exit_decision = models.CharField(max_length=10, choices=Decision.choices, default=Decision.UNDECIDED)
    exit_data_returned = models.BooleanField(default=False, help_text="Client data exported/returned as agreed.")
    exit_retention_recorded = models.BooleanField(default=False, help_text="Deletion/retention recorded on each data asset.")
    exit_access_revoked = models.BooleanField(default=False)
    exit_report_done = models.BooleanField(default=False, help_text="End-of-pilot report reviewed and shared by a human.")
    exit_learning = models.TextField(blank=True, help_text="What we learned (goes to the experiments register).")

    class Meta:
        ordering = ["-created_at"]
        permissions = [("approve_pilot_terms", "Can approve pilot terms")]

    def __str__(self):
        return f"Pilot: {self.client} / {self.service.name} [{self.get_status_display()}]"

    def compute_terms_hash(self):
        import hashlib
        import json
        data = {f: str(getattr(self, f) or "") for f in self.TERMS_FIELDS}
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

    def placeholders(self):
        return [f for f in ("duration", "eligibility", "workload_cap", "success_measures", "response_expectations", "exit_and_retention")
                if PLACEHOLDER in (getattr(self, f) or "")] + (["price_status"] if self.price_status == self.PriceStatus.TBD else [])

    def clean(self):
        if self.mode == self.Mode.SYNTHETIC and self.client_id and not self.client.is_synthetic:
            raise ValidationError("A synthetic demo brief must use a synthetic client.")
        if self.mode == self.Mode.REAL and self.client_id and self.client.is_synthetic:
            raise ValidationError("A real-client pilot cannot use a synthetic client.")
        if self.price_amount is not None and self.price_status in (self.PriceStatus.TBD, self.PriceStatus.FREE_PROPOSED, self.PriceStatus.FREE_APPROVED):
            raise ValidationError("Only enter a price amount for a paid pilot.")
        if self.pk and self.status in (self.Status.AGREED, self.Status.RUNNING, self.Status.CLOSED) \
                and self.terms_hash and self.terms_hash != self.compute_terms_hash():
            raise ValidationError("These terms are agreed with the client. Withdraw and redraft to change them.")

    def save(self, *a, **k):
        # Any material edit after Derrick approved the terms sends the brief back to draft.
        locked = (self.Status.AGREED, self.Status.RUNNING, self.Status.CLOSED)
        if self.status in locked and self.terms_hash and self.terms_hash != self.compute_terms_hash():
            raise ValidationError("These terms are agreed with the client. Withdraw and redraft to change them.")
        if self.status == self.Status.APPROVED and self.terms_hash and self.terms_hash != self.compute_terms_hash():
            self.status, self.approved_by, self.approved_at, self.terms_hash = self.Status.DRAFT, None, None, ""
            if k.get("update_fields") is not None:
                k["update_fields"] = list(set(k["update_fields"]) | {"status", "approved_by", "approved_at", "terms_hash"})
        super().save(*a, **k)

    def move_to(self, to_state, actor, reason):
        S = self.Status

        def guard(obj, to):
            if to == S.APPROVED:
                if not actor.has_perm("services.approve_pilot_terms"):
                    raise TransitionError("Only Derrick can approve pilot terms.")
                if self.mode == self.Mode.REAL and self.placeholders():
                    raise TransitionError(f"Decide the placeholders first: {', '.join(self.placeholders())}.")
                if self.price_status in (self.PriceStatus.FREE_PROPOSED, self.PriceStatus.PAID_PROPOSED):
                    raise TransitionError("Approve the price status itself (free or paid) before approving the brief.")
            if to == S.AGREED and not self.client_agreement_ref.strip():
                raise TransitionError("Record where the client's written agreement is stored.")
            if to == S.RUNNING:
                if self.client.is_paused:
                    raise TransitionError("Client is paused.")
                if self.mode == self.Mode.REAL:
                    missing = []
                    if not self.client.gate_reached("data_access_approved"):
                        missing.append("client data and access approved")
                    if self.client.data_assets.filter(retain_until__isnull=True).exists() or not self.client.data_assets.exists():
                        missing.append("retention date on every data asset")
                    if not self.human_contacts.strip():
                        missing.append("named human contacts")
                    if self.counsel_review in (self.Counsel.NOT_ASSESSED, self.Counsel.REQUIRED_PENDING):
                        missing.append("counsel review done or recorded as not required")
                    if self.counsel_review == self.Counsel.NOT_REQUIRED and not self.counsel_note.strip():
                        missing.append("reason counsel review is not required")
                    if self.service.code == "receivables-admin" and self.counsel_review != self.Counsel.DONE:
                        missing.append("Kenyan legal view for receivables (C-008)")
                    from governance.models import blocked_workflows
                    blocked = blocked_workflows()
                    keys = ["real_client_data"] + (["receivables_launch"] if self.service.code == "receivables-admin" else [])
                    open_refs = sorted({i.ref for k in keys for i in blocked.get(k, [])})
                    if open_refs:
                        missing.append("readiness items not cleared by a professional: " + ", ".join(open_refs))
                    if missing:
                        raise TransitionError("Cannot start: " + "; ".join(missing) + ".")
            if to == S.CLOSED:
                todo = [n for n, ok in self.exit_checklist() if not ok]
                if todo:
                    raise TransitionError("Exit checklist incomplete: " + "; ".join(todo) + ".")
        transition(self, "status", to_state, actor, reason, self.TRANSITIONS, guard=guard)
        if to_state == S.APPROVED:
            self.approved_by, self.approved_at, self.terms_hash = actor, timezone.now(), self.compute_terms_hash()
            self.save(update_fields=["approved_by", "approved_at", "terms_hash", "updated_at"])

    def exit_checklist(self):
        synthetic = self.mode == self.Mode.SYNTHETIC
        return [("Stop/extend/paid decision recorded", self.exit_decision != self.Decision.UNDECIDED),
                ("Client data exported or returned", synthetic or self.exit_data_returned),
                ("Deletion/retention recorded", synthetic or self.exit_retention_recorded),
                ("Access revoked", synthetic or self.exit_access_revoked),
                ("End-of-pilot report done", self.exit_report_done),
                ("Learning captured", bool(self.exit_learning.strip()))]


class PilotCheckIn(BaseRecord):
    brief = models.ForeignKey(PilotBrief, on_delete=models.CASCADE, related_name="checkins")
    week_ending = models.DateField()
    delivery_hours = models.DecimalField(max_digits=6, decimal_places=2, help_text="FLOWBIZ hours spent this week.")
    client_feedback = models.TextField(blank=True, help_text="In the client's words where possible.")
    issues = models.TextField(blank=True)

    class Meta:
        ordering = ["brief", "week_ending"]
        unique_together = [("brief", "week_ending")]
