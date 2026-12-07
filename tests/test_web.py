from django.urls import reverse

from crm.models import Lead, Organisation
from reports.csv_safety import safe_cell

from .base import FlowbizTestCase


class WebTests(FlowbizTestCase):
    def test_login_required(self):
        for url in ["/", "/review/", "/admin/"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)

    def test_pages_load_for_founder(self):
        self.client.force_login(self.founder)
        for url in ["/", "/review/", "/admin/", "/admin/crm/lead/", "/admin/clients/client/", "/admin/delivery/task/",
                    "/admin/core/approvalrequest/", "/admin/core/auditevent/", "/admin/imports/importbatch/",
                    "/admin/imports/importbatch/upload/", "/admin/receivables/receivableitem/", "/admin/agents/agenttask/",
                    "/admin/knowledge/knowledgeitem/", "/admin/reports/report/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_illegal_move_via_admin_blocked(self):
        self.client.force_login(self.founder)
        lead = Lead.objects.create(organisation=Organisation.objects.create(name="[SYNTHETIC] W", is_synthetic=True), is_synthetic=True)
        r = self.client.post("/admin/crm/lead/", {"action": "change_state", "_selected_action": [str(lead.pk)], "apply": "1",
                                                  "to_state": "won", "reason": "t"}, follow=True)
        self.assertContains(r, "Not allowed")

    def test_operator_cannot_touch_audit(self):
        self.client.force_login(self.operator)
        self.assertEqual(self.client.get("/admin/core/auditevent/add/").status_code, 403)

    def test_csv_formula_safety(self):
        self.assertEqual(safe_cell("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(safe_cell("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(safe_cell("-12.5"), "-12.5")
