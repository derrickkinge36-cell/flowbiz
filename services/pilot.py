"""Pilot weekly and end-of-pilot reports. Drafts for human review; nothing is sent."""
from django.db.models import Sum
from django.utils import timezone

from core.models import ApprovalRequest, audit
from delivery.models import Task, WorkException
from reports.models import MetricDefinition, MetricObservation, Report

BANNER = "> SYNTHETIC EXAMPLE - NOT A CLIENT RESULT. All names, figures and outcomes are fictional."


def _metrics(client, start, end):
    lines = ["## Agreed metrics", "| Metric | Baseline | Pilot period | Kind | Source |", "|---|---|---|---|---|"]
    defs = MetricDefinition.objects.filter(client=client)
    for m in defs:
        obs = MetricObservation.objects.filter(metric=m)
        base = obs.filter(period_end__lt=start).order_by("-period_end").first() or obs.filter(is_baseline=True).first()
        cur = obs.filter(period_start__gte=start, period_end__lte=end).order_by("-period_end").first()

        def fmt(o):
            if not o:
                return "no record"
            return "not measured" if o.value_kind == "not_measured" else f"{o.value:g}{' / ' + format(o.denominator, 'g') if o.denominator else ''}"
        lines.append(f"| {m.name} | {fmt(base)} | {fmt(cur)} | {cur.get_value_kind_display() if cur else '-'} | {cur.source if cur else '-'} |")
    if not defs.exists():
        lines.append("| (no metric definitions agreed) | | | | |")
    lines += ["", "Only compare figures whose definitions match. Outcomes count only where the client's own records verify them."]
    return lines


def build_pilot_report(brief, actor, *, final=False, period_start=None, period_end=None):
    client = brief.client
    end = period_end or timezone.localdate()
    start = period_start or (brief.start_date if final and brief.start_date else end - timezone.timedelta(days=6))
    title = "End-of-pilot report" if final else "Pilot weekly report"
    lines = ([BANNER, ""] if client.is_synthetic or brief.mode == "synthetic_demo" else [])
    lines += [f"# {title}: {client} / {brief.service.name}",
              f"Period: {start:%d %b %Y} to {end:%d %b %Y} (Africa/Nairobi). DRAFT for human review. Not sent.",
              f"Pilot status: {brief.get_status_display()}. Price status: {brief.get_price_status_display()}.", ""]
    lines += ["## Scope", brief.scope_summary, "", "## Success measures (as agreed)", brief.success_measures, ""]
    lines += _metrics(client, start, end) + [""]
    checkins = brief.checkins.filter(week_ending__gte=start, week_ending__lte=end)
    hours = checkins.aggregate(h=Sum("delivery_hours"))["h"] or 0
    tasks = Task.objects.filter(project__client=client)
    lines += ["## Delivery", f"- FLOWBIZ delivery hours: {hours:g} across {checkins.count()} check-in(s)",
              f"- Tasks: {tasks.count()} total, {tasks.filter(state__in=['approved', 'executed', 'closed']).count()} approved or done",
              f"- Approval requests: {ApprovalRequest.objects.filter(client=client).count()} "
              f"({ApprovalRequest.objects.filter(client=client, status='executed_by_human').count()} carried out by a human)", ""]
    exc = WorkException.objects.filter(project__client=client)
    lines += [f"## Exceptions ({exc.count()})"] + [f"- {e.category}: {e.get_status_display()}" for e in exc[:20]] + ([] if exc.exists() else ["- none"])
    inc = client.incidents.all()
    lines += [f"- Incidents: {inc.count()}", ""]
    lines += ["## Client feedback"] + [f"- Week ending {c.week_ending:%d %b}: {c.client_feedback}" for c in checkins if c.client_feedback] \
        + ([] if any(c.client_feedback for c in checkins) else ["- none recorded"]) + [""]
    if final:
        lines += ["## Exit checklist"] + [f"- [{'x' if ok else ' '}] {name}" for name, ok in brief.exit_checklist()]
        lines += [f"- Decision: {brief.get_exit_decision_display()}", "", "## What we learned", brief.exit_learning or "(not yet recorded)"]
    lines += ["", "Not promised: any result beyond what the client's own records show. No legal, tax or accounting advice."]
    r = Report.objects.create(kind=Report.Kind.CLIENT, client=client, period_start=start, period_end=end, body="\n".join(lines),
                              is_synthetic=client.is_synthetic, created_by=actor)
    audit(actor, "pilot_report_built", brief, report=str(r.pk), final=final)
    return r
