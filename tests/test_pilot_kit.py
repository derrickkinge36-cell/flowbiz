"""Phase 6: pilot terms stay drafts with placeholders; real-client data gates block kickoff and start; exit checklist gates closing."""
from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError

from clients.models import Client, DataAsset, ScopeVersion
from core.workflow import TransitionError
from crm.models import Organisation
from delivery.models import Service
from reports.models import Report
from services.models import PLACEHOLDER, PilotBrief, PilotCheckIn
from services.pilot import build_pilot_report

from .base import FlowbizTestCase

BASE = dict(problem="p", scope_summary="s", included_work="i", excluded_work="e", data_handling="d", channels="c", approvers="a")


class PilotKitTests(FlowbizTestCase):
    def real_client(self, code="whatsapp-conversion"):
        me = self.founder
        org = Organisation.objects.create(name="Pilot Test Co (fictional, non-synthetic flag for gate test)")
        c = Client.objects.create(organisation=org, human_owner=me, agreement_reference="drive/pilot.pdf",
                                  approved_channels="email", named_approvers="owner", baseline="not measured: test")
        ScopeVersion.objects.create(client=c, service=Service.objects.get(code=code), summary="s", status="approved", approved_by=me)
        DataAsset.objects.create(client=c, name="export", purpose="pilot", authority_status="confirmed")
        for g in ["authorised", "scope_confirmed", "data_access_approved", "baseline_agreed"]:
            c.move_onboarding(g, me, "test")
        return c

    def brief(self, client, code="whatsapp-conversion", **kw):
        return PilotBrief.objects.create(client=client, service=Service.objects.get(code=code),
                                         mode="real_client" if not client.is_synthetic else "synthetic_demo", **{**BASE, **kw})

    def decide(self, b):
        for f in ("duration", "eligibility", "workload_cap", "success_measures", "response_expectations", "exit_and_retention"):
            setattr(b, f, "decided (test)")
        b.price_status = "free_approved"
        b.save()

    def test_defaults_are_placeholders_and_real_approval_blocked_until_decided(self):
        b = self.brief(self.real_client())
        self.assertEqual(b.status, "draft")
        self.assertEqual(b.price_status, "tbd")
        self.assertIn(PLACEHOLDER, b.duration)
        self.assertIn("price_status", b.placeholders())
        with self.assertRaises(TransitionError):
            b.move_to("approved_by_derrick", self.fresh(self.founder), "ok")
        self.decide(b)
        with self.assertRaises(TransitionError):
            b.move_to("approved_by_derrick", self.fresh(self.operator), "ok")
        b.move_to("approved_by_derrick", self.fresh(self.founder), "terms decided")
        self.assertTrue(b.terms_hash)

    def test_proposed_price_cannot_be_approved_and_amount_only_for_paid(self):
        b = self.brief(self.real_client())
        self.decide(b)
        b.price_status = "paid_proposed"
        b.save()
        with self.assertRaises(TransitionError):
            b.move_to("approved_by_derrick", self.fresh(self.founder), "ok")
        b.price_status, b.price_amount = "free_approved", Decimal("100")
        with self.assertRaises(ValidationError):
            b.full_clean()

    def test_edit_after_approval_returns_to_draft_and_agreed_terms_lock(self):
        b = self.brief(self.real_client())
        self.decide(b)
        b.move_to("approved_by_derrick", self.fresh(self.founder), "ok")
        b.workload_cap = "changed"
        b.save()
        b.refresh_from_db()
        self.assertEqual(b.status, "draft")
        b.move_to("approved_by_derrick", self.fresh(self.founder), "ok again")
        with self.assertRaises(TransitionError):
            b.move_to("client_agreed", self.fresh(self.founder), "no ref")
        b.client_agreement_ref = "drive/signed-pilot.pdf"
        b.save()
        b.move_to("client_agreed", self.fresh(self.founder), "signed")
        b.duration = "8 weeks"
        with self.assertRaises(ValidationError):
            b.save()

    def test_real_client_kickoff_and_start_gates(self):
        c = self.real_client()
        with self.assertRaises(TransitionError):
            c.move_onboarding("kickoff", self.fresh(self.founder), "no brief")
        b = self.brief(c)
        self.decide(b)
        b.move_to("approved_by_derrick", self.fresh(self.founder), "ok")
        b.client_agreement_ref = "drive/signed.pdf"
        b.save()
        b.move_to("client_agreed", self.fresh(self.founder), "signed")
        c.move_onboarding("kickoff", self.fresh(self.founder), "brief agreed")
        with self.assertRaises(TransitionError) as e:
            b.move_to("running", self.fresh(self.founder), "go")
        msg = str(e.exception)
        self.assertIn("retention", msg)
        self.assertIn("human contacts", msg)
        self.assertIn("counsel", msg)

    def test_receivables_needs_counsel_review_done(self):
        c = self.real_client("receivables-admin")
        c.data_assets.update(retain_until=date(2027, 3, 1))
        b = self.brief(c, code="receivables-admin", human_contacts="Owner and Derrick", counsel_review="not_required", counsel_note="x")
        self.decide(b)
        b.move_to("approved_by_derrick", self.fresh(self.founder), "ok")
        b.client_agreement_ref = "ref"
        b.save()
        b.move_to("client_agreed", self.fresh(self.founder), "signed")
        with self.assertRaises(TransitionError):
            b.move_to("running", self.fresh(self.founder), "go")
        b.counsel_review = "done"
        b.save()
        b.move_to("running", self.fresh(self.founder), "go")
        self.assertEqual(b.status, "running")

    def test_mode_must_match_client(self):
        c = self.make_client()
        b = PilotBrief(client=c, service=Service.objects.get(code="whatsapp-conversion"), mode="real_client", **BASE)
        with self.assertRaises(ValidationError):
            b.full_clean()

    def test_synthetic_pilot_reports_and_exit_checklist(self):
        c = self.make_client(gate="kickoff")
        b = self.brief(c, is_synthetic=True, start_date=date(2026, 11, 20))
        PilotCheckIn.objects.create(brief=b, week_ending=date(2026, 12, 5), delivery_hours=Decimal("4"), client_feedback="useful (fictional)")
        b.move_to("approved_by_derrick", self.fresh(self.founder), "synthetic demo")  # placeholders allowed for synthetic
        b.client_agreement_ref = "fictional"
        b.save()
        b.move_to("client_agreed", self.fresh(self.founder), "fictional")
        b.move_to("running", self.fresh(self.founder), "fictional")
        r = build_pilot_report(b, self.founder, period_start=date(2026, 11, 29), period_end=date(2026, 12, 5))
        self.assertIn("SYNTHETIC EXAMPLE - NOT A CLIENT RESULT", r.body)
        self.assertIn("delivery hours: 4", r.body)
        self.assertIn("useful (fictional)", r.body)
        with self.assertRaises(TransitionError):
            b.move_to("closed", self.fresh(self.founder), "done")
        b.exit_decision, b.exit_report_done, b.exit_learning = "stop", True, "Fictional learning"
        b.save()
        end = build_pilot_report(b, self.founder, final=True, period_end=date(2026, 12, 5))
        self.assertIn("Exit checklist", end.body)
        b.move_to("closed", self.fresh(self.founder), "done")
        self.assertEqual(Report.objects.filter(client=c).count(), 2)


class LifecycleTests(FlowbizTestCase):
    def test_lifecycle_stepper_marks_current_step_and_workspace_shows_it(self):
        from clients.lifecycle import client_lifecycle
        from governance.models import SupportIssue
        c = self.make_client(gate="data_access_approved")
        steps = client_lifecycle(c)
        self.assertEqual(len(steps), 9)
        self.assertEqual([s[2] for s in steps[:3]], ["done", "done", "current"])
        self.assertTrue(all(s[2] == "todo" for s in steps[3:]))
        SupportIssue.objects.create(client=c, raised_by="Owner", summary="Where is the report? (fictional)", is_synthetic=True)
        self.client.force_login(self.founder)
        r = self.client.get(f"/clients/{c.pk}/")
        self.assertContains(r, "Lifecycle")
        self.assertContains(r, "Support issues (1 open)")

    def test_support_issue_resolution_needs_note(self):
        from governance.models import SupportIssue
        c = self.make_client()
        i = SupportIssue(client=c, raised_by="Owner", summary="x", status="resolved")
        with self.assertRaises(ValidationError):
            i.full_clean()
