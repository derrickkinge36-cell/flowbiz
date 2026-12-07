"""Metric definitions, observations and report drafts."""
from django.db import models

from core.models import BaseRecord


class MetricDefinition(BaseRecord):
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT, related_name="metrics")
    name = models.CharField(max_length=120)
    definition = models.TextField(help_text="Precise definition agreed with the client: what counts, what does not.")
    unit = models.CharField(max_length=30, blank=True)
    data_source = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.client or 'FLOWBIZ'}: {self.name}"


class MetricObservation(BaseRecord):
    class Kind(models.TextChoices):
        ACTUAL = "actual", "Actual (from records)"
        ESTIMATE = "estimate", "Estimate"
        NOT_MEASURED = "not_measured", "Not measured"

    metric = models.ForeignKey(MetricDefinition, on_delete=models.PROTECT, related_name="observations")
    period_start = models.DateField()
    period_end = models.DateField()
    value_kind = models.CharField(max_length=15, choices=Kind.choices)
    value = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    denominator = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    is_baseline = models.BooleanField(default=False)
    source = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["metric", "-period_end"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.value_kind == self.Kind.NOT_MEASURED and self.value is not None:
            raise ValidationError("'Not measured' observations must not have a value.")
        if self.value_kind != self.Kind.NOT_MEASURED and self.value is None:
            raise ValidationError("Enter a value, or mark as not measured.")
        if self.value_kind == self.Kind.ACTUAL and not self.source:
            raise ValidationError("Actual values need a source.")


class Report(BaseRecord):
    class Kind(models.TextChoices):
        INTERNAL = "internal", "Internal weekly"
        CLIENT = "client", "Client weekly (draft for human review)"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEWED = "reviewed", "Reviewed by Derrick"

    kind = models.CharField(max_length=10, choices=Kind.choices)
    client = models.ForeignKey("clients.Client", null=True, blank=True, on_delete=models.PROTECT)
    period_start = models.DateField()
    period_end = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    body = models.TextField(help_text="Generated draft. Edit freely; a human sends it.")
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-period_end"]

    def __str__(self):
        return f"{self.get_kind_display()} {self.client or ''} {self.period_start} to {self.period_end}"
