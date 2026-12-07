"""Full Business Readiness brief: registers, readiness gates, library, discovery fields."""
from io import StringIO

from django.core.exceptions import ValidationError
from django.core.management import call_command

from core.library import render_markdown
from core.workflow import TransitionError
from crm.models import Lead, Organisation
from governance.models import ComplianceItem, Experiment, blocked_workflows

from .base import FlowbizTestCase


class RegisterTests(FlowbizTestCase):
    def test_seed_registers_loads_all_and_is_idempotent(self):
        call_command("seed_registers", stdout=StringIO())
        n = ComplianceItem.objects.count()
        self.assertGreaterEqual(n, 13)
        self.assertTrue(Experiment.objects.filter(ref="H-001").exists())
        self.assertFalse(ComplianceItem.objects.filter(status__in=["cleared", "not_applicable"]).exists())
        c1 = ComplianceItem.objects.get(ref="C-001")
        self.assertIn("odpc.go.ke", c1.sources)
        self.assertIsNotNone(c1.checked_on)
        call_command("seed_registers", stdout=StringIO())
        self.assertEqual(ComplianceItem.objects.count(), n)
        blocked = blocked_workflows()
        self.assertTrue(blocked["real_client_data"])
        self.assertTrue(blocked["receivables_launch"])

    def test_clearing_needs_named_professional_and_evidence(self):
        item = ComplianceItem(ref="C-900", question="q", area="a", status="cleared", affected_workflows=["billing"])
        with self.assertRaises(ValidationError):
            item.full_clean()
        item.professional, item.evidence = "A. Advocate, Firm (test)", "Letter ref 1 (test)"
        item.full_clean()
        with self.assertRaises(ValidationError):
            ComplianceItem(ref="C-901", question="q", area="a", affected_workflows=["nope"]).full_clean()

    def test_hypothesis_supported_needs_evidence(self):
        with self.assertRaises(ValidationError):
            Experiment(ref="H-900", hypothesis="h", status="supported").full_clean()


class LeadTests(FlowbizTestCase):
    def test_loss_reason_required_and_qualification_score(self):
        org = Organisation.objects.create(name="[SYNTHETIC] L Co", is_synthetic=True)
        lead = Lead.objects.create(organisation=org, pain="slow replies", buyer="owner", is_synthetic=True)
        self.assertEqual(lead.qualification_score, 2)
        lead.move_to("on_hold", self.founder, "parked")
        with self.assertRaises(TransitionError):
            lead.move_to("lost", self.founder, "gone")
        lead.loss_reason = "timing"
        lead.save()
        lead.move_to("lost", self.founder, "gone")
        self.assertEqual(lead.stage, "lost")


class LibraryTests(FlowbizTestCase):
    def test_library_lists_and_renders_docs_safely(self):
        self.assertEqual(self.client.get("/library/").status_code, 302)  # login required
        self.client.force_login(self.founder)
        r = self.client.get("/library/")
        self.assertContains(r, "FLOWBIZ strategy brief")
        self.assertContains(r, "DRAFT")
        r = self.client.get("/library/playbook/01_STRATEGY.md")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "<h3>Mission</h3>", html=False)
        for bad in ("/library/../manage.py", "/library/..%2F.env", "/library/playbook/missing.md", "/library/../README.md"):
            self.assertEqual(self.client.get(bad).status_code, 404, bad)

    def test_links_resolve_inside_library_only(self):
        out = render_markdown("[a](../playbook/01_STRATEGY.md) [b](https://example.com/x) [c](javascript:alert(1)) [d](../../etc/passwd.md)", base="sales")
        self.assertIn('href="/library/playbook/01_STRATEGY.md"', out)
        self.assertIn('href="https://example.com/x"', out)
        self.assertNotIn('href="javascript', out)
        self.assertNotIn("passwd", out)
        self.client.force_login(self.founder)
        self.assertContains(self.client.get("/library/LAUNCH_BOOK.md"), 'href="/library/playbook/01_STRATEGY.md"')

    def test_renderer_escapes_html(self):
        out = render_markdown("# T\n<script>alert(1)</script>\n| a | b |\n|---|---|\n| <b>x</b> | y |\n- [ ] task")
        self.assertNotIn("<script>", out)
        self.assertNotIn("<b>x</b>", out)
        self.assertIn("&#9744;", out)


class ReadinessGateTests(FlowbizTestCase):
    def test_real_pilot_cannot_start_while_readiness_items_open(self):
        from datetime import date
        from clients.models import Client, DataAsset, ScopeVersion
        from delivery.models import Service
        from services.models import PilotBrief
        call_command("seed_registers", stdout=StringIO())
        me = self.founder
        c = Client.objects.create(organisation=Organisation.objects.create(name="Gate Co (test)"), human_owner=me, agreement_reference="r",
                                  approved_channels="email", named_approvers="o", baseline="not measured: test")
        ScopeVersion.objects.create(client=c, service=Service.objects.get(code="whatsapp-conversion"), summary="s", status="approved", approved_by=me)
        DataAsset.objects.create(client=c, name="e", purpose="p", authority_status="confirmed", retain_until=date(2027, 1, 1))
        for g in ["authorised", "scope_confirmed", "data_access_approved", "baseline_agreed"]:
            c.move_onboarding(g, me, "t")
        b = PilotBrief.objects.create(client=c, service=Service.objects.get(code="whatsapp-conversion"), mode="real_client",
                                      problem="p", scope_summary="s", included_work="i", excluded_work="e", data_handling="d",
                                      channels="c", approvers="a", human_contacts="h", counsel_review="done",
                                      duration="4 weeks", eligibility="x", workload_cap="x", success_measures="x",
                                      response_expectations="x", exit_and_retention="x", price_status="free_approved")
        b.move_to("approved_by_derrick", self.fresh(me), "ok")
        b.client_agreement_ref = "signed"
        b.save()
        b.move_to("client_agreed", self.fresh(me), "ok")
        with self.assertRaises(TransitionError) as e:
            b.move_to("running", self.fresh(me), "go")
        self.assertIn("C-001", str(e.exception))


class LaunchReadinessTests(FlowbizTestCase):
    def test_nothing_ready_that_is_unapproved_and_gates_block(self):
        from core.launch_readiness import launch_areas
        call_command("seed_registers", stdout=StringIO())
        call_command("seed_service_packs", stdout=StringIO())
        areas = {a["name"]: a for a in launch_areas()}
        for name in ("Real client data processing", "Receivables launch", "External marketing", "Live AI provider", "Public deployment"):
            self.assertEqual(areas[name]["status"], "BLOCKED", name)
        self.assertEqual(areas["Pricing"]["status"], "NEEDS DERRICK")
        self.assertEqual(areas["Pilot terms"]["status"], "NEEDS DERRICK")
        self.assertEqual(areas["Outreach templates"]["status"], "DRAFT")
        rec = [a for a in launch_areas() if a["group"] == "Offers" and "Receivables" in a["name"]][0]
        self.assertEqual(rec["status"], "NEEDS PROFESSIONAL REVIEW")
        self.assertFalse([a for a in launch_areas() if a["group"] == "Offers" and a["status"] == "READY"])

    def test_registers_missing_means_blocked(self):
        from core.launch_readiness import launch_areas
        areas = {a["name"]: a for a in launch_areas()}
        self.assertEqual(areas["Real client data processing"]["status"], "BLOCKED")

    def test_readiness_page(self):
        call_command("seed_registers", stdout=StringIO())
        self.assertEqual(self.client.get("/readiness/").status_code, 302)
        self.client.force_login(self.viewer)
        r = self.client.get("/readiness/")
        self.assertContains(r, "Kenya readiness gates")
        self.assertContains(r, "C-001")
        self.assertContains(r, "https://www.kra.go.ke/services/service/16")


class ComplianceAdminTests(FlowbizTestCase):
    def test_operator_cannot_clear_readiness_item(self):
        item = ComplianceItem.objects.create(ref="C-950", question="q", area="a", affected_workflows=["billing"])
        url = f"/admin/governance/complianceitem/{item.pk}/change/"
        data = {"ref": "C-950", "question": "q", "area": "a", "owner": "Derrick", "status": "cleared", "professional": "X (test)",
                "evidence": "letter (test)", "affected_workflows": '["billing"]', "blocks": "on", "data_class": "internal"}
        self.client.force_login(self.operator)
        r = self.client.post(url, data)
        self.assertEqual(r.status_code, 403)
        item.refresh_from_db()
        self.assertEqual(item.status, "unreviewed")
