from django.contrib import admin

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import DataRequest, Incident, Risk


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
