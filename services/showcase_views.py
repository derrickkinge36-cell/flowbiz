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


def _services():
    svcs = {s.code: s for s in Service.objects.filter(code__in=ORDER)}
    return [svcs[c] for c in ORDER if c in svcs]


def showcase_home(request):
    cards = []
    for s in _services():
        pack = ServicePack.objects.filter(service=s).order_by("-version").first()
        cards.append({"service": s, "pack": pack})
    return render(request, "showcase/home.html", {"cards": cards})


def showcase_service(request, code):
    if code not in ORDER:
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
