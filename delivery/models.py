"""Services, versioned workflow templates, projects, tasks, exceptions."""
from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

from core.models import BaseRecord
from core.workflow import TransitionError, transition


class Service(BaseRecord):
    code = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_bonus_addon = models.BooleanField(default=False)
    hard_exclusions = models.TextField(blank=True, help_text="Things this service never does.")

    def __str__(self):
        return self.name


class WorkflowTemplate(BaseRecord):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        APPROVED = "approved", "Approved for live work"
        RETIRED = "retired", "Retired"

    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="templates")
    name = models.CharField(max_length=160)
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    purpose = models.TextField(blank=True)

    class Meta:
        unique_together = [("service", "name", "version")]
        ordering = ["service", "name", "-version"]
        permissions = [("approve_template", "Can approve workflow templates for live work")]

    def approve(self, actor, note=""):
        from core.models import audit
        from django.core.exceptions import PermissionDenied, ValidationError
        if not actor.has_perm("delivery.approve_template"):
            raise PermissionDenied("Only an approver can approve workflow templates.")
        if self.status != self.Status.DRAFT:
            raise ValidationError("Only drafts can be approved.")
        if not self.steps.exists():
            raise ValidationError("A template needs at least one step.")
        for old in WorkflowTemplate.objects.filter(service=self.service, name=self.name, status=self.Status.APPROVED).exclude(pk=self.pk):
            old.status = self.Status.RETIRED
            old.save(update_fields=["status", "updated_at"])
        self.status = self.Status.APPROVED
        self.save(update_fields=["status", "updated_at"])
        audit(actor, "workflow_template_approved", self, from_state="draft", to_state="approved", reason=note)

    def __str__(self):
        return f"{self.name} v{self.version} [{self.status}]"


class TemplateStep(models.Model):
    template = models.ForeignKey(WorkflowTemplate, on_delete=models.CASCADE, related_name="steps")
    order = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    owner_role = models.CharField(max_length=60, default="Founder")
    inputs = models.TextField(blank=True)
    checklist = models.TextField(blank=True, help_text="One item per line.")
    evidence_required = models.TextField(blank=True)
    output = models.TextField(blank=True)
    requires_approval = models.BooleanField(default=False, help_text="External action: needs an approval request before human execution.")
    escalation = models.TextField(blank=True)
    days_from_start = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["template", "order"]

    def __str__(self):
        return f"{self.order}. {self.title}"


class Project(BaseRecord):
    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT, related_name="projects")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    scope_version = models.ForeignKey("clients.ScopeVersion", null=True, blank=True, on_delete=models.PROTECT)
    template = models.ForeignKey(WorkflowTemplate, null=True, blank=True, on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    start_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    closed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.client}: {self.name}"

    @transaction.atomic
    def create_tasks_from_template(self, actor):
        from core.models import audit
        if not self.template:
            raise TransitionError("Choose a workflow template first.")
        if self.template.status != WorkflowTemplate.Status.APPROVED and not self.is_synthetic:
            raise TransitionError("Only approved templates can be used for live work.")
        created = []
        for step in self.template.steps.all():
            created.append(Task.objects.create(
                project=self, title=step.title, step_order=step.order, owner=self.owner,
                due_date=self.start_date + timezone.timedelta(days=step.days_from_start),
                checklist=step.checklist, evidence_required=step.evidence_required,
                requires_approval=step.requires_approval, is_synthetic=self.is_synthetic,
                created_by=actor if getattr(actor, "is_authenticated", False) else None,
            ))
        audit(actor, "tasks_created_from_template", self, template=str(self.template_id), count=len(created))
        return created


class Task(BaseRecord):
    class State(models.TextChoices):
        QUEUED = "queued", "Queued"
        INPUTS_INCOMPLETE = "inputs_incomplete", "Inputs incomplete"
        READY = "ready", "Inputs ready"
        IN_PROGRESS = "in_progress", "In progress"
        QA = "qa", "QA"
        REVIEW = "review", "Founder/client review"
        APPROVED = "approved_for_human_execution", "Approved for human execution"
        EXECUTED = "executed_by_human", "Executed by human"
        REPORTED = "reported", "Reported"
        CLOSED = "closed", "Closed"
        PAUSED = "paused", "Paused"
        EXCEPTION = "exception", "Exception"

    S = State
    TRANSITIONS = {
        S.QUEUED: [S.INPUTS_INCOMPLETE, S.READY, S.PAUSED],
        S.INPUTS_INCOMPLETE: [S.READY, S.PAUSED, S.EXCEPTION],
        S.READY: [S.IN_PROGRESS, S.INPUTS_INCOMPLETE, S.PAUSED],
        S.IN_PROGRESS: [S.QA, S.PAUSED, S.EXCEPTION],
        S.QA: [S.REVIEW, S.IN_PROGRESS, S.EXCEPTION],
        S.REVIEW: [S.APPROVED, S.REPORTED, S.IN_PROGRESS, S.EXCEPTION],
        S.APPROVED: [S.EXECUTED, S.REVIEW, S.PAUSED],
        S.EXECUTED: [S.REPORTED],
        S.REPORTED: [S.CLOSED],
        S.PAUSED: [S.QUEUED, S.READY, S.IN_PROGRESS, S.CLOSED],
        S.EXCEPTION: [S.INPUTS_INCOMPLETE, S.IN_PROGRESS, S.PAUSED, S.CLOSED],
        S.CLOSED: [],
    }

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=200)
    step_order = models.PositiveIntegerField(default=0)
    state = models.CharField(max_length=30, choices=State.choices, default=State.QUEUED, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    due_date = models.DateField(null=True, blank=True)
    checklist = models.TextField(blank=True)
    evidence_required = models.TextField(blank=True)
    evidence_notes = models.TextField(blank=True)
    requires_approval = models.BooleanField(default=False)
    approval = models.ForeignKey("core.ApprovalRequest", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["project", "step_order", "due_date"]
        permissions = [("pass_review_gate", "Can approve a task at the review gate")]

    def __str__(self):
        return f"{self.project.name}: {self.title} [{self.get_state_display()}]"

    @property
    def is_overdue(self):
        return bool(self.due_date and self.due_date < timezone.localdate()
                    and self.state not in (self.State.CLOSED, self.State.REPORTED, self.State.EXECUTED))

    def _guard(self, actor, to_state):
        S = self.State
        if to_state in (S.IN_PROGRESS, S.APPROVED, S.EXECUTED) and self.project.client.is_paused:
            raise TransitionError("Client is paused (incident or client instruction). Resolve it first.")
        if to_state == S.IN_PROGRESS and not self.project.client.can_process_data:
            raise TransitionError("Client onboarding has not reached 'data and access approved'. Work cannot start.")
        if to_state == S.APPROVED:
            if not actor.has_perm("delivery.pass_review_gate"):
                raise TransitionError("Only an approver can pass the review gate.")
            if self.requires_approval and (not self.approval or not self.approval.is_valid_for_execution()):
                raise TransitionError("This step needs a valid approval request for the exact external action.")
        if to_state == S.EXECUTED and self.requires_approval:
            if not self.approval or self.approval.status != self.approval.Status.EXECUTED:
                raise TransitionError("Record the human execution on the approval request first.")

    def move_to(self, to_state, actor, reason):
        transition(self, "state", to_state, actor, reason, self.TRANSITIONS,
                   guard=lambda obj, t: self._guard(actor, t))


class WorkException(BaseRecord):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ESCALATED = "escalated", "Escalated to Derrick/client"
        RESOLVED = "resolved", "Resolved"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="exceptions")
    task = models.ForeignKey(Task, null=True, blank=True, on_delete=models.SET_NULL)
    category = models.CharField(max_length=60, help_text="e.g. dispute, complaint, opt-out, data mismatch, safeguarding")
    description = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    pause_contact = models.BooleanField(default=True)
    resolution = models.TextField(blank=True)

    class Meta:
        verbose_name = "exception"

    def __str__(self):
        return f"{self.category}: {self.description[:50]}"
