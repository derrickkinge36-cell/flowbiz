from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.template.response import TemplateResponse

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from django.utils.html import format_html_join

from .models import EnquirySample, ListingAudit, PilotBrief, PilotCheckIn, ProspectAccount, ReviewItem, ServicePack
from .pilot import build_pilot_report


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


class StatusForm(forms.Form):
    status = forms.ChoiceField(choices=[("draft", "DRAFT"), ("ready_for_derrick", "READY FOR DERRICK"),
                                        ("needs_professional_review", "NEEDS PROFESSIONAL REVIEW")])
    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))


@admin.action(description="Set review status (draft / ready / needs professional review)")
def set_status(modeladmin, request, queryset):
    if request.POST.get("apply"):
        form = StatusForm(request.POST)
        if form.is_valid():
            for p in queryset:
                try:
                    p.set_review_status(request.user, form.cleaned_data["status"], form.cleaned_data["note"])
                    modeladmin.message_user(request, f"{p}: updated", messages.SUCCESS)
                except ValidationError as exc:
                    modeladmin.message_user(request, f"{p}: {'; '.join(exc.messages)}", messages.ERROR)
            return None
    return TemplateResponse(request, "receivables/action_form.html", {**modeladmin.admin_site.each_context(request),
                            "title": "Set service pack review status", "form": StatusForm(), "queryset": queryset, "action_name": "set_status"})


@admin.register(ServicePack)
class ServicePackAdmin(AuditedModelAdmin):
    list_display = ("service", "version", "status", "approved_by", "approved_at")
    list_filter = ("status",)
    readonly_fields = ("status", "review_note", "approved_by", "approved_at")
    actions = AuditedModelAdmin.actions + [set_status, approve_pack]

    def get_readonly_fields(self, request, obj=None):
        ro = list(self.readonly_fields)
        if obj and obj.status in (ServicePack.Status.APPROVED, ServicePack.Status.RETIRED):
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


class PilotCheckInInline(admin.TabularInline):
    model = PilotCheckIn
    extra = 1
    fields = ("week_ending", "delivery_hours", "client_feedback", "issues", "is_synthetic")


def _report_action(final):
    @admin.action(description="Build end-of-pilot report (draft)" if final else "Build pilot weekly report (draft)")
    def act(modeladmin, request, queryset):
        for b in queryset:
            r = build_pilot_report(b, request.user, final=final)
            modeladmin.message_user(request, f"Draft report created for {b.client}: Reports > {r}", messages.SUCCESS)
    act.__name__ = "build_end_report" if final else "build_weekly_pilot_report"
    return act


@admin.register(PilotBrief)
class PilotBriefAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("client", "service", "mode", "status", "price_status", "counsel_review", "exit_decision")
    list_filter = ("mode", "status", "price_status", "service")
    readonly_fields = ("status", "open_placeholders", "exit_checklist_view", "approved_by", "approved_at", "terms_hash")
    inlines = [PilotCheckInInline]
    state_choices = PilotBrief.Status.choices
    transition_label = "Move pilot brief (reason required)"
    actions = AuditedModelAdmin.actions + [_report_action(False), _report_action(True)]
    fieldsets = (
        ("Pilot", {"fields": ("client", "service", "service_pack", "mode", "status", "open_placeholders")}),
        ("Problem and scope", {"fields": ("problem", "scope_summary", "included_work", "excluded_work")}),
        ("Terms (placeholders until Derrick decides)", {"fields": ("duration", "start_date", "end_date", "price_status", "price_amount",
                                                                   "currency", "eligibility", "workload_cap", "success_measures")}),
        ("Data, channels and people", {"fields": ("data_handling", "channels", "approvers", "human_contacts", "response_expectations",
                                                   "review_schedule", "exit_and_retention")}),
        ("Approvals", {"fields": ("counsel_review", "counsel_note", "client_agreement_ref", "approved_by", "approved_at", "terms_hash")}),
        ("Exit checklist", {"fields": ("exit_checklist_view", "exit_decision", "exit_data_returned", "exit_retention_recorded",
                                       "exit_access_revoked", "exit_report_done", "exit_learning")}),
        ("Record", {"fields": ("is_synthetic", "data_class")}),
    )

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)

    @admin.display(description="Open placeholders")
    def open_placeholders(self, obj):
        return ", ".join(obj.placeholders()) or "none" if obj.pk else ""

    @admin.display(description="Exit checklist")
    def exit_checklist_view(self, obj):
        if not obj.pk:
            return ""
        return format_html_join("", "<div>{} {}</div>", (("[x]" if ok else "[ ]", name) for name, ok in obj.exit_checklist()))
