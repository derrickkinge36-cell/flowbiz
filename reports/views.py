from django.contrib.auth.decorators import permission_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from core.models import audit

from .models import Report


@permission_required("reports.view_report", raise_exception=True)
def report_download(request, pk):
    report = get_object_or_404(Report, pk=pk)
    audit(request.user, "report_exported", report, format="markdown")
    resp = HttpResponse(report.body, content_type="text/markdown; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="flowbiz-report-{report.period_end}.md"'
    return resp
