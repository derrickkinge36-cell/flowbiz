"""CSV import with validation, quarantine and preview before anything is written."""
from django.conf import settings
from django.db import models

from core.models import BaseRecord


class ImportBatch(BaseRecord):
    class Kind(models.TextChoices):
        CONTACTS = "contacts", "Organisations and contacts (CRM)"
        RECEIVABLES = "receivables", "Client receivables"

    class Status(models.TextChoices):
        PREVIEW = "preview", "Preview (nothing written yet)"
        COMMITTED = "committed", "Committed"
        DISCARDED = "discarded", "Discarded"

    kind = models.CharField(max_length=20, choices=Kind.choices)
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT)
    original_filename = models.CharField(max_length=255)
    file_sha256 = models.CharField(max_length=64)
    size_bytes = models.PositiveIntegerField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PREVIEW, editable=False)
    total_rows = models.PositiveIntegerField(default=0)
    valid_rows = models.PositiveIntegerField(default=0)
    quarantined_rows = models.PositiveIntegerField(default=0)
    committed_rows = models.PositiveIntegerField(default=0)
    skipped_rows = models.PositiveIntegerField(default=0)
    dropped_columns = models.JSONField(default=list, blank=True, help_text="Columns ignored (not stored).")
    source_note = models.TextField(blank=True, help_text="Who provided the file, when, and under what authority.")
    committed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    committed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "import batches"
        permissions = [("commit_import", "Can commit an import batch")]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.original_filename} [{self.get_status_display()}]"


class StagedRow(models.Model):
    class Status(models.TextChoices):
        VALID = "valid", "Valid"
        QUARANTINED = "quarantined", "Quarantined"
        COMMITTED = "committed", "Committed"
        SKIPPED = "skipped", "Skipped (already exists, not overwritten)"

    batch = models.ForeignKey(ImportBatch, on_delete=models.CASCADE, related_name="rows")
    row_number = models.PositiveIntegerField()
    data = models.JSONField(default=dict)
    status = models.CharField(max_length=12, choices=Status.choices)
    errors = models.TextField(blank=True)
    result_note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["batch", "row_number"]
