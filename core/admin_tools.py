"""Admin helpers: state-change action with required reason, and safe CSV export."""
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse
from django.template.response import TemplateResponse
from django.utils import timezone

from core.models import audit
from reports.csv_safety import queryset_to_csv


@admin.action(description="Export selected to CSV (formula-safe)")
def export_csv(modeladmin, request, queryset):
    audit(request.user, "csv_export", object_type=queryset.model._meta.label, object_id="bulk", count=queryset.count())
    resp = HttpResponse(queryset_to_csv(queryset), content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="{queryset.model._meta.model_name}-{timezone.localdate()}.csv"'
    return resp


class TransitionAdminMixin:
    """Adds a 'Change state' action. Subclasses set state_choices and implement do_transition."""

    state_choices = ()
    transition_label = "Change state (reason required)"

    def do_transition(self, obj, to_state, user, reason):
        raise NotImplementedError

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions["change_state"] = (TransitionAdminMixin._change_state, "change_state", self.transition_label)
        return actions

    @staticmethod
    def _change_state(modeladmin, request, queryset):
        if request.POST.get("apply"):
            to_state, reason = request.POST.get("to_state"), request.POST.get("reason", "")
            ok = 0
            for obj in queryset:
                try:
                    modeladmin.do_transition(obj, to_state, request.user, reason)
                    ok += 1
                except (ValidationError, PermissionDenied) as exc:
                    msg = "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc)
                    modeladmin.message_user(request, f"{obj}: {msg}", messages.ERROR)
            if ok:
                modeladmin.message_user(request, f"Moved {ok} record(s).", messages.SUCCESS)
            return None
        return TemplateResponse(request, "admin/transition.html", {
            **modeladmin.admin_site.each_context(request),
            "title": modeladmin.transition_label, "queryset": queryset,
            "choices": modeladmin.state_choices, "action_name": "change_state",
        })


class AuditedModelAdmin(admin.ModelAdmin):
    actions = [export_csv]

    def save_model(self, request, obj, form, change):
        if not change and hasattr(obj, "created_by_id") and not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
