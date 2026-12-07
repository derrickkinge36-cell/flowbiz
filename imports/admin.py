from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse

from clients.models import Client
from core.admin_tools import AuditedModelAdmin

from .models import ImportBatch, StagedRow
from .services import commit_batch, discard_batch, stage_csv


class UploadForm(forms.Form):
    kind = forms.ChoiceField(choices=ImportBatch.Kind.choices)
    client = forms.ModelChoiceField(queryset=Client.objects.all(), required=False, help_text="Required for receivables.")
    file = forms.FileField(help_text="CSV only, up to 2 MB and 5,000 rows.")
    source_note = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), help_text="Who provided it, when, and under what authority.")
    is_synthetic = forms.BooleanField(required=False, label="This is synthetic/test data")


class StagedRowInline(admin.TabularInline):
    model = StagedRow
    extra = 0
    can_delete = False
    fields = ("row_number", "status", "data", "errors", "result_note")
    readonly_fields = fields
    def has_add_permission(self, request, obj=None): return False


@admin.action(description="Commit VALID rows (quarantined rows are never written)")
def commit_selected(modeladmin, request, queryset):
    for b in queryset:
        try:
            b = commit_batch(b, request.user)
            modeladmin.message_user(request, f"{b}: {b.committed_rows} written, {b.skipped_rows} skipped (existing, not overwritten), {b.quarantined_rows} quarantined.", messages.SUCCESS)
        except (ValidationError, PermissionDenied) as exc:
            modeladmin.message_user(request, f"{b}: {exc}", messages.ERROR)


@admin.action(description="Discard (clears staged data)")
def discard_selected(modeladmin, request, queryset):
    for b in queryset:
        try:
            discard_batch(b, request.user, "Discarded in admin")
            modeladmin.message_user(request, f"Discarded {b}", messages.SUCCESS)
        except ValidationError as exc:
            modeladmin.message_user(request, f"{b}: {exc}", messages.ERROR)


@admin.register(ImportBatch)
class ImportBatchAdmin(AuditedModelAdmin):
    list_display = ("original_filename", "kind", "client", "status", "total_rows", "valid_rows", "quarantined_rows", "committed_rows", "skipped_rows", "created_at")
    list_filter = ("kind", "status")
    readonly_fields = ("kind", "client", "original_filename", "file_sha256", "size_bytes", "status", "total_rows", "valid_rows",
                       "quarantined_rows", "committed_rows", "skipped_rows", "dropped_columns", "committed_by", "committed_at")
    inlines = [StagedRowInline]
    actions = AuditedModelAdmin.actions + [commit_selected, discard_selected]
    change_list_template = "imports/changelist.html"

    def has_add_permission(self, request):
        return False  # use the upload page

    def get_urls(self):
        return [path("upload/", self.admin_site.admin_view(self.upload_view), name="imports_upload")] + super().get_urls()

    def upload_view(self, request):
        if not request.user.has_perm("imports.add_importbatch"):
            raise PermissionDenied
        form = UploadForm(request.POST or None, request.FILES or None)
        if request.method == "POST" and form.is_valid():
            f = form.cleaned_data["file"]
            try:
                batch = stage_csv(raw=f.read(2 * 1024 * 1024 + 1), filename=f.name, kind=form.cleaned_data["kind"],
                                  client=form.cleaned_data["client"], actor=request.user,
                                  source_note=form.cleaned_data["source_note"], is_synthetic=form.cleaned_data["is_synthetic"])
                self.message_user(request, f"Staged {batch.total_rows} rows: {batch.valid_rows} valid, {batch.quarantined_rows} quarantined. Nothing written yet. Review, then use 'Commit VALID rows'.", messages.SUCCESS)
                return redirect(reverse("admin:imports_importbatch_change", args=[batch.pk]))
            except ValidationError as exc:
                form.add_error(None, "; ".join(exc.messages))
        return TemplateResponse(request, "imports/upload.html", {**self.admin_site.each_context(request), "form": form, "title": "Import CSV (preview first)"})
