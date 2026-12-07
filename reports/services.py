"""Build weekly report drafts strictly from recorded data."""
from collections import Counter

from django.utils import timezone

from crm.models import Lead
from delivery.models import Task, WorkException

from .models import MetricObservation, Report


def _fmt(obs):
    if obs.value_kind == MetricObservation.Kind.NOT_MEASURED:
        return "NOT MEASURED"
    v = f"{obs.value:g}"
    if obs.denominator:
        v += f" of {obs.denominator:g}"
    label = "ACTUAL" if obs.value_kind == MetricObservation.Kind.ACTUAL else "ESTIMATE"
    return f"{v} {obs.metric.unit} ({label}; source: {obs.source or 'not recorded'})"


def build_weekly_report(*, period_start, period_end, client=None, actor=None):
    lines = []
    scope = f"Client: {client}" if client else "FLOWBIZ internal"
    if client is not None and client.is_synthetic:
        lines += ["> SYNTHETIC EXAMPLE - NOT A CLIENT RESULT. All names, figures and outcomes are fictional.", ""]
    lines += [f"# Weekly report: {scope}",
              f"Period: {period_start:%d %b %Y} to {period_end:%d %b %Y} (Africa/Nairobi)",
              f"Generated: {timezone.localtime():%d %b %Y %H:%M} EAT. DRAFT for human review. Not sent.", ""]

    tasks = Task.objects.all()
    if client:
        tasks = tasks.filter(project__client=client)
    by_state = Counter(t.get_state_display() for t in tasks)
    overdue = [t for t in tasks if t.is_overdue]
    lines += ["## Delivery", f"Tasks recorded: {tasks.count()}"]
    lines += [f"- {k}: {v}" for k, v in sorted(by_state.items())] or ["- none"]
    lines += [f"Overdue: {len(overdue)}"] + [f"- {t.title} (due {t.due_date:%d %b})" for t in overdue] + [""]

    exc = WorkException.objects.exclude(status=WorkException.Status.RESOLVED)
    if client:
        exc = exc.filter(project__client=client)
    lines += ["## Open exceptions", f"{exc.count()} open"] + [f"- {e.category}: {e.description[:80]}" for e in exc] + [""]

    if not client:
        leads = Lead.objects.all()
        stage_counts = Counter(l.get_stage_display() for l in leads)
        lines += ["## Pipeline", f"Leads recorded: {leads.count()}"]
        lines += [f"- {k}: {v}" for k, v in sorted(stage_counts.items())]
        stale = [l for l in leads if l.days_in_stage >= 14 and l.stage not in (Lead.Stage.WON, Lead.Stage.LOST, Lead.Stage.REJECTED)]
        lines += [f"Leads 14+ days in the same stage: {len(stale)}"] + [f"- {l.organisation.name}: {l.get_stage_display()} for {l.days_in_stage} days" for l in stale] + [""]

    obs = MetricObservation.objects.filter(period_start__gte=period_start, period_end__lte=period_end).select_related("metric")
    if client:
        obs = obs.filter(metric__client=client)
    lines += ["## Metrics (only what was recorded)"]
    if obs:
        for o in obs:
            lines.append(f"- {o.metric.name}: {_fmt(o)}" + (" [baseline]" if o.is_baseline else ""))
    else:
        lines.append("- No metric observations recorded for this period. Nothing is claimed.")
    lines += ["", "## Caveats",
              "- Figures come only from records entered in FLOWBIZ. Missing data is shown as not measured.",
              "- No causal claims. Compare to baseline only where definitions and periods match.",
              "- Synthetic records are included only if present and are labelled [SYNTHETIC]."]
    body = "\n".join(lines)
    report = Report.objects.create(kind=Report.Kind.CLIENT if client else Report.Kind.INTERNAL, client=client,
                                   period_start=period_start, period_end=period_end, body=body,
                                   is_synthetic=bool(client and client.is_synthetic),
                                   created_by=actor if getattr(actor, "is_authenticated", False) else None)
    from core.models import audit
    audit(actor, "report_generated", report)
    return report
