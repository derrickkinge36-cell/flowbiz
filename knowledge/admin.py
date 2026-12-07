from django.contrib import admin

from core.admin_tools import AuditedModelAdmin

from .models import Decision, KnowledgeItem


@admin.register(KnowledgeItem)
class KnowledgeItemAdmin(AuditedModelAdmin):
    list_display = ("title", "kind", "client", "service", "version", "status", "review_date", "drafted_by_agent")
    list_filter = ("kind", "status", "service")
    search_fields = ("title", "key", "body")

    def get_readonly_fields(self, request, obj=None):
        # Only approvers may set status to approved.
        if not request.user.has_perm("knowledge.approve_knowledge"):
            return ("status",)
        return ()


@admin.register(Decision)
class DecisionAdmin(AuditedModelAdmin):
    list_display = ("ref", "title", "status", "owner", "decided_on", "review_on")
    list_filter = ("status",)
