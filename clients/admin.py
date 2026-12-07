from django.contrib import admin

from core.admin_tools import AuditedModelAdmin, TransitionAdminMixin

from .models import BillingItem, Client, DataAsset, Expense, ScopeVersion


class ScopeInline(admin.StackedInline):
    model = ScopeVersion
    extra = 0


class DataAssetInline(admin.StackedInline):
    model = DataAsset
    extra = 0


@admin.register(Client)
class ClientAdmin(TransitionAdminMixin, AuditedModelAdmin):
    list_display = ("organisation", "status", "onboarding_state", "human_owner", "workspace", "is_synthetic")
    list_filter = ("status", "onboarding_state", "is_synthetic")
    readonly_fields = ("onboarding_state", "readiness")
    inlines = [ScopeInline, DataAssetInline]

    @admin.display(description="Workspace")
    def workspace(self, obj):
        from django.urls import reverse
        from django.utils.html import format_html
        return format_html('<a href="{}">Open</a>', reverse("client_workspace", args=[obj.pk]))

    @admin.display(description="Pilot readiness")
    def readiness(self, obj):
        from django.utils.html import format_html_join
        from .readiness import pilot_readiness
        if not obj.pk:
            return "-"
        return format_html_join("", "<div>{} {} <small>{}</small></div>",
                                (("✔" if ok else "✘", name, detail) for name, ok, detail in pilot_readiness(obj)))
    transition_label = "Pass onboarding gate (reason required)"
    state_choices = Client.Onboarding.choices

    def do_transition(self, obj, to_state, user, reason):
        obj.move_onboarding(to_state, user, reason)


@admin.register(ScopeVersion)
class ScopeVersionAdmin(AuditedModelAdmin):
    list_display = ("client", "service", "version", "status", "approved_by", "approved_at")
    list_filter = ("status", "service")


@admin.register(DataAsset)
class DataAssetAdmin(AuditedModelAdmin):
    list_display = ("client", "name", "classification", "authority_status", "retain_until", "deletion_status")
    list_filter = ("classification", "authority_status", "deletion_status")


@admin.register(BillingItem)
class BillingItemAdmin(AuditedModelAdmin):
    list_display = ("client", "kind", "invoice_reference", "description", "currency", "amount", "due_on", "status", "payment_status_source", "days_overdue")
    list_filter = ("kind", "status")


@admin.register(Expense)
class ExpenseAdmin(AuditedModelAdmin):
    list_display = ("spent_on", "supplier", "category", "currency", "amount", "paid_from", "receipt_reference", "checked_by_accountant")
    list_filter = ("category", "checked_by_accountant", "spent_on")
    date_hierarchy = "spent_on"
    search_fields = ("supplier", "description")
