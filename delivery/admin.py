from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import Project, Service, Task, TemplateStep, WorkException, WorkflowTemplate


@admin.register(Service)
class ServiceAdmin(AuditedModelAdmin):
    list_display = ("name", "code", "is_bonus_addon")


class StepInline(admin.StackedInline):
    model = TemplateStep
    extra = 0


@admin.action(description="Approve selected templates for live work")
def approve_templates(modeladmin, request, queryset):
    from django.core.exceptions import PermissionDenied
    for t in queryset:
        try:
            t.approve(request.user)
            modeladmin.message_user(request, f"Approved {t}", messages.SUCCESS)
        except (ValidationError, PermissionDenied) as exc:
            modeladmin.message_user(request, f"{t}: {exc}", messages.ERROR)


@admin.register(WorkflowTemplate)
class WorkflowTemplateAdmin(AuditedModelAdmin):
    list_display = ("name", "service", "version", "status")
    list_filter = ("service", "status")
    readonly_fields = ("status",)
    inlines = [StepInline]
    actions = AuditedModelAdmin.actions + [approve_templates]


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    fields = ("step_order", "title", "state", "owner", "due_date", "requires_approval")
    readonly_fields = ("state",)


@admin.action(description="Create tasks from the project's workflow template")
def create_tasks(modeladmin, request, queryset):
    for p in queryset:
        try:
            n = len(p.create_tasks_from_template(request.user))
            modeladmin.message_user(request, f"{p}: created {n} tasks.", messages.SUCCESS)
        except ValidationError as exc:
            modeladmin.message_user(request, f"{p}: {'; '.join(exc.messages)}", messages.ERROR)


@admin.register(Project)
class ProjectAdmin(AuditedModelAdmin):
    list_display = ("name", "client", "service", "template", "start_date", "due_date", "closed")
    list_filter = ("service", "closed")
    inlines = [TaskInline]
    actions = AuditedModelAdmin.actions + [create_tasks]


@admin.register(Task)
class TaskAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("title", "project", "state", "owner", "due_date", "is_overdue", "requires_approval")
    list_filter = ("state", "requires_approval", "project__client")
    readonly_fields = ("state",)
    transition_label = "Move task state (reason required)"
    state_choices = Task.State.choices

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)


@admin.register(WorkException)
class WorkExceptionAdmin(AuditedModelAdmin):
    list_display = ("category", "project", "task", "status", "pause_contact")
    list_filter = ("status", "category")
