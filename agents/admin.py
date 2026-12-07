import json

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.template.response import TemplateResponse
from django.utils.html import format_html

from core.admin_tools import AuditedModelAdmin
from core.models import ApprovalRequest

from .models import AgentTask
from .roles import ROUTES
from .services import create_task, draft_to_approval_request, review, run_task, submit_result


class AgentTaskForm(forms.ModelForm):
    task_type = forms.ChoiceField(choices=[(k, f"{k} -> {v}") for k, v in sorted(ROUTES.items())])
    provider = forms.ChoiceField(choices=[("manual", "Manual (you paste the result)"), ("mock", "Mock (synthetic testing only)")])

    class Meta:
        model = AgentTask
        fields = ("task_type", "provider", "instructions", "input_refs", "is_synthetic")


def _form_action(form_cls, title, handler):
    def action(modeladmin, request, queryset):
        if request.POST.get("apply"):
            form = form_cls(request.POST)
            if form.is_valid():
                for t in queryset:
                    try:
                        handler(t, request.user, form.cleaned_data)
                        modeladmin.message_user(request, f"{t}: done", messages.SUCCESS)
                    except (ValidationError, PermissionDenied) as exc:
                        msg = "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc)
                        modeladmin.message_user(request, f"{t}: {msg}", messages.ERROR)
                return None
        else:
            form = form_cls()
        return TemplateResponse(request, "receivables/action_form.html", {
            **modeladmin.admin_site.each_context(request), "title": title, "form": form, "queryset": queryset,
            "action_name": request.POST.get("action")})
    action.short_description = title
    action.__name__ = title.lower().replace(" ", "_")[:40]
    return action


class PasteForm(forms.Form):
    result_json = forms.CharField(widget=forms.Textarea(attrs={"rows": 16, "cols": 100}), label="Result JSON")


class ReviewForm(forms.Form):
    decision = forms.ChoiceField(choices=[("accept", "Accept draft"), ("reject", "Reject")])
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}), help_text="Required to accept when QA flagged issues.")


class ToApprovalForm(forms.Form):
    recipient = forms.CharField(help_text="Exact recipient name and address/number")
    channel = forms.ChoiceField(choices=ApprovalRequest.Channel.choices)


@admin.action(description="Run (build context and prompt; mock fills the result)")
def run_selected(modeladmin, request, queryset):
    for t in queryset:
        try:
            run_task(t, request.user)
            modeladmin.message_user(request, f"{t}", messages.SUCCESS)
        except (ValidationError, PermissionDenied, ValueError) as exc:
            modeladmin.message_user(request, f"{t}: {exc}", messages.ERROR)


paste_action = _form_action(PasteForm, "Paste manual result", lambda t, u, d: submit_result(t, d["result_json"], u))
review_action = _form_action(ReviewForm, "Review assistant draft", lambda t, u, d: review(t, u, d["decision"] == "accept", d["note"]))
to_approval_action = _form_action(ToApprovalForm, "Create approval request from draft",
                                  lambda t, u, d: draft_to_approval_request(t, u, recipient=d["recipient"], channel=d["channel"]))


@admin.register(AgentTask)
class AgentTaskAdmin(AuditedModelAdmin):
    form = AgentTaskForm
    list_display = ("task_type", "role", "provider", "state", "qa_outcome", "created_at", "reviewed_by", "is_synthetic")
    list_filter = ("role", "state", "provider", "is_synthetic")
    readonly_fields = ("role", "state", "prompt_box", "context_flags", "result_box", "validation_errors", "qa",
                       "reviewed_by", "reviewed_at", "review_note", "approval_request")
    actions = AuditedModelAdmin.actions + [run_selected, paste_action, review_action, to_approval_action]

    def save_model(self, request, obj, form, change):
        if not change:
            t = create_task(task_type=form.cleaned_data["task_type"], input_refs=form.cleaned_data["input_refs"],
                            actor=request.user, instructions=form.cleaned_data["instructions"],
                            provider=form.cleaned_data["provider"], is_synthetic=form.cleaned_data["is_synthetic"])
            obj.pk = t.pk
            obj._state.adding = False
            obj.refresh_from_db()
            return
        super().save_model(request, obj, form, change)

    def get_readonly_fields(self, request, obj=None):
        ro = list(self.readonly_fields)
        if obj:
            ro += ["task_type", "provider", "input_refs", "instructions"]
        return ro

    @admin.display(description="QA")
    def qa_outcome(self, obj):
        return (obj.qa or {}).get("outcome", "")

    @admin.display(description="Prompt (copy for manual mode)")
    def prompt_box(self, obj):
        return format_html("<pre style='white-space:pre-wrap;max-height:400px;overflow:auto'>{}</pre>", obj.prompt or "")

    @admin.display(description="Result")
    def result_box(self, obj):
        return format_html("<pre style='white-space:pre-wrap'>{}</pre>", json.dumps(obj.result, indent=2, ensure_ascii=False) if obj.result else "")
