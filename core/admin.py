from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError

from .admin_tools import AuditedModelAdmin, TransitionAdminMixin
from .models import ApprovalRequest, AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("at", "actor", "action", "object_type", "from_state", "to_state", "reason")
    list_filter = ("action", "object_type")
    search_fields = ("object_id", "reason")
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False


@admin.register(ApprovalRequest)
class ApprovalRequestAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("action_type", "recipient", "channel", "client", "status", "expires_at", "decided_by", "is_synthetic")
    list_filter = ("status", "channel", "is_synthetic")
    readonly_fields = ("status", "payload_hash", "decided_by", "decided_at", "decision_reason", "executed_by", "executed_at")
    transition_label = "Approve / reject / revoke / record human send"
    state_choices = [("approved", "Approve exactly this content"), ("rejected", "Reject"),
                     ("revoked", "Revoke"), ("executed_by_human", "I sent it myself (record execution)")]

    def do_transition(self, obj, to_state, user, reason):
        {"approved": lambda: obj.approve(user, reason), "rejected": lambda: obj.reject(user, reason),
         "revoked": lambda: obj.revoke(user, reason),
         "executed_by_human": lambda: obj.record_human_execution(user, reason)}[to_state]()

    def save_model(self, request, obj, form, change):
        if not change:
            obj.requested_by = request.user
        super().save_model(request, obj, form, change)
