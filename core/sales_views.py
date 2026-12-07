"""Acquisition helpers: meeting prep brief and proposal draft for a lead. Read-only pages; nothing is sent."""
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from crm.models import Lead

GENERAL_QUESTIONS = [
    "Walk me through the last time this happened. What happened next?",
    "How often does it happen?",
    "What does it cost you when it goes wrong? Any example?",
    "What do you do about it today? What have you tried before?",
    "Who would decide on bringing in help? Who would do the work day to day?",
    "If this worked, how would you know? What would you measure?",
    "What would worry you about someone helping with this?",
]
COMMON_OBJECTIONS = [
    ("We can do this ourselves.", "Agree it is possible. Ask what has stopped it so far. Offer the playbook view, not pressure."),
    ("Is our customer data safe?", "Explain: client keeps its accounts, minimum data, written authority, human approval, nothing sent by FLOWBIZ systems. Do not claim legal compliance."),
    ("What results will we get?", "No promises. Explain the baseline and how the pilot measures change on the client's own records."),
    ("How much does it cost?", "Price is not set yet. Say Derrick will confirm after scoping (D-007)."),
]


def _pack(lead):
    from services.models import ServicePack
    if not lead.service_id:
        return None
    return ServicePack.objects.filter(service=lead.service).exclude(status="retired").order_by("-version").first()


@login_required
@permission_required("crm.view_lead", raise_exception=True)
def meeting_prep(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("organisation", "service", "source"), pk=pk)
    ev = list(lead.evidence.select_related("source"))
    pack = _pack(lead)
    return render(request, "workspace/meeting_prep.html", {
        "lead": lead, "facts": [e for e in ev if e.kind == "fact"], "inferences": [e for e in ev if e.kind != "fact"],
        "unsourced_facts": [e for e in ev if e.kind == "fact" and not e.source_id],
        "interviews": lead.organisation.interviews.all(), "pack": pack, "questions": GENERAL_QUESTIONS,
        "objections": COMMON_OBJECTIONS, "now": timezone.localtime()})


@login_required
@permission_required("crm.view_lead", raise_exception=True)
def proposal_draft(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("organisation", "service"), pk=pk)
    pack = _pack(lead)
    return render(request, "workspace/proposal_draft.html", {"lead": lead, "pack": pack, "now": timezone.localtime(),
                                                              "tbd": "TBD - Derrick to decide"})
