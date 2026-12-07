"""Discovery CRM: organisations, contacts, consent, sources, interviews, evidence, leads."""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseRecord, Confidence, DataClass
from core.workflow import TransitionError, transition


class Organisation(BaseRecord):
    class Relationship(models.TextChoices):
        PROSPECT = "prospect", "Prospect"
        PILOT = "pilot", "Pilot client"
        ACTIVE = "active_client", "Active client"
        FORMER = "former_client", "Former client"
        PARTNER = "partner", "Referral partner"
        DO_NOT_CONTACT = "do_not_contact", "Do not contact"

    name = models.CharField(max_length=200)
    sector = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True, help_text="Town/county. Kenya first.")
    website = models.URLField(blank=True)
    relationship = models.CharField(max_length=20, choices=Relationship.choices, default=Relationship.PROSPECT)
    how_found = models.CharField(max_length=255, blank=True, help_text="Referral, event, public listing, etc.")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        tag = "[SYNTHETIC] " if self.is_synthetic and not self.name.startswith("[SYNTHETIC]") else ""
        return f"{tag}{self.name}"


class Contact(BaseRecord):
    class Permission(models.TextChoices):
        UNKNOWN = "unknown", "Unknown, do not contact"
        REVIEW = "review_needed", "Lawful basis review needed"
        PERMITTED = "permitted", "Permitted on preferred channel"
        REFUSED = "refused", "Refused / opted out"

    organisation = models.ForeignKey(Organisation, on_delete=models.PROTECT, related_name="contacts")
    full_name = models.CharField(max_length=200)
    role = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    preferred_channel = models.CharField(max_length=30, blank=True)
    contact_permission = models.CharField(max_length=20, choices=Permission.choices, default=Permission.UNKNOWN)
    permission_basis = models.TextField(blank=True, help_text="How and when permission/lawful basis was established.")
    suppressed = models.BooleanField(default=False, help_text="Opt-out or do-not-contact. Overrides everything.")
    suppressed_at = models.DateTimeField(null=True, blank=True)
    suppression_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["full_name"]

    def save(self, *args, **kwargs):
        self.data_class = DataClass.PERSONAL
        if self.suppressed and not self.suppressed_at:
            self.suppressed_at = timezone.now()
        if self.contact_permission == self.Permission.REFUSED:
            self.suppressed = True
            self.suppressed_at = self.suppressed_at or timezone.now()
        super().save(*args, **kwargs)

    @property
    def can_be_contacted(self):
        return (not self.suppressed and self.contact_permission == self.Permission.PERMITTED
                and self.organisation.relationship != Organisation.Relationship.DO_NOT_CONTACT)

    def __str__(self):
        return f"{self.full_name} ({self.organisation.name})"


class Source(BaseRecord):
    class Kind(models.TextChoices):
        INTERVIEW = "interview", "Interview / conversation"
        REFERRAL = "referral", "Referral"
        PUBLIC_WEB = "public_web", "Public web page"
        OFFICIAL = "official", "Official/government source"
        CLIENT_RECORD = "client_record", "Client-provided record"
        OTHER = "other", "Other"

    title = models.CharField(max_length=255)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    url = models.URLField(blank=True)
    accessed_on = models.DateField(default=timezone.localdate)
    provenance = models.TextField(blank=True, help_text="Who provided it, consent context, any use limits.")

    def __str__(self):
        return f"{self.title} ({self.accessed_on})"


class Interview(BaseRecord):
    organisation = models.ForeignKey(Organisation, on_delete=models.PROTECT, related_name="interviews")
    contact = models.ForeignKey(Contact, null=True, blank=True, on_delete=models.SET_NULL)
    held_on = models.DateField()
    interviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    interviewee_type = models.CharField(max_length=30, choices=[("owner", "Owner"), ("employee", "Employee"),
                                                                ("referral", "Referral"), ("insider", "Industry insider")])
    consent_context = models.TextField(help_text="What the interviewee agreed to (notes, quotes, follow-up).")
    pain = models.TextField(blank=True)
    current_workaround = models.TextField(blank=True)
    urgency = models.CharField(max_length=20, blank=True)
    frequency = models.CharField(max_length=60, blank=True)
    buyer = models.CharField(max_length=120, blank=True)
    budget_signal = models.TextField(blank=True)
    alternatives = models.TextField(blank=True)
    willingness_to_pay_evidence = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-held_on"]

    def __str__(self):
        return f"Interview {self.organisation.name} {self.held_on}"


class Evidence(BaseRecord):
    class Kind(models.TextChoices):
        FACT = "fact", "Fact (sourced)"
        HYPOTHESIS = "hypothesis", "Hypothesis"
        RECOMMENDATION = "recommendation", "Recommendation"

    statement = models.TextField()
    kind = models.CharField(max_length=20, choices=Kind.choices)
    source = models.ForeignKey(Source, null=True, blank=True, on_delete=models.PROTECT)
    interview = models.ForeignKey(Interview, null=True, blank=True, on_delete=models.SET_NULL)
    lead = models.ForeignKey("Lead", null=True, blank=True, on_delete=models.SET_NULL, related_name="evidence")
    observed_on = models.DateField(default=timezone.localdate)
    confidence = models.CharField(max_length=10, choices=Confidence.choices, default=Confidence.UNKNOWN)

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.kind == self.Kind.FACT and not (self.source_id or self.interview_id):
            raise ValidationError("A fact needs a source or interview. Otherwise record it as a hypothesis.")

    def __str__(self):
        return f"[{self.kind}] {self.statement[:60]}"


class Lead(BaseRecord):
    class Stage(models.TextChoices):
        IDENTIFIED = "identified", "Identified"
        RESEARCHED = "researched", "Evidence reviewed"
        QUALIFIED = "qualified", "Qualified"
        REJECTED = "rejected", "Rejected"
        CONTACT_APPROVED = "contact_approved", "Contact approved"
        CONTACTED = "contacted_by_human", "Contacted by human"
        CONVERSATION = "conversation", "Engaged / conversation"
        DISCOVERY = "discovery", "Discovery"
        PROPOSAL_DRAFT = "proposal_draft", "Proposal draft"
        PROPOSAL_APPROVED = "proposal_approved", "Proposal approved"
        PROPOSAL_SENT = "proposal_sent_by_human", "Proposal sent by human"
        WON = "won", "Won"
        LOST = "lost", "Lost"
        ON_HOLD = "on_hold", "On hold"

    S = Stage
    TRANSITIONS = {
        S.IDENTIFIED: [S.RESEARCHED, S.REJECTED, S.ON_HOLD],
        S.RESEARCHED: [S.QUALIFIED, S.REJECTED, S.ON_HOLD],
        S.QUALIFIED: [S.CONTACT_APPROVED, S.REJECTED, S.ON_HOLD],
        S.CONTACT_APPROVED: [S.CONTACTED, S.ON_HOLD, S.LOST],
        S.CONTACTED: [S.CONVERSATION, S.LOST, S.ON_HOLD],
        S.CONVERSATION: [S.DISCOVERY, S.LOST, S.ON_HOLD],
        S.DISCOVERY: [S.PROPOSAL_DRAFT, S.LOST, S.ON_HOLD],
        S.PROPOSAL_DRAFT: [S.PROPOSAL_APPROVED, S.DISCOVERY, S.LOST, S.ON_HOLD],
        S.PROPOSAL_APPROVED: [S.PROPOSAL_SENT, S.PROPOSAL_DRAFT, S.ON_HOLD],
        S.PROPOSAL_SENT: [S.WON, S.LOST, S.ON_HOLD, S.PROPOSAL_DRAFT],
        S.ON_HOLD: [S.IDENTIFIED, S.QUALIFIED, S.CONVERSATION, S.DISCOVERY, S.LOST],
        S.REJECTED: [S.IDENTIFIED],
        S.LOST: [S.IDENTIFIED],
        S.WON: [],
    }

    organisation = models.ForeignKey(Organisation, on_delete=models.PROTECT, related_name="leads")
    primary_contact = models.ForeignKey(Contact, null=True, blank=True, on_delete=models.SET_NULL)
    service = models.ForeignKey("delivery.Service", null=True, blank=True, on_delete=models.SET_NULL)
    stage = models.CharField(max_length=30, choices=Stage.choices, default=Stage.IDENTIFIED, editable=False)
    stage_changed_at = models.DateTimeField(default=timezone.now, editable=False)
    source = models.ForeignKey(Source, null=True, blank=True, on_delete=models.SET_NULL)
    confidence = models.CharField(max_length=10, choices=Confidence.choices, default=Confidence.UNKNOWN)
    pain = models.TextField(blank=True)
    urgency = models.CharField(max_length=20, blank=True)
    buyer = models.CharField(max_length=120, blank=True)
    budget_signal = models.TextField(blank=True)
    willingness_to_pay_evidence = models.TextField(blank=True)
    alternatives = models.TextField(blank=True)
    current_workaround = models.TextField(blank=True)
    frequency = models.CharField(max_length=60, blank=True)
    objections = models.TextField(blank=True)
    next_action = models.CharField(max_length=255, blank=True)
    next_action_due = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    proposal_approval = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL,
                                          help_text="Approval for the exact proposal to be sent.")
    outcome_reason = models.TextField(blank=True)
    loss_reason = models.CharField(max_length=20, blank=True, choices=[
        ("no_need", "No real need"), ("timing", "Bad timing"), ("budget", "No budget"), ("diy", "Will do it themselves"),
        ("competitor", "Chose another provider"), ("no_response", "Stopped responding"), ("not_fit", "Not a fit for us"),
        ("trust", "Trust / data concerns"), ("other", "Other (see outcome reason)")])
    qualification_score = models.PositiveSmallIntegerField(null=True, blank=True, editable=False,
                                                           help_text="Count of qualification signals recorded (0-6). Not a forecast.")

    class Meta:
        ordering = ["next_action_due", "-updated_at"]
        permissions = [("approve_contact", "Can approve contacting a lead"),
                       ("approve_proposal", "Can approve a proposal")]

    def __str__(self):
        return f"{self.organisation.name} [{self.get_stage_display()}]"

    def _guard(self, actor, to_state):
        S = self.Stage
        if to_state == S.QUALIFIED and not self.evidence.exists() and not self.source_id:
            raise TransitionError("Record at least one source or evidence item before qualifying.")
        if to_state == S.CONTACT_APPROVED:
            if not actor.has_perm("crm.approve_contact"):
                raise TransitionError("Only an approver can approve contact.")
            if not self.primary_contact or not self.primary_contact.can_be_contacted:
                raise TransitionError("Primary contact is missing, suppressed, or has no recorded permission.")
        if to_state == S.CONTACTED and self.primary_contact and self.primary_contact.suppressed:
            raise TransitionError("Contact is suppressed (opted out).")
        if to_state == S.PROPOSAL_APPROVED and not actor.has_perm("crm.approve_proposal"):
            raise TransitionError("Only an approver can approve a proposal.")
        if to_state == S.PROPOSAL_SENT:
            ap = self.proposal_approval
            if not ap or ap.status != ap.Status.EXECUTED:
                raise TransitionError("Approve the exact proposal, recipient and channel, then record that a human sent it.")
        if to_state == S.LOST and not self.loss_reason:
            raise TransitionError("Pick a loss reason first (it feeds the learning register).")

    QUAL_FIELDS = ("pain", "urgency", "buyer", "budget_signal", "current_workaround", "frequency")

    def save(self, *args, **kwargs):
        self.qualification_score = sum(1 for f in self.QUAL_FIELDS if (getattr(self, f) or "").strip())
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = list(set(kwargs["update_fields"]) | {"qualification_score"})
        super().save(*args, **kwargs)

    def move_to(self, to_state, actor, reason):
        old_stage = self.stage
        transition(self, "stage", to_state, actor, reason, self.TRANSITIONS,
                   guard=lambda obj, t: self._guard(actor, t))
        PipelineEvent.objects.create(lead=self, from_stage=old_stage, to_stage=to_state,
                                     actor=actor, reason=reason, is_synthetic=self.is_synthetic)
        self.stage_changed_at = timezone.now()
        self.save(update_fields=["stage_changed_at", "updated_at"])

    @property
    def days_in_stage(self):
        return (timezone.now() - self.stage_changed_at).days


class PipelineEvent(BaseRecord):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="events")
    from_stage = models.CharField(max_length=30)
    to_stage = models.CharField(max_length=30)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    reason = models.TextField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.lead.organisation.name}: {self.from_stage} -> {self.to_stage}"
