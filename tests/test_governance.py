from io import StringIO

from django.core.exceptions import ValidationError
from django.core.management import call_command

from clients.models import BillingItem, DataAsset
from core.models import ApprovalRequest
from delivery.models import Project, Service, WorkflowTemplate
from governance.models import DataRequest, Incident, Risk
from knowledge.models import Decision, KnowledgeItem
from knowledge.services import approve_knowledge, mark_reviewed

from .base import FlowbizTestCase


class IncidentTests(FlowbizTestCase):
    def test_pause_categories_pause_client_and_block_work(self):
        client = self.make_client()
        svc = Service.objects.get(code="whatsapp-conversion")
        p = Project.objects.create(client=client, service=svc, template=WorkflowTemplate.objects.get(service=svc), name="t", is_synthetic=True)
        task = p.create_tasks_from_template(self.founder)[0]
        task.move_to("ready", self.founder, "x")
        ap = ApprovalRequest.objects.create(action_type="x", client=client, recipient="r", channel="email", payload="p", is_synthetic=True)
        ap.approve(self.founder)
        inc = Incident.objects.create(category="wrong_recipient", client=client, summary="fictional", created_by=self.founder, is_synthetic=True)
        client.refresh_from_db()
        self.assertTrue(client.is_paused and inc.paused_client)
        with self.assertRaises(ValidationError):
            task.move_to("in_progress", self.founder, "x")
        with self.assertRaises(ValidationError):
            ApprovalRequest.objects.get(pk=ap.pk).record_human_execution(self.founder)

    def test_complaint_does_not_auto_pause(self):
        client = self.make_client(name="[SYNTHETIC] C2")
        Incident.objects.create(category="complaint", client=client, summary="fictional", is_synthetic=True)
        client.refresh_from_db()
        self.assertFalse(client.is_paused)

    def test_states_need_text_and_approver(self):
        inc = Incident.objects.create(category="other", summary="fictional", is_synthetic=True)
        with self.assertRaises(ValidationError):
            inc.move_to("assessed", self.founder, "x")
        inc.assessment = "no personal data involved (fictional)"
        inc.move_to("assessed", self.founder, "x")
        inc.decision = "no notification needed"
        with self.assertRaises(ValidationError):
            inc.move_to("decision_recorded", self.fresh(self.operator), "x")
        inc.move_to("decision_recorded", self.founder, "x")
        with self.assertRaises(ValidationError):
            inc.move_to("action_recorded", self.founder, "x")


class DataRequestTests(FlowbizTestCase):
    def test_deletion_flow_is_human_and_records_only(self):
        client = self.make_client()
        asset = DataAsset.objects.get(client=client)
        dr = DataRequest.objects.create(kind="deletion", client=client, requester="client owner (fictional)", is_synthetic=True)
        with self.assertRaises(ValidationError):
            dr.move_to("authority_checked", self.founder, "x")  # no note
        dr.authority_note = "confirmed by named approver (fictional)"
        with self.assertRaises(ValidationError):
            dr.move_to("authority_checked", self.fresh(self.operator), "x")
        dr.move_to("authority_checked", self.founder, "x")
        with self.assertRaises(ValidationError):
            dr.move_to("scoped", self.founder, "x")
        dr.scoped_assets.add(asset)
        dr.move_to("scoped", self.founder, "x")
        with self.assertRaises(ValidationError):
            dr.move_to("action_recorded", self.founder, "skip approval")
        dr.move_to("approved", self.founder, "x")
        self.assertTrue(DataAsset.objects.filter(pk=asset.pk).exists())
        dr.action_note = "Deleted export file from laptop and client folder (fictional)"
        dr.move_to("action_recorded", self.founder, "x")
        asset.refresh_from_db()
        self.assertEqual(asset.deletion_status, "done")  # recorded, row kept for audit


class BillingAndKnowledgeTests(FlowbizTestCase):
    def test_verified_payment_needs_verifier_and_source(self):
        client = self.make_client()
        b = BillingItem(client=client, description="pilot (fictional)", amount=1000, status="verified_paid", is_synthetic=True)
        with self.assertRaises(ValidationError):
            b.full_clean()
        b.verified_by, b.payment_status_source = self.founder, "bank statement seen by Derrick (fictional)"
        b.full_clean()

    def test_reviewed_is_not_approved(self):
        k = KnowledgeItem.objects.get(key="sop-human-send")
        mark_reviewed(k, self.operator)
        self.assertEqual(k.status, "reviewed")
        approve_knowledge(k, self.founder)
        self.assertEqual(k.status, "approved")

    def test_seed_registers_idempotent(self):
        call_command("seed_registers", stdout=StringIO())
        n = (Decision.objects.count(), Risk.objects.count())
        self.assertGreaterEqual(n[0], 5)
        self.assertGreaterEqual(n[1], 10)
        call_command("seed_registers", stdout=StringIO())
        self.assertEqual(n, (Decision.objects.count(), Risk.objects.count()))


class WorkspaceViewTests(FlowbizTestCase):
    def test_pages(self):
        client = self.make_client()
        from crm.models import Lead
        lead = Lead.objects.create(organisation=client.organisation, is_synthetic=True)
        self.client.force_login(self.founder)
        for url in [f"/clients/{client.pk}/", f"/leads/{lead.pk}/summary/", "/knowledge/sop-human-send/", "/retention/", "/billing/", "/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        r = self.client.get(f"/leads/{lead.pk}/summary/")
        self.assertNotContains(r, "owner@example.com")

    def test_viewer_without_perm_blocked_and_anon_redirected(self):
        client = self.make_client()
        self.assertEqual(self.client.get(f"/clients/{client.pk}/").status_code, 302)
        from django.contrib.auth.models import User
        nobody = User.objects.create_user("nobody_t", password="x-test-only-pw-123")
        self.client.force_login(nobody)
        self.assertEqual(self.client.get(f"/clients/{client.pk}/").status_code, 403)
