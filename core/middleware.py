"""Public preview guard.

In public preview mode (FLOWBIZ_DEMO_MODE=true, isolated demo database) only the public website and the
read-only synthetic showcase answer, and only to GET/HEAD. There is no admin, login or operational page.
Outside that mode the public pages and the showcase do not exist; "/" is the login-protected dashboard.
"""
from django.conf import settings
from django.http import HttpResponseNotAllowed, HttpResponseNotFound

SHOWCASE_PREFIX = "/demo/"
PUBLIC_PREFIXES = ("/services/", "/how-it-works/", "/about/", "/faq/", "/contact/", SHOWCASE_PREFIX)


def is_public_path(path):
    return path == "/" or path.startswith(PUBLIC_PREFIXES)


class DemoModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        demo = getattr(settings, "FLOWBIZ_DEMO_MODE", False)
        path = request.path
        if demo:
            if not is_public_path(path):
                return HttpResponseNotFound("Not available on the public preview.")  # no admin, no operational pages
            if request.method not in ("GET", "HEAD"):
                return HttpResponseNotAllowed(["GET", "HEAD"])  # read-only; the contact form cannot submit
        elif path != "/" and path.startswith(PUBLIC_PREFIXES):
            return HttpResponseNotFound("The public pages only run in public preview mode.")
        response = self.get_response(request)
        if demo:
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "no-store"
            response["Referrer-Policy"] = "no-referrer"
            # No third-party anything: scripts, fonts, images, frames and form posts are limited to this site.
            response["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                                   "script-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'")
        return response
