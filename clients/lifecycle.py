"""Client lifecycle stepper (read-only). Each step: (number, name, state, detail). state is done / current / todo."""


def client_lifecycle(client):
    from crm.models import Lead
    from delivery.models import Task, WorkException
    from reports.models import Report
    O = client.Onboarding
    briefs = list(client.pilot_briefs.all()) if hasattr(client, "pilot_briefs") else []
    brief = briefs[0] if briefs else None
    tasks = Task.objects.filter(project__client=client)
    won = Lead.objects.filter(organisation=client.organisation, stage="won").exists()
    open_exc = WorkException.objects.filter(project__client=client).exclude(status="resolved").count()
    reports = Report.objects.filter(client=client).count()
    checks = [
        ("Opportunity accepted by a human", won or client.gate_reached(O.AUTHORISED),
         "lead won" if won else ("agreement recorded" if client.agreement_reference else "record the agreement")),
        ("Scope / proposal approved", client.scopes.filter(status="approved").exists(),
         ", ".join(f"{s.service.name} v{s.version}" for s in client.scopes.filter(status="approved")) or "no approved scope"),
        ("Onboarding: approvers, data authority, access, baseline", client.gate_reached(O.BASELINE_AGREED),
         client.get_onboarding_state_display()),
        ("Kickoff and client responsibilities", client.gate_reached(O.KICKOFF),
         "pilot brief: " + (brief.get_status_display() if brief else "none") if not client.is_synthetic else "synthetic client"),
        ("Project and tasks from the service package", tasks.exists(), f"{tasks.count()} task(s)"),
        ("Weekly delivery, QA, review", tasks.filter(state__in=["review", "approved", "executed", "closed"]).exists(),
         f"{open_exc} open exception(s), {client.support_issues.exclude(status='resolved').count()} open support issue(s)"),
        ("Weekly and end-of-pilot reports", reports > 0, f"{reports} report(s)"),
        ("Stop / extend / paid decision", bool(brief and brief.exit_decision != "undecided"),
         brief.get_exit_decision_display() if brief else "no pilot brief"),
        ("Close: report, data return/deletion, access revoked, learning", bool(brief and brief.status == "closed"),
         ", ".join(n for n, ok in brief.exit_checklist() if not ok) or "complete" if brief else "no pilot brief"),
    ]
    out, current_set = [], False
    for i, (name, done, detail) in enumerate(checks, 1):
        state = "done" if done else ("current" if not current_set else "todo")
        current_set = current_set or not done
        out.append((i, name, state, detail))
    return out
