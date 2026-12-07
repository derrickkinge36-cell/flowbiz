"""Phase 3: service packs stay DRAFT, demos are synthetic end to end, human gates hold."""
from io import StringIO

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command

from core.models import ApprovalRequest
from core.workflow import TransitionError
from delivery.models import WorkflowTemplate
from knowledge.models import KnowledgeItem
from reports.models import Report
from services.models import ListingAudit, ProspectAccount, ReviewItem, ServicePack

from .base import FlowbizTestCase


class ServicePackTests(FlowbizTestCase):
    def setUp(self):
        call_command("seed_service_packs", stdout=StringIO())

    def test_four_drafts_idempotent_none_approved(self):
        call_command("seed_service_packs", stdout=StringIO())
        self.assertEqual(ServicePack.objects.count(), 4)
        self.assertFalse(ServicePack.objects.filter(status="approved").exists())
        self.assertEqual(ServicePack.objects.get(service__code="receivables-admin").status, "needs_professional_review")
        self.assertEqual(ServicePack.objects.exclude(service__code="receivables-admin").exclude(status="draft").count(), 0)
        for p in ServicePack.objects.all():
            self.assertIn("price", p.open_decisions.lower())
            self.assertTrue(p.not_promised.strip())
            self.assertTrue(p.metric_definitions)

    def test_needs_review_pack_cannot_be_approved_until_review_recorded(self):
        pack = ServicePack.objects.get(service__code="receivables-admin")
        with self.assertRaises(ValidationError):
            pack.approve(self.fresh(self.founder), "looks fine")
        with self.assertRaises(ValidationError):
            pack.set_review_status(self.founder, "ready_for_derrick", "ok now")
        with self.assertRaises(ValidationError):
            pack.set_review_status(self.founder, "approved", "Counsel review done")
        pack.set_review_status(self.founder, "ready_for_derrick", "Counsel review done by named advocate (test)")
        self.assertEqual(pack.status, "ready_for_derrick")

    def test_approve_needs_permission_and_note(self):
        pack = ServicePack.objects.get(service__code="whatsapp-conversion")
        with self.assertRaises(PermissionDenied):
            pack.approve(self.fresh(self.operator), "ready")
        with self.assertRaises(ValidationError):
            pack.approve(self.fresh(self.founder), "  ")
        pack.approve(self.fresh(self.founder), "Price and terms approved (test)")
        pack.refresh_from_db()
        self.assertEqual(pack.status, "approved")


class ServiceDemoTests(FlowbizTestCase):
    def setUp(self):
        call_command("seed_service_packs", stdout=StringIO())

    def test_demo_runs_end_to_end_synthetic_and_nothing_auto_approved(self):
        tpl_before = set(WorkflowTemplate.objects.filter(status="approved").values_list("pk", flat=True))
        ki_before = set(KnowledgeItem.objects.filter(status="approved").values_list("pk", flat=True))
        out = StringIO()
        call_command("seed_service_demos", username="founder_t", stdout=out)
        self.assertIn("Created 4", out.getvalue())
        reports = Report.objects.filter(client__isnull=False)
        self.assertEqual(reports.count(), 4)
        for r in reports:
            self.assertTrue(r.client.is_synthetic)
            self.assertIn("SYNTHETIC EXAMPLE - NOT A CLIENT RESULT", r.body)
        self.assertEqual(set(WorkflowTemplate.objects.filter(status="approved").values_list("pk", flat=True)), tpl_before)
        self.assertEqual(set(KnowledgeItem.objects.filter(status="approved").values_list("pk", flat=True)), ki_before)
        self.assertFalse(ServicePack.objects.filter(status="approved").exists())
        # Every approval created by the demo is synthetic; only the B2B "sent" ones were executed (fictional human send).
        self.assertFalse(ApprovalRequest.objects.filter(is_synthetic=False).exists())
        self.assertFalse(ApprovalRequest.objects.filter(status="executed_by_human").exclude(action_type="send_outreach").exists())
        for action in ("send_outreach", "send_receivable_reminder", "publish_review_reply", "approve_response_library_entry"):
            self.assertTrue(ApprovalRequest.objects.filter(action_type=action).exists(), action)
        self.assertEqual(ProspectAccount.objects.count(), 6)
        # Urgent review was not drafted.
        self.assertFalse(ReviewItem.objects.filter(urgent=True).exclude(status="new").exists())
        # Second run is a no-op.
        out = StringIO()
        call_command("seed_service_demos", username="founder_t", stdout=out)
        self.assertIn("already present", out.getvalue())


class GateTests(FlowbizTestCase):
    def test_prospect_gates(self):
        c = self.make_client(service_code="b2b-leads")
        a = ProspectAccount.objects.create(client=c, company_name="[SYNTHETIC] Acc", source="fictional dir",
                                           fit_evidence="fictional", is_synthetic=True)
        with self.assertRaises(TransitionError):
            a.move_to("approved_for_outreach", self.fresh(self.operator), "try")
        a.move_to("approved_for_outreach", self.fresh(self.founder), "fits ICP")
        a.move_to("drafted", self.fresh(self.founder), "draft")
        with self.assertRaises(TransitionError):
            a.move_to("sent_by_human", self.fresh(self.founder), "no approval")
        a.approval = ApprovalRequest.objects.create(action_type="send_outreach", client=c, recipient="Ops mgr", channel="email",
                                                    payload="hi", requested_by=self.founder, is_synthetic=True)
        a.save()
        with self.assertRaises(TransitionError):
            a.move_to("sent_by_human", self.fresh(self.founder), "approval not executed")
        a.approval.approve(self.fresh(self.founder), "ok")
        a.approval.record_human_execution(self.fresh(self.founder), "sent by hand")
        a.move_to("sent_by_human", self.fresh(self.founder), "sent")
        self.assertEqual(a.status, "sent_by_human")

    def test_prospect_needs_evidence(self):
        c = self.make_client(service_code="b2b-leads")
        a = ProspectAccount.objects.create(client=c, company_name="[SYNTHETIC] Thin", source="x", fit_evidence=" ", is_synthetic=True)
        with self.assertRaises(TransitionError):
            a.move_to("approved_for_outreach", self.fresh(self.founder), "no evidence")

    def test_listing_audit_requires_ownership(self):
        c = self.make_client(service_code="maps-reviews")
        with self.assertRaises(ValidationError):
            ListingAudit(client=c, ownership_confirmed=False).full_clean()

    def test_review_reply_gates(self):
        c = self.make_client(service_code="maps-reviews")
        urgent = ReviewItem.objects.create(client=c, received_on="2026-12-01", excerpt="threat (fictional)", urgent=True, is_synthetic=True)
        with self.assertRaises(TransitionError):
            urgent.draft_reply(self.founder, "Sorry to hear that.")
        r = ReviewItem.objects.create(client=c, received_on="2026-12-01", excerpt="slow (fictional)", is_synthetic=True)
        with self.assertRaises(ValidationError):
            r.draft_reply(self.founder, "Sorry! Get a free voucher if you update your review.")
        with self.assertRaises(ValidationError):
            r.draft_reply(self.founder, "Please change your review, we fixed it.")
        ap = r.draft_reply(self.founder, "Thank you, we are sorry about the wait.")
        with self.assertRaises(TransitionError):
            r.record_published(self.founder)
        ap.approve(self.fresh(self.founder), "ok")
        ap.record_human_execution(self.fresh(self.founder), "posted by hand")
        r.refresh_from_db()
        r.record_published(self.founder)
        self.assertEqual(r.status, "published_by_human")
