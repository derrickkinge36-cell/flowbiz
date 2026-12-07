"""Demo-mode guard. In demo mode only the read-only showcase is reachable; outside demo mode the showcase does not exist."""
from django.conf import settings
from django.http import HttpResponseNotAllowed, HttpResponseNotFound, HttpResponseRedirect

SHOWCASE_PREFIX = "/demo/"


class DemoModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        demo = getattr(settings, "FLOWBIZ_DEMO_MODE", False)
        path = request.path
        if demo:
            if path == "/":
                return HttpResponseRedirect(SHOWCASE_PREFIX)
            if not path.startswith(SHOWCASE_PREFIX):
                return HttpResponseNotFound("Not available in the demo.")  # no admin, no operational pages
            if request.method not in ("GET", "HEAD"):
                return HttpResponseNotAllowed(["GET", "HEAD"])  # read-only
        elif path.startswith(SHOWCASE_PREFIX):
            return HttpResponseNotFound("The showcase only runs in demo mode.")
        response = self.get_response(request)
        if demo:
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "no-store"
        return response
