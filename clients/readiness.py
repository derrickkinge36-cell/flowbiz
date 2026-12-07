"""Pilot readiness check. Each line is (check, ok, detail). Read-only."""
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.utils import timezone


def pilot_readiness(client):
    from delivery.models import WorkflowTemplate
    from knowledge.models import KnowledgeItem
    from reports.models import MetricDefinition
    from .models import DataAsset, ScopeVersion

    scopes = client.scopes.filter(status=ScopeVersion.Status.APPROVED)
    services = [s.service for s in scopes]
    assets = client.data_assets.all()
    backups = sorted(Path(settings.DATA_DIR, "backups").glob("*.sqlite3"))
    recent_backup = bool(backups) and (timezone.now().timestamp() - backups[-1].stat().st_mtime) < 7 * 86400
    checks = [
        ("Signed proposal/agreement recorded", bool(client.agreement_reference), client.agreement_reference or "missing"),
        ("Approved scope version", scopes.exists(), ", ".join(f"{s.service.name} v{s.version}" for s in scopes) or "none approved"),
        ("Approved channels recorded", bool(client.approved_channels), client.approved_channels or "missing"),
        ("Named approvers recorded", bool(client.named_approvers), client.named_approvers or "missing"),
        ("Data inventory with confirmed authority", assets.exists() and not assets.exclude(authority_status=DataAsset.Authority.CONFIRMED).exists(),
         f"{assets.count()} asset(s)"),
        ("Retention date on every data asset", assets.exists() and not assets.filter(retain_until__isnull=True).exists(), ""),
        ("Baseline recorded (or 'not measured' with reason)", bool(client.baseline), client.baseline[:60] if client.baseline else "missing"),
        ("Metric definitions agreed", MetricDefinition.objects.filter(client=client).exists(), ""),
        ("Approved workflow template for each scoped service",
         bool(services) and all(WorkflowTemplate.objects.filter(service=s, status="approved").exists() for s in services), ""),
        ("Approved message templates exist",
         KnowledgeItem.objects.filter(kind="template", status="approved").filter(service__in=services).exists() if services else False, ""),
        ("Escalation rules recorded", bool(client.escalation_rules), ""),
        ("Human owner for exceptions", bool(client.human_owner_id), str(client.human_owner or "missing")),
        ("Onboarding gate 'ready' reached", client.onboarding_state == "ready", client.get_onboarding_state_display()),
        ("Pilot brief agreed in writing (real clients)",
         client.is_synthetic or client.pilot_briefs.filter(mode="real_client", status__in=["client_agreed", "running"]).exists(),
         "synthetic client" if client.is_synthetic else ", ".join(b.get_status_display() for b in client.pilot_briefs.all()) or "no brief"),
        ("Database backup in last 7 days", recent_backup, backups[-1].name if backups else "no backups found"),
    ]
    return checks
