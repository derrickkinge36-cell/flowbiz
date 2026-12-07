from django.contrib import admin

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import Contact, Evidence, Interview, Lead, Organisation, PipelineEvent, Source


class ContactInline(admin.TabularInline):
    model = Contact
    extra = 0
    fields = ("full_name", "role", "preferred_channel", "contact_permission", "suppressed")


@admin.register(Organisation)
class OrganisationAdmin(AuditedModelAdmin):
    list_display = ("name", "sector", "location", "relationship", "is_synthetic")
    list_filter = ("relationship", "sector", "is_synthetic")
    search_fields = ("name",)
    inlines = [ContactInline]


@admin.register(Contact)
class ContactAdmin(AuditedModelAdmin):
    list_display = ("full_name", "organisation", "role", "contact_permission", "suppressed", "is_synthetic")
    list_filter = ("contact_permission", "suppressed", "is_synthetic")
    search_fields = ("full_name", "organisation__name")


@admin.register(Source)
class SourceAdmin(AuditedModelAdmin):
    list_display = ("title", "kind", "accessed_on")
    list_filter = ("kind",)


@admin.register(Interview)
class InterviewAdmin(AuditedModelAdmin):
    list_display = ("organisation", "held_on", "interviewee_type", "urgency")
    list_filter = ("interviewee_type",)


@admin.register(Evidence)
class EvidenceAdmin(AuditedModelAdmin):
    list_display = ("statement", "kind", "confidence", "source", "observed_on")
    list_filter = ("kind", "confidence")


class PipelineEventInline(admin.TabularInline):
    model = PipelineEvent
    extra = 0
    can_delete = False
    readonly_fields = ("created_at", "from_stage", "to_stage", "actor", "reason")
    fields = readonly_fields
    def has_add_permission(self, request, obj=None): return False


@admin.register(Lead)
class LeadAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("organisation", "service", "stage", "days_in_stage", "qualification_score", "next_action", "next_action_due", "source", "loss_reason", "is_synthetic")
    list_filter = ("stage", "service", "confidence", "loss_reason", "source", "is_synthetic")
    search_fields = ("organisation__name", "next_action")
    readonly_fields = ("stage", "stage_changed_at", "qualification_score", "summary_link")
    inlines = [PipelineEventInline]

    @admin.display(description="Discovery summary")
    def summary_link(self, obj):
        from django.urls import reverse
        from django.utils.html import format_html
        return format_html('<a href="{}">Printable summary</a>', reverse("lead_summary", args=[obj.pk])) if obj.pk else "-"
    transition_label = "Move pipeline stage (reason required)"
    state_choices = Lead.Stage.choices

    def do_transition(self, obj, to_state, user, reason):
        obj.move_to(to_state, user, reason)
