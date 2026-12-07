"""Public website: separate from the internal app, draft-labelled, no invented contacts, no third-party assets,
receivables hidden, contact form switched off."""
import re
from io import StringIO

from django.core.management import call_command
from django.test import override_settings

from website import content as C

from .base import FlowbizTestCase

PUBLIC = ["/", "/services/", "/services/whatsapp-conversion/", "/services/b2b-leads/", "/services/maps-reviews/",
          "/how-it-works/", "/about/", "/faq/", "/contact/", "/demo/", "/demo/tour/"]
BANNED = [r"guarantee[ds]? (?!that)", r"\bproven\b", r"risk-free", r"\bcompliant\b", r"\bcertified\b", r"\d+\s?%",
          r"KES\s?\d", r"testimonial", r"case study"]


class WebsiteTests(FlowbizTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        call_command("seed_service_packs", stdout=StringIO())
        call_command("seed_service_demos", username="founder_t", stdout=StringIO())

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_public_pages_render_accessible_and_self_contained(self):
        for path in PUBLIC:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            body = r.content.decode()
            self.assertIn('href="#main"', body, path)
            self.assertIn('id="main"', body, path)
            self.assertIn('lang="en"', body, path)
            self.assertIn("Local preview, not published", body, path)  # draft banner while content is unapproved
            # No third-party scripts, fonts, images, frames, analytics or form targets.
            self.assertNotRegex(body, r'<script', path)
            self.assertNotRegex(body, r'<iframe', path)
            self.assertNotRegex(body, r'(src|href|action)="(https?:)?//', path)
            # No admin links, emails, phone numbers or real records.
            self.assertNotIn("/admin", body, path)
            self.assertNotRegex(body, r"[\w.+-]+@[\w-]+\.[\w.]+", path)
            self.assertNotRegex(body, r"\+?254\s?\d|\b07\d{8}\b", path)
            self.assertIn("Content-Security-Policy", r.headers)
            self.assertEqual(r["X-Robots-Tag"], "noindex, nofollow")

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_no_banned_claims_in_public_copy(self):
        for path in PUBLIC[:9]:
            html = re.sub(r"(?s)<style.*?</style>", " ", self.client.get(path).content.decode())
            text = re.sub(r"<[^>]+>", " ", html)
            for pat in BANNED:
                self.assertNotRegex(text, re.compile(pat, re.I), f"{path}: {pat}")

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_receivables_hidden_until_gate_clears(self):
        self.assertEqual(self.client.get("/services/receivables-admin/").status_code, 404)
        for path in PUBLIC:
            self.assertNotIn("receivables-admin", self.client.get(path).content.decode(), path)
        svc = C.get_service("receivables-admin")
        self.assertFalse(svc["public"])
        self.assertEqual(svc["status"], C.PRO)

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_contact_form_switched_off_and_cannot_submit(self):
        self.assertFalse(C.form_enabled())
        r = self.client.get("/contact/")
        body = r.content.decode()
        self.assertIn("<fieldset disabled>", body)
        self.assertIn("switched off", body)
        self.assertNotIn('method="post"', body.lower())
        self.assertIn("Before launch", body)
        self.assertEqual(self.client.post("/contact/", {"name": "x"}).status_code, 405)
        for key in ("email", "phone", "whatsapp", "booking_link"):
            self.assertIsNone(C.CONTACT[key], key)  # never invented

    def test_form_needs_every_approval(self):
        self.assertFalse(C.contact_ready())
        saved = dict(C.CONTACT)
        try:
            C.CONTACT.update(form_enabled=True)
            self.assertFalse(C.form_enabled())  # switch alone is not enough
        finally:
            C.CONTACT.clear(); C.CONTACT.update(saved)

    def test_every_block_has_valid_status(self):
        for name, status, _ in C.all_blocks():
            self.assertIn(status, C.STATUSES, name)
        self.assertFalse(C.site_fully_approved())

    def test_public_pages_do_not_exist_in_normal_mode_and_dashboard_needs_login(self):
        for path in PUBLIC[1:]:
            self.assertEqual(self.client.get(path).status_code, 404, path)
        r = self.client.get("/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/admin/login/", r["Location"])
        r = self.client.get("/site-content/")
        self.assertEqual(r.status_code, 302)
        self.client.force_login(self.founder)
        r = self.client.get("/site-content/")
        self.assertContains(r, "Website content review")
        self.assertContains(r, "NEEDS PROFESSIONAL REVIEW")
        self.assertContains(r, "Not set")

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_internal_pages_unreachable_in_public_mode_even_logged_in(self):
        self.client.force_login(self.founder)
        for path in ("/admin/", "/site-content/", "/library/", "/readiness/", "/review/", "/billing/"):
            self.assertEqual(self.client.get(path).status_code, 404, path)
