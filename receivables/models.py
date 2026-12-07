"""Clerical receivables administration for a client.

NOT a ledger. Amounts and statuses are copies of client-provided records,
never edited to change what is owed. No funds, demands, negotiation or
third-party contact. Payment is only 'verified' when the client confirms it.
"""
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseRecord, DataClass, audit
from core.workflow import TransitionError, transition

BLOCKING_FLAGS = {"missing_due_date", "missing_contact", "non_positive_amount", "conflicting_amount",
                  "reported_paid", "reported_disputed", "reported_unclear"}


class ReceivableItem(BaseRecord):
    class ClientStatus(models.TextChoices):
        OPEN = "open", "Open"
        PART_PAID = "part_paid", "Part paid"
        PAID = "paid", "Paid"
        DISPUTED = "disputed", "Disputed"
        UNKNOWN = "unknown", "Unknown / unclear"

    class Status(models.TextChoices):
        STAGED = "staged", "Staged (not reconciled)"
        RECONCILED = "reconciled_ok", "Reconciled, no exceptions"
        EXCEPTION = "exception", "Exception: needs human review"
        REMINDER_DRAFTED = "reminder_drafted", "Reminder drafted, awaiting approval"
        SENT_BY_HUMAN = "sent_by_human", "Reminder sent by human"
        CLIENT_SAYS_PAID = "client_says_paid", "Client says paid, needs verification"
        VERIFIED_PAID = "verified_paid_by_client", "Payment verified by client"
        PAUSED = "paused", "Paused (escalated)"
        CLOSED = "closed", "Closed"

    class Escalation(models.TextChoices):
        DISPUTE = "dispute", "Dispute"
        HARDSHIP = "hardship", "Hardship"
        WRONG_RECIPIENT = "wrong_recipient", "Wrong recipient"
        DECEASED = "deceased", "Recipient deceased"
        LEGAL_REP = "legal_representation", "Legal representation"
        COMPLAINT = "complaint", "Complaint"
        THREAT = "threat", "Threat"
        MISMATCH = "mismatch", "Data mismatch"
        OPT_OUT = "opt_out", "Asked not to be contacted"
        SENSITIVE = "sensitive", "Other sensitive case"

    S = Status
    TRANSITIONS = {
        S.STAGED: [S.RECONCILED, S.EXCEPTION, S.PAUSED],
        S.RECONCILED: [S.REMINDER_DRAFTED, S.EXCEPTION, S.CLIENT_SAYS_PAID, S.PAUSED, S.CLOSED, S.STAGED],
        S.EXCEPTION: [S.STAGED, S.PAUSED, S.CLOSED],
        S.REMINDER_DRAFTED: [S.SENT_BY_HUMAN, S.RECONCILED, S.PAUSED],
        S.SENT_BY_HUMAN: [S.RECONCILED, S.CLIENT_SAYS_PAID, S.PAUSED, S.CLOSED],
        S.CLIENT_SAYS_PAID: [S.VERIFIED_PAID, S.RECONCILED, S.PAUSED],
        S.VERIFIED_PAID: [S.CLOSED],
        S.PAUSED: [S.STAGED, S.CLOSED],
        S.CLOSED: [],
    }

    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="receivables")
    import_batch = models.ForeignKey("imports.ImportBatch", null=True, blank=True, on_delete=models.SET_NULL)
    invoice_ref = models.CharField(max_length=80)
    debtor_name = models.CharField(max_length=200)
    debtor_contact = models.CharField(max_length=200, blank=True, help_text="Only the approved channel address. Minimise.")
    amount = models.DecimalField(max_digits=14, decimal_places=2, help_text="As provided by client. Not edited by FLOWBIZ.")
    currency = models.CharField(max_length=3, default="KES")
    issue_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    client_reported_status = models.CharField(max_length=12, choices=ClientStatus.choices, default=ClientStatus.OPEN)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.STAGED, editable=False)
    flags = models.JSONField(default=list, blank=True, editable=False)
    escalation = models.CharField(max_length=30, choices=Escalation.choices, blank=True, editable=False)
    escalation_note = models.TextField(blank=True, editable=False)
    reminder_approval = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL, editable=False)
    reminders_sent = models.PositiveIntegerField(default=0, editable=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["client", "due_date"]
        constraints = [models.UniqueConstraint(fields=["client", "invoice_ref"], name="uniq_receivable_ref_per_client")]
        permissions = [("verify_paid", "Can record client-verified payment"),
                       ("draft_reminder", "Can draft reminders for approval")]

    def __str__(self):
        return f"{self.invoice_ref} {self.debtor_name} {self.currency} {self.amount} [{self.get_status_display()}]"

    def save(self, *args, **kwargs):
        self.data_class = DataClass.SENSITIVE
        super().save(*args, **kwargs)

    # ---- derived values (read-only, never written back to client records) ----
    def days_past_due(self, as_of=None):
        as_of = as_of or timezone.localdate()
        if not self.due_date:
            return None
        return (as_of - self.due_date).days

    def ageing_bucket(self, as_of=None):
        d = self.days_past_due(as_of)
        if d is None:
            return "no due date"
        if d <= 0:
            return "not yet due"
        if d <= 30:
            return "1-30"
        if d <= 60:
            return "31-60"
        if d <= 90:
            return "61-90"
        return "90+"

    def compute_flags(self, conflict=False):
        f = []
        if not self.due_date:
            f.append("missing_due_date")
        if not self.debtor_contact:
            f.append("missing_contact")
        if self.amount is None or self.amount <= Decimal("0"):
            f.append("non_positive_amount")
        if conflict or "conflicting_amount" in (self.flags or []):
            f.append("conflicting_amount")
        if self.client_reported_status == self.ClientStatus.PAID:
            f.append("reported_paid")
        if self.client_reported_status == self.ClientStatus.DISPUTED:
            f.append("reported_disputed")
        if self.client_reported_status == self.ClientStatus.UNKNOWN:
            f.append("reported_unclear")
        if self.due_date and self.due_date >= timezone.localdate():
            f.append("not_yet_due")
        return f

    @property
    def has_blocking_flags(self):
        return bool(BLOCKING_FLAGS.intersection(self.flags or []))

    # ---- state changes ----
    def move_to(self, to_state, actor, reason, guard=None):
        transition(self, "status", to_state, actor, reason, self.TRANSITIONS, guard=guard)

    def reconcile(self, actor):
        """Flag problems. Never changes amounts, dates or the client's status."""
        if not self.client.can_process_data:
            raise TransitionError("Client onboarding has not reached 'data and access approved'.")
        if self.status != self.Status.STAGED:
            return self.status
        self.flags = self.compute_flags()
        self.save(update_fields=["flags", "updated_at"])
        target = self.Status.EXCEPTION if self.has_blocking_flags else self.Status.RECONCILED
        self.move_to(target, actor, "Reconciliation: " + (", ".join(self.flags) or "no flags"))
        return target

    def escalate(self, actor, category, note):
        if category not in self.Escalation.values:
            raise ValidationError("Unknown escalation category.")
        if not note.strip():
            raise ValidationError("A note is required.")
        self.escalation, self.escalation_note = category, note
        self.save(update_fields=["escalation", "escalation_note", "updated_at"])
        if self.status != self.Status.PAUSED:
            self.move_to(self.Status.PAUSED, actor, f"Escalated ({category}). Contact paused.")
        if self.reminder_approval and self.reminder_approval.status in ("requested", "approved"):
            self.reminder_approval.revoke(actor, f"Receivable escalated: {category}")

    def record_sent(self, actor, note=""):
        def guard(obj, to):
            ap = obj.reminder_approval
            if not ap or ap.status != ap.Status.EXECUTED:
                raise TransitionError("Record the human send on the approval request first.")
        self.move_to(self.Status.SENT_BY_HUMAN, actor, note or "Human sent approved reminder", guard=guard)
        self.reminders_sent += 1
        self.save(update_fields=["reminders_sent", "updated_at"])

    def record_client_says_paid(self, actor, note):
        self.move_to(self.Status.CLIENT_SAYS_PAID, actor, note)

    def record_verified_paid(self, actor, note):
        def guard(obj, to):
            if not actor.has_perm("receivables.verify_paid"):
                raise TransitionError("Only an approver can record client-verified payment.")
        self.move_to(self.Status.VERIFIED_PAID, actor, note, guard=guard)
