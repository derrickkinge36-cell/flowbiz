from django.contrib import admin, messages
from django.utils import timezone
from django.utils.html import format_html
from django.urls import reverse

from core.admin_tools import AuditedModelAdmin

from .models import MetricDefinition, MetricObservation, Report
from .services import build_weekly_report


@admin.register(MetricDefinition)
class MetricDefinitionAdmin(AuditedModelAdmin):
    list_display = ("name", "client", "unit", "data_source")


@admin.register(MetricObservation)
class MetricObservationAdmin(AuditedModelAdmin):
    list_display = ("metric", "period_start", "period_end", "value_kind", "value", "denominator", "is_baseline", "source")
    list_filter = ("value_kind", "is_baseline")


@admin.register(Report)
class ReportAdmin(AuditedModelAdmin):
    list_display = ("__str__", "kind", "status", "generated_at", "download")
    list_filter = ("kind", "status")
    readonly_fields = ("generated_at",)

    @admin.display(description="Download")
    def download(self, obj):
        return format_html('<a href="{}">Markdown</a>', reverse("report_download", args=[obj.pk]))
