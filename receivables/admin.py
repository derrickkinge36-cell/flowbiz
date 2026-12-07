from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.template.response import TemplateResponse

from core.admin_tools import AuditedModelAdmin
from core.models import ApprovalRequest
from knowledge.models import KnowledgeItem

from .models import ReceivableItem
from .services import draft_reminder


def _run(modeladmin, request, queryset, fn, label):
    ok = 0
    for it in queryset:
        try:
            fn(it)
            ok += 1
        except (ValidationError, PermissionDenied) as exc:
            msg = "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc)
            modeladmin.message_user(request, f"{it.invoice_ref}: {msg}", messages.ERROR)
    if ok:
        modeladmin.message_user(request, f"{label}: {ok} item(s).", messages.SUCCESS)


@admin.action(description="Reconcile and flag exceptions (no record changes)")
def reconcile(modeladmin, request, queryset):
    _run(modeladmin, request, queryset, lambda i: i.reconcile(request.user), "Reconciled")


class ReminderForm(forms.Form):
    template = forms.ModelChoiceField(queryset=KnowledgeItem.objects.filter(kind="template", status="approved"))
    channel = forms.ChoiceField(choices=ApprovalRequest.Channel.choices)


class EscalateForm(forms.Form):
    category = forms.ChoiceField(choices=ReceivableItem.Escalation.choices)
    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))


class NoteForm(forms.Form):
    note = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), help_text="Who said what, when.")


def _form_action(form_cls, title, handler):
    def action(modeladmin, request, queryset):
        if request.POST.get("apply"):
            form = form_cls(request.POST)
            if form.is_valid():
                _run(modeladmin, request, queryset, lambda i: handler(i, request.user, form.cleaned_data), title)
                return None
        else:
            form = form_cls()
        return TemplateResponse(request, "receivables/action_form.html", {
            **modeladmin.admin_site.each_context(request), "title": title, "form": form, "queryset": queryset,
            "action_name": request.POST.get("action")})
    action.short_description = title
    action.__name__ = title.lower().replace(" ", "_").replace(",", "")[:40]
    return action


draft_action = _form_action(ReminderForm, "Draft reminder for approval",
                            lambda i, u, d: draft_reminder(i, d["template"], d["channel"], u))
escalate_action = _form_action(EscalateForm, "Escalate and pause contact",
                               lambda i, u, d: i.escalate(u, d["category"], d["note"]))
sent_action = _form_action(NoteForm, "Record reminder sent by human", lambda i, u, d: i.record_sent(u, d["note"]))
says_paid_action = _form_action(NoteForm, "Record client says paid", lambda i, u, d: i.record_client_says_paid(u, d["note"]))
verified_action = _form_action(NoteForm, "Record payment verified by client", lambda i, u, d: i.record_verified_paid(u, d["note"]))


@admin.register(ReceivableItem)
class ReceivableItemAdmin(AuditedModelAdmin):
    list_display = ("invoice_ref", "debtor_name", "client", "currency", "amount", "due_date", "bucket", "client_reported_status", "status", "flag_list", "escalation", "is_synthetic")
    list_filter = ("client", "status", "client_reported_status", "escalation", "is_synthetic")
    search_fields = ("invoice_ref", "debtor_name")
    readonly_fields = ("status", "flags", "escalation", "escalation_note", "reminder_approval", "reminders_sent", "import_batch")
    actions = AuditedModelAdmin.actions + [reconcile, draft_action, escalate_action, sent_action, says_paid_action, verified_action]

    def get_readonly_fields(self, request, obj=None):
        ro = list(self.readonly_fields)
        if obj:  # client-provided facts are not edited after staging
            ro += ["client", "invoice_ref", "debtor_name", "amount", "currency", "issue_date", "due_date", "client_reported_status"]
        return ro

    @admin.display(description="Ageing")
    def bucket(self, obj):
        return obj.ageing_bucket()

    @admin.display(description="Flags")
    def flag_list(self, obj):
        return ", ".join(obj.flags or [])
