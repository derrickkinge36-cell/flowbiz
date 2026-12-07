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
    ctx = {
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
