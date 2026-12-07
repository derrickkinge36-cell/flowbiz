from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from clients.models import BillingItem, Client, DataAsset
from core.models import ApprovalRequest
from crm.models import Lead
from delivery.models import Task, WorkException
from knowledge.models import KnowledgeItem


@login_required
def dashboard(request):
    today = timezone.localdate()
    open_tasks = Task.objects.exclude(state__in=["closed", "reported", "executed_by_human"]).select_related("project__client__organisation")
    active_leads = Lead.objects.exclude(stage__in=["won", "lost", "rejected"]).select_related("organisation")
    from collections import Counter
    from governance.models import DataRequest, Incident
    from knowledge.models import Decision
    from reports.models import Report
    from .workspace_views import backup_age_days
    stage_counts = Counter(active_leads.values_list("stage", flat=True))
    stages = [(v, l, stage_counts.get(v, 0)) for v, l in Lead.Stage.choices if stage_counts.get(v)]
    week_ago = timezone.localdate() - timedelta(days=7)
    reports_due = [c for c in Client.objects.exclude(status__in=["former"]).select_related("organisation")
                   if not Report.objects.filter(client=c, period_end__gte=week_ago).exists()]
    ctx = {
        "stages": stages,
        "reports_due": reports_due,
        "incidents": Incident.objects.exclude(state="closed"),
        "data_requests": DataRequest.objects.exclude(state="closed"),
        "open_decisions": Decision.objects.filter(status__in=["open", "proposed"]),
        "backup_age": backup_age_days(),
        "paused_clients": Client.objects.filter(status="paused").select_related("organisation"),
        "today": today,
        "overdue_tasks": [t for t in open_tasks if t.is_overdue],
        "blocked_tasks": open_tasks.filter(state__in=["inputs_incomplete", "exception", "paused"]),
        "leads_due": active_leads.filter(next_action_due__lte=today + timedelta(days=2)).order_by("next_action_due"),
        "stale_leads": sorted([l for l in active_leads if l.days_in_stage >= 14], key=lambda l: -l.days_in_stage),
        "pending_approvals": ApprovalRequest.objects.filter(status="requested"),
        "clients_not_ready": Client.objects.exclude(onboarding_state="ready").select_related("organisation"),
        "retention_due": DataAsset.objects.filter(retain_until__lte=today + timedelta(days=30)).exclude(deletion_status="done"),
        "open_exceptions": WorkException.objects.exclude(status="resolved"),
        "overdue_billing": [b for b in BillingItem.objects.filter(status__in=["issued", "disputed"]) if b.days_overdue],
        "sops_due_review": KnowledgeItem.objects.filter(status="approved", review_date__lte=today + timedelta(days=14)),
    }
    return render(request, "dashboard.html", ctx)


@login_required
def review_queue(request):
    """Everything waiting for a human decision, in one place."""
    from delivery.models import WorkflowTemplate
    from imports.models import ImportBatch
    from receivables.models import ReceivableItem
    from reports.models import Report
    from agents.models import AgentTask
    ctx = {
        "agent_tasks": AgentTask.objects.filter(state__in=["review", "needs_information", "needs_changes", "blocked"]),
        "approvals": ApprovalRequest.objects.filter(status="requested").select_related("client__organisation"),
        "knowledge_drafts": KnowledgeItem.objects.filter(status="draft"),
        "template_drafts": WorkflowTemplate.objects.filter(status="draft").select_related("service"),
        "report_drafts": Report.objects.filter(status="draft")[:20],
        "imports": ImportBatch.objects.filter(status="preview"),
        "receivable_exceptions": ReceivableItem.objects.filter(status__in=["exception", "paused", "client_says_paid"]).select_related("client__organisation"),
    }
    for a in ctx["approvals"]:
        a.refresh_expiry()
    return render(request, "review_queue.html", ctx)
