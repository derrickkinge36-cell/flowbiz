"""Prospect showcase. Read-only, synthetic-only, demo mode only (see core.middleware.DemoModeMiddleware)."""
import re
from collections import Counter
from statistics import median

from django.http import Http404
from django.shortcuts import render

from clients.models import Client
from core.models import ApprovalRequest
from delivery.models import Service, Task
from receivables.models import ReceivableItem
from reports.models import Report

from .models import EnquirySample, ListingAudit, ProspectAccount, ReviewItem, ServicePack

ORDER = ["whatsapp-conversion", "b2b-leads", "receivables-admin", "maps-reviews"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def _mask(text):
    return EMAIL.sub("[contact hidden]", text or "")


def _legacy_public():
    from website import content
    return content.LEGACY_SHOWCASE_PUBLIC


def _visible_codes():
    # LEGACY walkthroughs of the previous offer. Hidden unless website.content.LEGACY_SHOWCASE_PUBLIC is True;
    # receivables stays hidden even then (C-008).
    if not _legacy_public():
        return []
    return [c for c in ORDER if c != "receivables-admin"]


def _services():
    codes = _visible_codes()
    svcs = {s.code: s for s in Service.objects.filter(code__in=codes)}
    return [svcs[c] for c in codes if c in svcs]


def showcase_home(request):
    cards = []
    for s in _services():
        pack = ServicePack.objects.filter(service=s).order_by("-version").first()
        cards.append({"service": s, "pack": pack})
    return render(request, "showcase/home.html", {"cards": cards})


def showcase_service(request, code):
    if code not in _visible_codes():
        raise Http404
    service = Service.objects.filter(code=code).first()
    if not service:
        raise Http404
    pack = ServicePack.objects.filter(service=service).order_by("-version").first()
    # Synthetic records only, even though the demo database should hold nothing else.
    client = (Client.objects.filter(is_synthetic=True, scopes__service=service).select_related("organisation")
              .order_by("created_at").first())
    ctx = {"service": service, "pack": pack, "client": client, "services": _services()}
    if client:
        ctx["gates"] = [(label, client.gate_reached(value)) for value, label in Client.Onboarding.choices]
        ctx["tasks"] = Task.objects.filter(project__client=client, is_synthetic=True).order_by("step_order")
        ctx["approvals"] = [{"action": a.action_type.replace("_", " "), "channel": a.channel, "status": a.get_status_display(),
                             "payload": _mask(a.payload)}
                            for a in ApprovalRequest.objects.filter(client=client, is_synthetic=True).order_by("created_at")]
        report = Report.objects.filter(client=client, is_synthetic=True).order_by("-created_at").first()
        ctx["report"] = _mask(report.body) if report else ""
        if code == "whatsapp-conversion":
            rows = []
            for period in ("baseline", "pilot"):
                qs = list(EnquirySample.objects.filter(client=client, period=period, is_synthetic=True))
                times = [e.first_response_minutes for e in qs if e.first_response_minutes is not None]
                rows.append({"period": period.title(), "n": len(qs), "median": round(median(times)) if times else None,
                             "unanswered": sum(1 for e in qs if e.first_response_minutes is None),
                             "followed": sum(1 for e in qs if e.followed_up)})
            ctx["enquiries"] = rows
        elif code == "b2b-leads":
            ctx["prospects"] = ProspectAccount.objects.filter(client=client, is_synthetic=True)
        elif code == "receivables-admin":
            items = ReceivableItem.objects.filter(client=client, is_synthetic=True).order_by("invoice_ref")
            ctx["receivables"] = [{"ref": i.invoice_ref, "amount": i.amount, "currency": i.currency, "due": i.due_date,
                                   "status": i.get_status_display(), "flags": ", ".join(i.flags or [])} for i in items]
        elif code == "maps-reviews":
            ctx["audit"] = ListingAudit.objects.filter(client=client, is_synthetic=True).first()
            ctx["reviews"] = ReviewItem.objects.filter(client=client, is_synthetic=True)
            ctx["themes"] = Counter(r.get_theme_display() for r in ctx["reviews"]).most_common()
    return render(request, "showcase/service.html", ctx)


TOUR = ["Intake and discovery", "Scope and pilot brief", "Onboarding gates", "Baseline", "Work queue", "Human approvals",
        "Weekly check-ins", "Weekly report", "Exit and decision"]


def showcase_tour(request, step=1):
    """LEGACY guided tour (previous human-sent offer) using the fictional WhatsApp demo client."""
    if not _legacy_public() or not 1 <= step <= len(TOUR):
        raise Http404
    from .models import PilotBrief
    service = Service.objects.filter(code="whatsapp-conversion").first()
    pack = ServicePack.objects.filter(service=service).order_by("-version").first() if service else None
    client = (Client.objects.filter(is_synthetic=True, scopes__service=service).select_related("organisation").order_by("created_at").first()
              if service else None)
    brief = PilotBrief.objects.filter(client=client, is_synthetic=True).first() if client else None
    ctx = {"step": step, "title": TOUR[step - 1], "steps": list(enumerate(TOUR, 1)), "client": client, "pack": pack, "brief": brief,
           "prev": step - 1 if step > 1 else None, "next": step + 1 if step < len(TOUR) else None, "services": _services()}
    if client:
        if step == 3:
            ctx["gates"] = [(label, client.gate_reached(value)) for value, label in Client.Onboarding.choices]
        elif step == 4:
            qs = list(EnquirySample.objects.filter(client=client, period="baseline", is_synthetic=True))
            times = [e.first_response_minutes for e in qs if e.first_response_minutes is not None]
            ctx["baseline"] = {"n": len(qs), "median": round(median(times)) if times else None,
                               "unanswered": sum(1 for e in qs if e.first_response_minutes is None),
                               "followed": sum(1 for e in qs if e.followed_up)}
        elif step == 5:
            ctx["tasks"] = Task.objects.filter(project__client=client, is_synthetic=True).order_by("step_order")
        elif step == 6:
            ctx["approvals"] = [{"action": a.action_type.replace("_", " "), "channel": a.channel, "status": a.get_status_display(),
                                 "payload": _mask(a.payload)} for a in ApprovalRequest.objects.filter(client=client, is_synthetic=True)]
        elif step == 7 and brief:
            ctx["checkins"] = brief.checkins.all()
        elif step == 8:
            r = Report.objects.filter(client=client, is_synthetic=True).order_by("-created_at").first()
            ctx["report"] = _mask(r.body) if r else ""
        elif step == 9 and brief:
            ctx["exit"] = brief.exit_checklist()
    return render(request, "showcase/tour.html", ctx)
