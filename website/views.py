"""Public website. Served only in public preview mode (FLOWBIZ_DEMO_MODE=true) on the isolated demo database.

These views read only website/content.py. They never query client, lead or operational records.
The internal review page (site_content_review) is the only view here that works in normal mode, and it needs a login.
"""
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from . import content as C


def _ctx(page, **extra):
    # brand, contact, footer, nav and the draft banner come from website.context.site
    return {"page": page, **extra}


def home(request):
    return render(request, "website/home.html", _ctx("home", home=C.HOME, services=C.public_services(),
                                                    steps=C.HOW_IT_WORKS["steps"]))


def services(request):
    return render(request, "website/services.html", _ctx("services", services=C.public_services()))


def service_detail(request, slug):
    if not C.service_is_public(slug):
        raise Http404  # includes receivables until its professional-review gate is cleared
    svc = C.get_service(slug)
    return render(request, "website/service.html", _ctx("services", svc=svc))


def how_it_works(request):
    return render(request, "website/how.html", _ctx("how", how=C.HOW_IT_WORKS))


def about(request):
    return render(request, "website/about.html", _ctx("about", about=C.ABOUT))


def faq(request):
    return render(request, "website/faq.html", _ctx("faq", faq=C.FAQ))


def demo_home(request):
    return render(request, "website/demo.html", _ctx("demo", services=C.public_services()))


def demo_scene(request, code):
    """New product scenes (static fictional data). Legacy service walkthroughs only if explicitly re-enabled."""
    from .demo_scenes import FICTION, SCENES
    if C.service_is_public(code) and code in SCENES:
        return render(request, "website/demo_scene.html", _ctx("demo", svc=C.get_service(code), scene=SCENES[code], fiction=FICTION))
    from services.showcase_views import showcase_service
    return showcase_service(request, code)


def contact(request):
    # GET only (the public-mode middleware refuses POST). There is deliberately no submit handler.
    return render(request, "website/contact.html", _ctx("contact", page_copy=C.CONTACT_PAGE, form_enabled=C.form_enabled(),
                                                       blockers=C.LAUNCH_BLOCKERS))


@login_required
def site_content_review(request):
    """Internal: every content block and its status, the hidden receivables draft, and the launch blockers."""
    contact_rows = [(k.replace("_", " ").capitalize(), v) for k, v in C.CONTACT.items() if k != "status"]
    return render(request, "workspace/site_content.html", {
        "blocks": C.all_blocks(), "approved": C.site_fully_approved(), "contact_rows": contact_rows,
        "hidden": [s for s in C.SERVICES if not s["public"]], "legacy": C.LEGACY, "blockers": C.LAUNCH_BLOCKERS,
        "legacy_showcase": C.LEGACY_SHOWCASE_PUBLIC,
        "form_enabled": C.form_enabled(),
    })
