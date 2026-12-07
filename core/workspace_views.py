"""Founder workspace pages. Read-only views; all changes still go through gated model methods/admin."""
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from clients.models import BillingItem, Client, DataAsset
from clients.lifecycle import client_lifecycle
from clients.readiness import pilot_readiness
from core.models import ApprovalRequest, AuditEvent
from crm.models import Lead
from delivery.models import Task, WorkException
from knowledge.models import Decision, KnowledgeItem


@login_required
@permission_required("clients.view_client", raise_exception=True)
def client_workspace(request, pk):
    client = get_object_or_404(Client.objects.select_related("organisation", "human_owner"), pk=pk)
    # Every query below is scoped to this one client.
    from governance.models import DataRequest, Incident
    from receivables.models import ReceivableItem
    from reports.models import MetricDefinition, MetricObservation, Report
    ctx = {
        "client": client,
        "readiness": pilot_readiness(client),
        "lifecycle": client_lifecycle(client),
        "support": client.support_issues.exclude(status="resolved"),
        "briefs": client.pilot_briefs.select_related("service"),
        "scopes": client.scopes.select_related("service"),
        "assets": client.data_assets.all(),
        "projects": client.projects.select_related("service", "template"),
        "tasks": Task.objects.filter(project__client=client).exclude(state="closed").select_related("project"),
        "exceptions": WorkException.objects.filter(project__client=client).exclude(status="resolved"),
        "approvals": ApprovalRequest.objects.filter(client=client)[:20],
        "metrics": MetricDefinition.objects.filter(client=client),
        "observations": MetricObservation.objects.filter(metric__client=client).select_related("metric")[:20],
        "reports": Report.objects.filter(client=client)[:10],
        "receivables": ReceivableItem.objects.filter(client=client).values("status").annotate(n=Count("id")),
        "billing": client.billing_items.all(),
        "incidents": Incident.objects.filter(client=client),
        "data_requests": DataRequest.objects.filter(client=client),
        "knowledge": KnowledgeItem.objects.filter(client=client),
    }
    AuditEvent.objects.create(actor=request.user, action="client_workspace_viewed", object_type="clients.Client", object_id=str(client.pk))
    return render(request, "workspace/client.html", ctx)


@login_required
@permission_required("crm.view_lead", raise_exception=True)
def lead_summary(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("organisation", "primary_contact", "service", "source"), pk=pk)
    return render(request, "workspace/lead_summary.html", {"lead": lead, "evidence": lead.evidence.select_related("source"),
                                                            "interviews": lead.organisation.interviews.all(),
                                                            "events": lead.events.all()[:20], "now": timezone.localtime()})


@login_required
@permission_required("knowledge.view_knowledgeitem", raise_exception=True)
def knowledge_history(request, key):
    versions = KnowledgeItem.objects.filter(key=key).select_related("owner", "reviewed_by", "client", "service").order_by("client_id", "-version")
    events = AuditEvent.objects.filter(object_type="knowledge.KnowledgeItem", object_id__in=[str(v.pk) for v in versions])
    return render(request, "workspace/knowledge_history.html", {"key": key, "versions": versions, "events": events})


@login_required
@permission_required("clients.view_dataasset", raise_exception=True)
def retention_queue(request):
    today = timezone.localdate()
    assets = DataAsset.objects.exclude(deletion_status="done").select_related("client__organisation")
    return render(request, "workspace/retention.html", {
        "overdue": assets.filter(retain_until__lt=today), "soon": assets.filter(retain_until__gte=today, retain_until__lte=today + timedelta(days=30)),
        "no_date": assets.filter(retain_until__isnull=True), "today": today})


@login_required
@permission_required("clients.view_billingitem", raise_exception=True)
def billing_report(request):
    items = BillingItem.objects.select_related("client__organisation").order_by("status", "due_on")
    totals = {}
    for b in items:
        totals.setdefault((b.get_status_display(), b.currency), [0, 0])
        totals[(b.get_status_display(), b.currency)][0] += 1
        totals[(b.get_status_display(), b.currency)][1] += b.amount
    from clients.models import Expense
    today = timezone.localdate()
    month = request.GET.get("month") or f"{today:%Y-%m}"
    try:
        y, m = (int(x) for x in month.split("-"))
    except ValueError:
        y, m = today.year, today.month
    exp = Expense.objects.filter(spent_on__year=y, spent_on__month=m)
    by_cat = {}
    for e in exp:
        by_cat.setdefault((e.get_category_display(), e.currency), [0, 0])
        by_cat[(e.get_category_display(), e.currency)][0] += 1
        by_cat[(e.get_category_display(), e.currency)][1] += e.amount
    month_items = items.filter(issued_on__year=y, issued_on__month=m)
    return render(request, "workspace/billing.html", {"items": items, "totals": sorted((k[0], k[1], v[0], v[1]) for k, v in totals.items()),
                                                      "today": today, "month": f"{y:04d}-{m:02d}", "expenses": exp,
                                                      "exp_totals": sorted((k[0], k[1], v[0], v[1]) for k, v in by_cat.items()),
                                                      "no_receipt": exp.filter(receipt_reference=""), "month_items": month_items})


def backup_age_days():
    backups = sorted(Path(settings.DATA_DIR, "backups").glob("*.sqlite3"), key=lambda p: p.stat().st_mtime)
    if not backups:
        return None
    return int((timezone.now().timestamp() - backups[-1].stat().st_mtime) // 86400)
