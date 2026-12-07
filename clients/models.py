"""Clients, onboarding gates, scope versions, data inventory, billing admin."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseRecord, DataClass
from core.workflow import TransitionError, transition


class Client(BaseRecord):
    class Status(models.TextChoices):
        PILOT = "pilot", "Pilot"
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        FORMER = "former", "Former"

    class Onboarding(models.TextChoices):
        STARTED = "started", "Started"
        AUTHORISED = "authorised", "Authorised (signed proposal/agreement recorded)"
        SCOPE_CONFIRMED = "scope_confirmed", "Scope confirmed"
        DATA_ACCESS_APPROVED = "data_access_approved", "Data and access approved"
        BASELINE_AGREED = "baseline_agreed", "Baseline agreed"
        KICKOFF = "kickoff", "Kickoff held"
        READY = "ready", "Ready for delivery"

    O = Onboarding
    TRANSITIONS = {
        O.STARTED: [O.AUTHORISED],
        O.AUTHORISED: [O.SCOPE_CONFIRMED, O.STARTED],
        O.SCOPE_CONFIRMED: [O.DATA_ACCESS_APPROVED, O.AUTHORISED],
        O.DATA_ACCESS_APPROVED: [O.BASELINE_AGREED, O.SCOPE_CONFIRMED],
        O.BASELINE_AGREED: [O.KICKOFF, O.DATA_ACCESS_APPROVED],
        O.KICKOFF: [O.READY, O.BASELINE_AGREED],
        O.READY: [O.SCOPE_CONFIRMED],
    }
    ORDER = [s for s in Onboarding.values]

    organisation = models.OneToOneField("crm.Organisation", on_delete=models.PROTECT, related_name="client")
    lead = models.ForeignKey("crm.Lead", null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PILOT)
    onboarding_state = models.CharField(max_length=30, choices=Onboarding.choices, default=Onboarding.STARTED, editable=False)
    human_owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    timezone_name = models.CharField(max_length=50, default="Africa/Nairobi")

    # Onboarding record (plain text keeps the MVP simple and exportable)
    agreement_reference = models.CharField(max_length=255, blank=True, help_text="Where the signed proposal/agreement is stored. Not the document itself.")
    contacts_and_roles = models.TextField(blank=True)
    approved_channels = models.TextField(blank=True, help_text="Channels the client has approved FLOWBIZ to prepare work for.")
    named_approvers = models.TextField(blank=True, help_text="Who may approve outbound content for this client.")
    client_expectations = models.TextField(blank=True)
    goals = models.TextField(blank=True)
    baseline = models.TextField(blank=True, help_text="Client-approved baseline with dates and source. Leave blank if not measured.")
    report_cadence = models.CharField(max_length=60, blank=True, default="Weekly")
    dependencies = models.TextField(blank=True)
    access_checklist = models.TextField(blank=True, help_text="Access status per tool. Client-owned accounts, delegated access. Never store passwords.")
    tone_and_templates = models.TextField(blank=True)
    escalation_rules = models.TextField(blank=True)
    do_not_contact_notes = models.TextField(blank=True)
    risks = models.TextField(blank=True)
    kickoff_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["organisation__name"]
        permissions = [("approve_onboarding_gate", "Can pass onboarding gates")]

    def __str__(self):
        return str(self.organisation)

    def gate_reached(self, state):
        return self.ORDER.index(self.onboarding_state) >= self.ORDER.index(state)

    @property
    def is_paused(self):
        return self.status == self.Status.PAUSED

    @property
    def can_process_data(self):
        """No processing of client/personal data before scope, purpose and access are approved."""
        return self.gate_reached(self.Onboarding.DATA_ACCESS_APPROVED) and not self.is_paused

    def _guard(self, actor, to_state):
        O = self.Onboarding
        if not actor.has_perm("clients.approve_onboarding_gate"):
            raise TransitionError("Only an approver can pass onboarding gates.")
        if to_state == O.AUTHORISED and not self.agreement_reference:
            raise TransitionError("Record where the signed proposal/agreement is stored first.")
        if to_state == O.SCOPE_CONFIRMED and not self.scopes.filter(status=ScopeVersion.Status.APPROVED).exists():
            raise TransitionError("Approve a scope version first.")
        if to_state == O.DATA_ACCESS_APPROVED:
            if not self.approved_channels or not self.named_approvers:
                raise TransitionError("Record approved channels and named approvers first.")
            assets = self.data_assets.all()
            if not assets.exists():
                raise TransitionError("Add the data inventory (at least one data asset) first.")
            if assets.exclude(authority_status=DataAsset.Authority.CONFIRMED).exists():
                raise TransitionError("Every data asset needs confirmed purpose and authority.")
        if to_state == O.BASELINE_AGREED and not self.baseline:
            raise TransitionError("Record the agreed baseline (or write 'not measured' with reason).")
        if to_state == O.KICKOFF and not self.is_synthetic:
            if not self.pilot_briefs.filter(mode="real_client", status__in=["client_agreed", "running"]).exists():
                raise TransitionError("Real client: record a pilot brief approved by Derrick and agreed in writing with the client first.")

    def move_onboarding(self, to_state, actor, reason):
        transition(self, "onboarding_state", to_state, actor, reason, self.TRANSITIONS,
                   guard=lambda obj, t: self._guard(actor, t))


class ScopeVersion(BaseRecord):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        APPROVED = "approved", "Approved by Derrick and client"
        SUPERSEDED = "superseded", "Superseded"

    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="scopes")
    service = models.ForeignKey("delivery.Service", on_delete=models.PROTECT)
    version = models.PositiveIntegerField(default=1)
    summary = models.TextField()
    inputs_required = models.TextField(blank=True)
    outputs = models.TextField(blank=True)
    exclusions = models.TextField(blank=True)
    success_measures = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["client", "-version"]
        unique_together = [("client", "service", "version")]

    def __str__(self):
        return f"{self.client} {self.service.code} v{self.version} [{self.status}]"


class DataAsset(BaseRecord):
    class Authority(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Purpose and authority confirmed in writing"
        REFUSED = "refused", "Not authorised"

    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="data_assets")
    name = models.CharField(max_length=200, help_text="e.g. WhatsApp enquiry export Oct 2026")
    classification = models.CharField(max_length=20, choices=DataClass.choices, default=DataClass.CONFIDENTIAL)
    purpose = models.TextField()
    fields_collected = models.TextField(blank=True, help_text="Minimise. List only what the service needs.")
    access_holders = models.CharField(max_length=255, blank=True)
    storage_location = models.CharField(max_length=255, blank=True)
    subprocessors = models.CharField(max_length=255, blank=True)
    authority_status = models.CharField(max_length=10, choices=Authority.choices, default=Authority.PENDING)
    retain_until = models.DateField(null=True, blank=True)
    deletion_status = models.CharField(max_length=30, blank=True, choices=[("", "Not due"), ("requested", "Deletion requested"),
                                                                           ("done", "Deleted (recorded)"), ("exported", "Returned/exported to client")])

    def __str__(self):
        return f"{self.client}: {self.name}"


class BillingItem(BaseRecord):
    """FLOWBIZ's own billing admin from human-entered data. Not a ledger; no transactions."""

    class Kind(models.TextChoices):
        QUOTE = "quote", "Quote / proposal"
        INVOICE = "invoice", "Invoice"

    class Status(models.TextChoices):
        QUOTE_DRAFT = "quote_draft", "Quote draft (not sent)"
        QUOTE_SENT = "quote_sent", "Quote sent by Derrick"
        QUOTE_ACCEPTED = "quote_accepted", "Quote accepted by client"
        QUOTE_DECLINED = "quote_declined", "Quote declined"
        DRAFT = "draft", "Draft (not issued)"
        ISSUED = "issued", "Issued by Derrick"
        CLIENT_SAYS_PAID = "client_says_paid", "Client says paid, needs verification"
        VERIFIED_PAID = "verified_paid", "Payment verified by Derrick"
        DISPUTED = "disputed", "Disputed"
        CANCELLED = "cancelled", "Cancelled"

    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="billing_items")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.INVOICE)
    description = models.CharField(max_length=255)
    invoice_reference = models.CharField(max_length=60, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="KES")
    issued_on = models.DateField(null=True, blank=True)
    due_on = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    payment_status_source = models.CharField(max_length=255, blank=True, help_text="Where the payment status came from (e.g. client email 3 Dec, M-Pesa statement seen by Derrick).")
    payment_status_on = models.DateField(null=True, blank=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                    help_text="Set only when Derrick has confirmed payment himself.")
    follow_up_task = models.ForeignKey("delivery.Task", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    notes = models.TextField(blank=True, help_text="Human-entered. Not accounting or tax advice.")

    def clean(self):
        if self.amount is not None and self.amount < 0:
            raise ValidationError("Amount cannot be negative.")
        if self.status == self.Status.VERIFIED_PAID and not (self.verified_by_id and self.payment_status_source):
            raise ValidationError("Verified payment needs who verified it and the source.")

    @property
    def days_overdue(self):
        if self.due_on and self.status in (self.Status.ISSUED, self.Status.DISPUTED):
            return max((timezone.localdate() - self.due_on).days, 0)
        return 0

    def __str__(self):
        return f"{self.client} {self.invoice_reference or self.description} {self.currency} {self.amount}"


class Expense(BaseRecord):
    """FLOWBIZ's own business expenses, entered by a human for the accountant. Not a ledger; no tax conclusions."""
    class Category(models.TextChoices):
        TOOLS = "tools", "Software and tools"
        PHONE_DATA = "phone_data", "Phone and data"
        TRANSPORT = "transport", "Transport"
        PROFESSIONAL = "professional", "Professional fees (legal, accounting)"
        REGISTRATION = "registration", "Registration, permits, licences"
        CONTRACTOR = "contractor", "Contractors"
        EQUIPMENT = "equipment", "Equipment"
        MARKETING = "marketing", "Marketing materials"
        OTHER = "other", "Other"

    spent_on = models.DateField()
    supplier = models.CharField(max_length=160)
    description = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=Category.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="KES")
    paid_from = models.CharField(max_length=60, help_text="e.g. 'M-Pesa (personal)', 'business account'. Never account numbers.")
    receipt_reference = models.CharField(max_length=160, blank=True, help_text="Where the receipt or eTIMS invoice is kept.")
    client = models.ForeignKey(Client, null=True, blank=True, on_delete=models.PROTECT, related_name="expenses",
                               help_text="Only if the cost is for one client's work.")
    tax_note = models.CharField(max_length=255, blank=True, help_text="Question for the accountant (e.g. VAT on this receipt?). Not a conclusion.")
    checked_by_accountant = models.BooleanField(default=False)

    class Meta:
        ordering = ["-spent_on"]

    def __str__(self):
        return f"{self.spent_on} {self.supplier} {self.currency} {self.amount}"

    def clean(self):
        import re
        if re.search(r"\d{8,}", self.paid_from or ""):
            raise ValidationError("Do not store account or card numbers. Describe the source instead.")
        if self.amount is not None and self.amount <= 0:
            raise ValidationError("Enter a positive amount.")
