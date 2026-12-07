from django.contrib import admin

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import ComplianceItem, Experiment, SupportIssue, DataRequest, Incident, Risk


@admin.register(Incident)
class IncidentAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("summary", "category", "client", "state", "paused_client", "detected_at", "owner")
    list_filter = ("state", "category")
    readonly_fields = ("state", "paused_client")
    transition_label = "Move incident (reason required)"
    state_choices = Incident.State.choices

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)


@admin.register(DataRequest)
class DataRequestAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("kind", "client", "requester", "received_on", "due_on", "state")
    list_filter = ("kind", "state")
    readonly_fields = ("state",)
    filter_horizontal = ("scoped_assets",)
    transition_label = "Move data request (reason required)"
    state_choices = DataRequest.State.choices

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)


@admin.register(Risk)
class RiskAdmin(AuditedModelAdmin):
    list_display = ("ref", "title", "likelihood", "impact", "status", "owner", "review_on")
    list_filter = ("status", "likelihood", "impact")


@admin.register(ComplianceItem)
class ComplianceItemAdmin(AuditedModelAdmin):
    list_display = ("ref", "area", "status", "checked_on", "professional", "deadline", "workflows", "blocks")
    list_filter = ("status", "blocks", "area")
    search_fields = ("ref", "question", "area")

    def save_model(self, request, obj, form, change):
        from django.core.exceptions import PermissionDenied
        if obj.resolved and not request.user.has_perm("governance.decide_data_request"):
            raise PermissionDenied("Only Derrick (Founder) can record an item as cleared or not applicable.")
        super().save_model(request, obj, form, change)

    @admin.display(description="Affects")
    def workflows(self, obj):
        return ", ".join(obj.affected_workflows or [])


@admin.register(Experiment)
class ExperimentAdmin(AuditedModelAdmin):
    list_display = ("ref", "status", "confidence", "owner", "next_review")
    list_filter = ("status", "confidence")


@admin.register(SupportIssue)
class SupportIssueAdmin(AuditedModelAdmin):
    list_display = ("client", "raised_on", "category", "status", "owner")
    list_filter = ("status", "category", "client")
