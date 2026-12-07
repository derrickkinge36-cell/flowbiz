from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError

from core.admin_tools import AuditedModelAdmin

from .models import Decision, KnowledgeItem
from .services import approve_knowledge, mark_reviewed, new_draft_version


@admin.action(description="Approve selected drafts for live use")
def approve_selected(modeladmin, request, queryset):
    for item in queryset:
        try:
            approve_knowledge(item, request.user)
            modeladmin.message_user(request, f"Approved {item}", messages.SUCCESS)
        except (ValidationError, PermissionDenied) as exc:
            modeladmin.message_user(request, f"{item}: {exc}", messages.ERROR)


@admin.action(description="Mark selected drafts as reviewed (not approved)")
def review_selected(modeladmin, request, queryset):
    for item in queryset:
        try:
            mark_reviewed(item, request.user)
            modeladmin.message_user(request, f"Reviewed {item}", messages.SUCCESS)
        except ValidationError as exc:
            modeladmin.message_user(request, f"{item}: {exc}", messages.ERROR)


@admin.action(description="Create a new draft version from selected")
def new_version(modeladmin, request, queryset):
    for item in queryset:
        d = new_draft_version(item, request.user, change_note="New draft")
        modeladmin.message_user(request, f"Created {d}", messages.SUCCESS)


@admin.register(KnowledgeItem)
class KnowledgeItemAdmin(AuditedModelAdmin):
    list_display = ("title", "key", "kind", "client", "service", "version", "status", "review_date", "drafted_by_agent")
    list_filter = ("kind", "status", "service")
    search_fields = ("title", "key", "body")
    actions = AuditedModelAdmin.actions + [review_selected, approve_selected, new_version]

    def get_readonly_fields(self, request, obj=None):
        ro = ["status"]  # status changes only through the approve action
        if obj and obj.status not in (KnowledgeItem.Status.DRAFT,):
            ro += ["body", "key", "version", "kind", "client", "service", "title"]  # approved content is frozen
        return ro


@admin.register(Decision)
class DecisionAdmin(AuditedModelAdmin):
    list_display = ("ref", "title", "status", "owner", "decided_on", "review_on")
    list_filter = ("status",)
