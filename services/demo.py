"""Synthetic end-to-end demo runs for each service. Fictional data only. Nothing is approved automatically."""
import random
from datetime import timedelta
from decimal import Decimal
from statistics import median

from django.db import transaction
from django.utils import timezone

from clients.models import Client, DataAsset, ScopeVersion
from core.models import ApprovalRequest
from crm.models import Organisation
from delivery.models import Project, Service, WorkflowTemplate
from reports.models import MetricDefinition, MetricObservation
from reports.services import build_weekly_report

from .models import EnquirySample, ListingAudit, PilotBrief, PilotCheckIn, ProspectAccount, ReviewItem, ServicePack

TAG = "[SYNTHETIC]"
NAMES = {"whatsapp-conversion": "Mfano Bakery", "b2b-leads": "Kilele IT Services",
         "receivables-admin": "Baraka Hardware Supplies", "maps-reviews": "Upendo Salon"}


def _client(code, me):
    svc = Service.objects.get(code=code)
    org = Organisation.objects.create(name=f"{TAG} {NAMES[code]} (demo)", sector="fictional", location="Kenya (fictional)",
                                      relationship="pilot", is_synthetic=True, created_by=me)
    c = Client.objects.create(organisation=org, human_owner=me, is_synthetic=True, created_by=me,
                              agreement_reference="FICTIONAL: demo pilot letter", approved_channels="Client-owned accounts; client sends",
                              named_approvers="Fictional owner", baseline="Synthetic baseline recorded from fictional sample",
                              escalation_rules="Complaints, disputes, threats, sensitive cases go to the owner (fictional)")
    ScopeVersion.objects.create(client=c, service=svc, summary="FICTIONAL demo scope", status="approved", approved_by=me,
                                approved_at=timezone.now(), is_synthetic=True)
    DataAsset.objects.create(client=c, name="Fictional demo data", purpose="Demonstration only", authority_status="confirmed",
                             retain_until=timezone.localdate() + timedelta(days=60), is_synthetic=True)
    for g in ["authorised", "scope_confirmed", "data_access_approved", "baseline_agreed", "kickoff"]:
        c.move_onboarding(g, me, "Synthetic demo")
    pack = ServicePack.objects.filter(service=svc).first()
    for m in (pack.metric_definitions if pack else []):
        MetricDefinition.objects.create(client=c, name=m["name"], definition=m["definition"] + f" (denominator: {m['denominator']})",
                                        unit=m["unit"], data_source="Synthetic demo data", is_synthetic=True)
    tpl = WorkflowTemplate.objects.filter(service=svc).order_by("-version").first()
    p = Project.objects.create(client=c, service=svc, template=tpl, name=f"Demo: {svc.name}", owner=me, is_synthetic=True, created_by=me)
    tasks = p.create_tasks_from_template(me)
    for t in tasks[:2]:
        t.move_to("ready", me, "Synthetic demo")
        t.move_to("in_progress", me, "Synthetic demo")
        t.move_to("qa", me, "Synthetic demo")
        t.move_to("review", me, "Synthetic demo")
    return c


def _obs(client, name, value, start, end, denominator=None, kind="actual"):
    m = MetricDefinition.objects.filter(client=client, name=name).first()
    if m:
        MetricObservation.objects.create(metric=m, period_start=start, period_end=end, value_kind=kind,
                                         value=None if kind == "not_measured" else Decimal(value),
                                         denominator=denominator, source="Synthetic demo sample", is_synthetic=True)


def demo_whatsapp(me):
    c = _client("whatsapp-conversion", me)
    rnd = random.Random(42)
    now = timezone.now()
    for period, delay, fu in (("baseline", (30, 600), 0.3), ("pilot", (5, 120), 0.8)):
        for i in range(20):
            answered = rnd.random() > (0.25 if period == "baseline" else 0.05)
            EnquirySample.objects.create(client=c, received_at=now - timedelta(days=rnd.randint(1, 20), hours=rnd.randint(0, 12)),
                                         source=rnd.choice(["WhatsApp link", "Instagram", "Referral"]), enquiry_type=rnd.choice(["cake order", "price", "delivery"]),
                                         within_hours=rnd.random() > 0.3, first_response_minutes=rnd.randint(*delay) if answered else None,
                                         followed_up=rnd.random() < fu, qualified=rnd.random() < 0.6, period=period, is_synthetic=True)
    today = timezone.localdate()
    for period, start in (("baseline", today - timedelta(days=27)), ("pilot", today - timedelta(days=6))):
        qs = EnquirySample.objects.filter(client=c, period=period)
        times = [e.first_response_minutes for e in qs if e.first_response_minutes is not None]
        _obs(c, "Median first response (minutes)", median(times), start, start + timedelta(days=6), denominator=len(times))
        _obs(c, "Qualified enquiries", sum(1 for e in qs if e.qualified), start, start + timedelta(days=6), denominator=qs.count())
    _obs(c, "Orders/bookings from enquiries", None, today - timedelta(days=6), today, kind="not_measured")
    ApprovalRequest.objects.create(action_type="approve_response_library_entry", client=c, recipient="Client approver (fictional)",
                                   channel="document", payload="Hello, thank you for contacting Mfano Bakery. Sorry we missed your message. Are you still looking for a cake for this weekend? Reply STOP if you prefer not to hear from us.",
                                   requested_by=me, is_synthetic=True, created_by=me)
    return c


def demo_b2b(me):
    c = _client("b2b-leads", me)
    rows = [("Alpha Logistics (fictional)", "candidate"), ("Beta Clinics (fictional)", "approved_for_outreach"),
            ("Gamma Schools (fictional)", "rejected"), ("Delta Insurance Agency (fictional)", "sent_by_human"),
            ("Epsilon Builders (fictional)", "appointment_booked"), ("Zeta Hotels (fictional)", "suppressed")]
    for name, target in rows:
        a = ProspectAccount.objects.create(client=c, company_name=f"{TAG} {name}", sector="fictional", location="Nairobi (fictional)",
                                           source="FICTIONAL directory listing", fit_evidence="Fictional: 20-50 staff, uses outsourced IT",
                                           confidence="medium", role_to_contact="Operations manager", is_synthetic=True, created_by=me)
        path = {"candidate": [], "approved_for_outreach": ["approved_for_outreach"], "rejected": ["rejected"],
                "suppressed": ["suppressed"], "sent_by_human": ["approved_for_outreach", "drafted", "sent_by_human"],
                "appointment_booked": ["approved_for_outreach", "drafted", "sent_by_human", "replied", "appointment_booked"]}[target]
        for step in path:
            if step == "drafted":
                ap = ApprovalRequest.objects.create(action_type="send_outreach", client=c, recipient=f"Operations manager, {name}",
                                                    channel="email", payload=f"Hello, we support firms like {name} with IT. Would a 20-minute call next week be useful?",
                                                    requested_by=me, is_synthetic=True, created_by=me)
                a.approval = ap
                a.save(update_fields=["approval"])
            if step == "sent_by_human":
                a.approval.approve(me, "Synthetic demo")
                a.approval.record_human_execution(me, "Synthetic demo: human send")
            a.move_to(step, me, "Synthetic demo")
    return c


def demo_receivables(me):
    from imports.services import commit_batch, stage_csv
    from knowledge.models import KnowledgeItem
    from receivables.models import ReceivableItem
    c = _client("receivables-admin", me)
    today = timezone.localdate()
    lines = ["invoice_ref,debtor_name,debtor_contact,amount,due_date,status"]
    for i, (days, status, contact) in enumerate([(45, "open", "a@example.com"), (20, "open", "b@example.com"), (75, "open", ""),
                                                  (10, "disputed", "d@example.com"), (-5, "open", "e@example.com"), (95, "paid", "f@example.com")], 1):
        lines.append(f"DEMO-{i:03d},{TAG} Customer {i},{contact},{1500 * i},{(today - timedelta(days=days)).isoformat()},{status}")
    b = stage_csv(raw="\n".join(lines).encode(), filename="SYNTHETIC_demo_ar.csv", kind="receivables", actor=me, client=c,
                  source_note="Synthetic demo", is_synthetic=True)
    commit_batch(b, me)
    for it in ReceivableItem.objects.filter(client=c):
        it.reconcile(me)
    item = next((i for i in ReceivableItem.objects.filter(client=c, status="reconciled_ok").order_by("invoice_ref")
                 if "not_yet_due" not in (i.flags or []) and i.debtor_contact), None)
    tpl = KnowledgeItem.objects.filter(key="receivables-reminder-neutral").order_by("-version").first()
    if item and tpl:
        # Demo shows the draft text that WOULD go for approval; the global template itself is NOT approved here.
        from receivables.services import qa_reminder_text, render_template
        text = render_template(tpl.body, item)
        qa_reminder_text(text)
        ApprovalRequest.objects.create(action_type="send_receivable_reminder", client=c, recipient=f"{item.debtor_name} <{item.debtor_contact}>",
                                       channel="email", payload=text, scope_note=f"Invoice {item.invoice_ref} (synthetic, template still DRAFT)",
                                       requested_by=me, is_synthetic=True, created_by=me)
    return c


def demo_maps(me):
    c = _client("maps-reviews", me)
    ListingAudit.objects.create(client=c, ownership_confirmed=True, category_ok=True, hours_ok=False, services_listed=False,
                                contact_ok=True, photos_count=4, duplicates_found=False, review_count=37, average_rating=Decimal("4.20"),
                                notes="Fictional audit: hours outdated, services not listed.", is_synthetic=True, created_by=me)
    today = timezone.localdate()
    data = [(5, "Lovely braids, friendly staff (fictional)", "staff", False), (2, "Waited 1 hour past my booking (fictional)", "wait", False),
            (4, "Good value (fictional)", "price", False), (1, "Allergic reaction after treatment, want compensation (fictional)", "quality", True),
            (5, "Great service (fictional)", "service", False)]
    reviews = [ReviewItem.objects.create(client=c, received_on=today - timedelta(days=i), rating=r, excerpt=t, theme=th, urgent=u,
                                         is_synthetic=True, created_by=me) for i, (r, t, th, u) in enumerate(data)]
    reviews[1].draft_reply(me, "Thank you for telling us, and we're sorry about the wait. We're changing how we schedule bookings. "
                               "Please contact us directly so we can make it right.")
    return c


@transaction.atomic
def seed_all(me):
    clients = [demo_whatsapp(me), demo_b2b(me), demo_receivables(me), demo_maps(me)]
    today = timezone.localdate()
    for c in clients:
        build_weekly_report(period_start=today - timedelta(days=6), period_end=today, client=c, actor=me)
    wa = clients[0]
    brief = PilotBrief.objects.create(
        client=wa, service=Service.objects.get(code="whatsapp-conversion"),
        service_pack=ServicePack.objects.filter(service__code="whatsapp-conversion").first(), mode=PilotBrief.Mode.SYNTHETIC,
        problem="Fictional: evening cake enquiries go unanswered until the next morning.",
        scope_summary="Fictional: map enquiry journey, draft response library, pilot on evening enquiries.",
        included_work="Journey map, response library draft, weekly review.", excluded_work="Sending messages; operating the account.",
        data_handling="Fictional: counts only, no names or numbers.", channels="Client's own WhatsApp Business (fictional)",
        approvers="Fictional owner", start_date=today - timedelta(days=13), is_synthetic=True, created_by=me)
    for i, (hrs, fb) in enumerate([(Decimal("4.5"), "Fictional: library is easy to use."), (Decimal("3"), "Fictional: staff want a shorter after-hours reply.")]):
        PilotCheckIn.objects.create(brief=brief, week_ending=today - timedelta(days=7 * (1 - i)), delivery_hours=hrs,
                                    client_feedback=fb, is_synthetic=True, created_by=me)
    return clients
