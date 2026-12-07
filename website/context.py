"""Template context for public pages (website and showcase). Reads only website/content.py."""
from . import content as C


def site(request):
    path = getattr(request, "path", "")
    if not (path == "/" or path.startswith(("/services/", "/how-it-works/", "/about/", "/faq/", "/contact/", "/demo/"))):
        return {}
    return {
        "page": "demo" if path.startswith("/demo/") else "",
        "brand": C.BRAND,
        "contact": C.CONTACT,
        "footer": C.FOOTER,
        "pages": C.PAGES,
        "nav_services": C.public_services(),
        "show_draft_banner": not C.site_fully_approved(),
    }
