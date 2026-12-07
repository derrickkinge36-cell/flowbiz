"""Phase 4: prospect showcase is read-only, synthetic-only, demo-mode-only, and never uses the operational DB."""
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from unittest import mock

from django.test import override_settings

from .base import FlowbizTestCase

SERVICES = ["whatsapp-conversion", "b2b-leads", "maps-reviews"]  # LEGACY walkthroughs; receivables always hidden (C-008)
LEGACY_ON = mock.patch("website.content.LEGACY_SHOWCASE_PUBLIC", True)


class ShowcaseTests(FlowbizTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        call_command("seed_service_packs", stdout=StringIO())
        call_command("seed_service_demos", username="founder_t", stdout=StringIO())

    def test_showcase_hidden_outside_demo_mode(self):
        self.client.force_login(self.founder)
        self.assertEqual(self.client.get("/demo/").status_code, 404)

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_legacy_walkthroughs_hidden_by_default(self):
        for path in ["/demo/tour/", "/demo/tour/1/"] + [f"/demo/{c}/" for c in SERVICES + ["receivables-admin"]]:
            self.assertEqual(self.client.get(path).status_code, 404, path)

    @LEGACY_ON
    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_pages_render_with_banner_and_no_contacts(self):
        r = self.client.get("/demo/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Synthetic example, not a client result")
        self.assertContains(r, "Nothing is sent from this demo")
        self.assertContains(r, 'href="#main"')
        for code in SERVICES:
            r = self.client.get(f"/demo/{code}/")
            self.assertEqual(r.status_code, 200, code)
            body = r.content.decode()
            self.assertIn("SYNTHETIC EXAMPLE - NOT A CLIENT RESULT", body)
            self.assertIn("DRAFT", body)
            self.assertNotIn("@example.com", body)
            self.assertNotIn("KES 0", body)
        self.assertEqual(self.client.get("/demo/unknown/").status_code, 404)
        self.assertEqual(self.client.get("/demo/receivables-admin/").status_code, 404)
        self.assertNotIn("receivables-admin", self.client.get("/demo/").content.decode())

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_demo_mode_blocks_admin_operational_pages_and_writes(self):
        self.assertEqual(self.client.get("/").status_code, 200)  # the public home page, not the dashboard
        for path in ("/admin/", "/admin/login/", "/review/", "/billing/", "/retention/"):
            self.assertEqual(self.client.get(path).status_code, 404, path)
        self.assertEqual(self.client.post("/demo/", {}).status_code, 405)
        self.client.force_login(self.founder)
        self.assertEqual(self.client.get("/admin/").status_code, 404)  # even a logged-in user
        r = self.client.get("/demo/")
        self.assertEqual(r["X-Robots-Tag"], "noindex, nofollow")

    def test_demo_reset_refuses_outside_demo_mode(self):
        with self.assertRaises(CommandError):
            call_command("demo_reset", stdout=StringIO())

    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_demo_reset_refuses_non_demo_database(self):
        # The test database is not a *-demo.sqlite3 file, so even in demo mode it is refused.
        with self.assertRaises(CommandError):
            call_command("demo_reset", stdout=StringIO())


    @LEGACY_ON
    @override_settings(FLOWBIZ_DEMO_MODE=True)
    def test_guided_tour_all_steps(self):
        for n in range(1, 10):
            r = self.client.get(f"/demo/tour/{n}/")
            self.assertEqual(r.status_code, 200, n)
            self.assertContains(r, "Nothing is sent from this demo")
            self.assertNotContains(r, "@example.com")
        self.assertContains(self.client.get("/demo/tour/8/"), "SYNTHETIC EXAMPLE - NOT A CLIENT RESULT")
        self.assertContains(self.client.get("/demo/tour/2/"), "TBD - Derrick to decide")
        self.assertEqual(self.client.get("/demo/tour/10/").status_code, 404)
        self.assertEqual(self.client.get("/demo/tour/").status_code, 200)
