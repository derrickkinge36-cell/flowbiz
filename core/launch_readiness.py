"""Launch readiness: one status per area, computed from records. Never READY for anything unapproved or unverified."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

READY, DRAFT, NEEDS_DERRICK, NEEDS_PRO, BLOCKED = "READY", "DRAFT", "NEEDS DERRICK", "NEEDS PROFESSIONAL REVIEW", "BLOCKED"
PACK_MAP = {"approved": READY, "ready_for_derrick": NEEDS_DERRICK, "needs_professional_review": NEEDS_PRO, "draft": DRAFT, "retired": DRAFT}


def _docs_status(section):
    from core.library import list_docs
    docs = next((s["docs"] for s in list_docs() if s["key"] == section), [])
    if not docs:
        return DRAFT, "no documents"
    if all(d["status"] == "APPROVED" for d in docs):
        return READY, f"{len(docs)} document(s) approved"
    if any("PROFESSIONAL" in d["status"] for d in docs):
        return NEEDS_PRO, f"{sum('PROFESSIONAL' in d['status'] for d in docs)} of {len(docs)} need professional review"
    return DRAFT, f"{sum(d['status'] != 'APPROVED' for d in docs)} of {len(docs)} not approved"


def _gate(blocked, key, hard=True):
    items = blocked.get(key, [])
    if not items:
        return READY, "no open blocking items"
    refs = ", ".join(sorted(i.ref for i in items))
    return (BLOCKED if hard else NEEDS_PRO), f"open: {refs}"


def launch_areas():
    from core.workspace_views import backup_age_days
    from governance.models import ComplianceItem, blocked_workflows
    from knowledge.models import Decision, KnowledgeItem
    from services.models import PilotBrief, ServicePack
    blocked = blocked_workflows()
    registers_loaded = ComplianceItem.objects.exists()
    areas = []

    def add(group, name, status, detail, link=""):
        areas.append({"group": group, "name": name, "status": status, "detail": detail, "link": link})

    add("Business", "Strategy and playbook", *_docs_status("playbook"), link="/library/")
    for p in ServicePack.objects.select_related("service").exclude(status="retired").order_by("service__name"):
        add("Offers", p.service.name, PACK_MAP.get(p.status, DRAFT), p.get_status_display(), "/admin/services/servicepack/")
    if not ServicePack.objects.exists():
        add("Offers", "Service packs", DRAFT, "run seed_service_packs")
    sales = KnowledgeItem.objects.filter(key__startswith="sales-")
    add("Acquisition", "Outreach templates", READY if sales.exists() and not sales.exclude(status="approved").exists() else DRAFT,
        f"{sales.filter(status='approved').count()} of {sales.count()} approved", "/admin/knowledge/knowledgeitem/?key__startswith=sales-")
    add("Acquisition", "Sales documents", *_docs_status("sales"), link="/library/")
    add("Acquisition", "Demo showcase", NEEDS_DERRICK, "Fictional scenes for the four products (public preview /demo/). Walk through them; legacy walkthroughs hidden.",
        "/library/guide/FOUNDER_OPERATING_GUIDE.md")
    from website import content as site
    unapproved = [n for n, st, _ in site.all_blocks() if st not in (site.APPROVED, site.RETIRED)]
    add("Acquisition", "Public website (local preview)", READY if not unapproved and site.contact_ready() else NEEDS_DERRICK,
        f"{len(unapproved)} content block(s) not approved; contact details and form {'ready' if site.contact_ready() else 'not set'}; "
        "not published", "/site-content/")
    add("Acquisition", "Founder operating guide", *_docs_status("guide"), link="/library/guide/FOUNDER_OPERATING_GUIDE.md")
    d7 = Decision.objects.filter(ref="D-007").first()
    add("Commercial", "Pricing", READY if d7 and d7.status == "decided" else NEEDS_DERRICK,
        f"D-007: {d7.get_status_display() if d7 else 'not loaded'}", "/library/admin/01_PRICING_WORKSHEET.md")
    approved_briefs = PilotBrief.objects.filter(mode="real_client", status__in=["approved_by_derrick", "client_agreed", "running"]).count()
    add("Commercial", "Pilot terms", READY if approved_briefs else NEEDS_DERRICK,
        f"{approved_briefs} real-client brief(s) approved" if approved_briefs else "no pilot terms approved yet", "/admin/services/pilotbrief/")
    add("Commercial", "Admin checklists", *_docs_status("admin"), link="/library/")
    if not registers_loaded:
        for name in ("Real client data processing", "Receivables launch", "External marketing", "Live AI provider", "Billing and tax", "Business setup"):
            add("Kenya readiness", name, BLOCKED, "readiness register not loaded: run seed_registers")
    else:
        add("Kenya readiness", "Real client data processing", *_gate(blocked, "real_client_data"), link="/readiness/#gates")
        add("Kenya readiness", "Receivables launch", *_gate(blocked, "receivables_launch"), link="/readiness/#gates")
        add("Kenya readiness", "External marketing", *_gate(blocked, "external_marketing"), link="/readiness/#gates")
        add("Kenya readiness", "Billing and tax", *_gate(blocked, "billing", hard=False), link="/readiness/#gates")
        add("Kenya readiness", "Business setup", *_gate(blocked, "business_setup", hard=False), link="/readiness/#gates")
        add("Kenya readiness", "Client platform work (WhatsApp/Google)", *_gate(blocked, "platform_use", hard=False), link="/readiness/#gates")
    d5 = Decision.objects.filter(ref="D-005").first()
    add("Systems", "Live AI provider", BLOCKED, "Disabled in code (manual/mock only). Needs D-005"
        f" ({d5.get_status_display() if d5 else 'not loaded'}) and C-004 resolved, then an approved code change.")
    age = backup_age_days()
    add("Systems", "Backup and restore", READY if age is not None and age <= 7 else NEEDS_DERRICK,
        "no backup found" if age is None else f"latest backup {age} day(s) old. Test a restore on a copy each quarter.", "/library/LAUNCH_BOOK.md")
    add("Systems", "Public deployment", BLOCKED, "Off by design (D-008). Needs a written cost/security/data plan approved by Derrick.",
        "/library/INTEGRATIONS_AND_DEPLOYMENT.md")
    add("Systems", "Delivery playbooks", *_docs_status("delivery"), link="/library/")
    return areas


@login_required
def readiness_view(request):
    from governance.models import WORKFLOWS, ComplianceItem, blocked_workflows
    areas = launch_areas()
    counts = {}
    for a in areas:
        counts[a["status"]] = counts.get(a["status"], 0) + 1
    blocked = blocked_workflows()
    return render(request, "workspace/readiness.html", {
        "areas": areas, "counts": sorted(counts.items()),
        "gates": [(label, [i.ref for i in blocked.get(key, [])]) for key, label in WORKFLOWS],
        "items": ComplianceItem.objects.all()})
