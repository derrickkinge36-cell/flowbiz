from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.template.response import TemplateResponse

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import EnquirySample, ListingAudit, ProspectAccount, ReviewItem, ServicePack


class NoteForm(forms.Form):
    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), help_text="Why this is ready: price/terms approved, counsel review done, etc.")


@admin.action(description="Approve pack (Derrick only, note required)")
def approve_pack(modeladmin, request, queryset):
    if request.POST.get("apply"):
        form = NoteForm(request.POST)
        if form.is_valid():
            for p in queryset:
                try:
                    p.approve(request.user, form.cleaned_data["note"])
                    modeladmin.message_user(request, f"Approved {p}", messages.SUCCESS)
                except (ValidationError, PermissionDenied) as exc:
                    modeladmin.message_user(request, f"{p}: {exc}", messages.ERROR)
            return None
    return TemplateResponse(request, "receivables/action_form.html", {**modeladmin.admin_site.each_context(request),
                            "title": "Approve service pack", "form": NoteForm(), "queryset": queryset, "action_name": "approve_pack"})


@admin.register(ServicePack)
class ServicePackAdmin(AuditedModelAdmin):
    list_display = ("service", "version", "status", "approved_by", "approved_at")
    list_filter = ("status",)
    readonly_fields = ("status", "approved_by", "approved_at")
    actions = AuditedModelAdmin.actions + [approve_pack]

    def get_readonly_fields(self, request, obj=None):
        ro = list(self.readonly_fields)
        if obj and obj.status != ServicePack.Status.DRAFT:
            ro += [f.name for f in ServicePack._meta.concrete_fields if f.editable and f.name not in ro]
        return ro


@admin.register(EnquirySample)
class EnquirySampleAdmin(AuditedModelAdmin):
    list_display = ("client", "received_at", "source", "enquiry_type", "first_response_minutes", "followed_up", "qualified", "outcome", "period")
    list_filter = ("client", "period", "outcome")


@admin.register(ProspectAccount)
class ProspectAccountAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("company_name", "client", "status", "confidence", "source", "accessed_on")
    list_filter = ("client", "status", "confidence")
    readonly_fields = ("status", "approval")
    state_choices = ProspectAccount.Status.choices
    transition_label = "Move prospect (reason required)"

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)


@admin.register(ListingAudit)
class ListingAuditAdmin(AuditedModelAdmin):
    list_display = ("client", "audited_on", "ownership_confirmed", "review_count", "average_rating")


@admin.register(ReviewItem)
class ReviewItemAdmin(AuditedModelAdmin):
    list_display = ("client", "received_on", "rating", "theme", "urgent", "status")
    list_filter = ("client", "theme", "urgent", "status")
    readonly_fields = ("status", "approval")
