from pathlib import Path

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError

from crm.models import Contact
from imports.services import commit_batch, discard_batch, stage_csv
from knowledge.models import KnowledgeItem
from knowledge.services import approve_knowledge, new_draft_version
from receivables.models import ReceivableItem
from receivables.services import ageing_report, draft_reminder, qa_reminder_text, render_template

from .base import FlowbizTestCase

SAMPLES = Path(settings.BASE_DIR) / "samples"


class ImportTests(FlowbizTestCase):
    def setUp(self):
        self.client_rec = self.make_client(service_code="receivables-admin")
        self.raw = (SAMPLES / "SYNTHETIC_receivables.csv").read_bytes()

    def stage(self, raw=None, name="r.csv", client=None):
        return stage_csv(raw=raw or self.raw, filename=name, kind="receivables", actor=self.founder,
                         client=client or self.client_rec, is_synthetic=True)

    def test_blocked_before_data_gate(self):
        early = self.make_client(name="[SYNTHETIC] Early", gate="authorised")
        with self.assertRaises(ValidationError):
            self.stage(client=early)

    def test_file_checks(self):
        with self.assertRaises(ValidationError):
            self.stage(name="r.xlsx")
        with self.assertRaises(ValidationError):
            self.stage(raw=b"a" * (2 * 1024 * 1024 + 1))
        with self.assertRaises(ValidationError):
            self.stage(raw=b"foo,bar\n1,2\n")

    def test_preview_quarantine_minimisation(self):
        b = self.stage()
        self.assertEqual(ReceivableItem.objects.count(), 0)
        self.assertEqual(b.total_rows, 8)
        errors = " ".join(b.rows.values_list("errors", flat=True))
        self.assertIn("amount is not a number", errors)
        self.assertIn("formula", errors)
        self.assertEqual(errors.count("duplicate invoice_ref"), 2)
        self.assertIn("National ID", b.dropped_columns)
        self.assertNotIn("NOT-REAL", str(list(b.rows.values_list("data", flat=True))))

    def test_commit_rules(self):
        b = self.stage()
        with self.assertRaises(PermissionDenied):
            commit_batch(b, self.fresh(self.operator))
        commit_batch(b, self.founder)
        self.assertEqual(ReceivableItem.objects.count(), 4)
        with self.assertRaises(ValidationError):
            commit_batch(b, self.founder)
        commit_batch(self.stage(raw=b"invoice_ref,debtor_name,amount\nSYN-001,X,99999\n", name="r2.csv"), self.founder)
        item = ReceivableItem.objects.get(invoice_ref="SYN-001")
        self.assertEqual(str(item.amount), "12500.00")
        self.assertIn("conflicting_amount", item.flags)

    def test_discard_clears_and_contacts_unknown(self):
        raw = (SAMPLES / "SYNTHETIC_contacts.csv").read_bytes()
        b = stage_csv(raw=raw, filename="c.csv", kind="contacts", actor=self.founder, is_synthetic=True)
        self.assertEqual(b.quarantined_rows, 1)
        commit_batch(b, self.founder)
        c = Contact.objects.get(full_name="[SYNTHETIC] Demo Pharmacist")
        self.assertFalse(c.can_be_contacted)
        b2 = stage_csv(raw=raw, filename="c2.csv", kind="contacts", actor=self.founder, is_synthetic=True)
        discard_batch(b2, self.founder, "t")
        self.assertTrue(all(r.data == {} for r in b2.rows.all()))
        commit_batch(stage_csv(raw=raw, filename="c3.csv", kind="contacts", actor=self.founder, is_synthetic=True), self.founder)
        self.assertEqual(Contact.objects.filter(full_name="[SYNTHETIC] Demo Pharmacist").count(), 1)


class ReceivablesTests(FlowbizTestCase):
    def setUp(self):
        self.cl = self.make_client(name="[SYNTHETIC] AR Co", service_code="receivables-admin")
        csv = (b"invoice_ref,debtor_name,debtor_contact,amount,due_date,status\n"
               b"R-1,[SYNTHETIC] A,a@example.com,2500,2026-01-30,open\n"
               b"R-2,[SYNTHETIC] B,,3000,2026-01-30,open\n"
               b"R-3,[SYNTHETIC] C,c@example.com,700,2026-01-30,disputed\n"
               b"R-4,[SYNTHETIC] D,d@example.com,800,2099-01-30,open\n")
        commit_batch(stage_csv(raw=csv, filename="ar.csv", kind="receivables", actor=self.founder, client=self.cl, is_synthetic=True), self.founder)
        for i in ReceivableItem.objects.all():
            i.reconcile(self.founder)
        self.tpl = KnowledgeItem.objects.get(key="receivables-reminder-neutral")

    def item(self, ref):
        return ReceivableItem.objects.get(invoice_ref=ref)

    def test_reconcile_routes_exceptions(self):
        self.assertEqual(self.item("R-1").status, "reconciled_ok")
        self.assertEqual(self.item("R-2").status, "exception")
        self.assertEqual(self.item("R-3").status, "exception")
        self.assertIn("not_yet_due", self.item("R-4").flags)

    def test_draft_gates(self):
        with self.assertRaises(ValidationError):
            draft_reminder(self.item("R-1"), self.tpl, "email", self.founder)  # template not approved
        with self.assertRaises(PermissionDenied):
            approve_knowledge(self.tpl, self.fresh(self.operator))
        approve_knowledge(self.tpl, self.founder)
        with self.assertRaises(ValidationError):
            draft_reminder(self.item("R-4"), self.tpl, "email", self.founder)
        with self.assertRaises(ValidationError):
            draft_reminder(self.item("R-3"), self.tpl, "email", self.founder)
        ap = draft_reminder(self.item("R-1"), self.tpl, "email", self.fresh(self.operator))
        self.assertEqual(ap.status, "requested")
        self.assertIn("2,500.00", ap.payload)

    def test_qa_and_field_allowlist(self):
        with self.assertRaises(ValidationError):
            qa_reminder_text("Pay now or we take legal action and list you with CRB.")
        with self.assertRaises(ValidationError):
            render_template("Hi {debtor_name}, ID {national_id}", self.item("R-1"))

    def test_send_paid_verified_and_escalation(self):
        approve_knowledge(self.tpl, self.founder)
        it = self.item("R-1")
        ap = draft_reminder(it, self.tpl, "email", self.founder)
        it.refresh_from_db()
        with self.assertRaises(ValidationError):
            it.record_sent(self.founder)
        ap.approve(self.founder)
        ap.record_human_execution(self.founder, "sent")
        it.refresh_from_db()
        it.record_sent(self.founder, "sent")
        it.record_client_says_paid(self.founder, "client said")
        with self.assertRaises(ValidationError):
            self.item("R-1").record_verified_paid(self.fresh(self.operator), "x")
        it.refresh_from_db()
        it.record_verified_paid(self.founder, "client confirmed")
        self.assertIn("KES 2,500.00 across 1 items", ageing_report(self.cl))
        self.assertEqual(str(self.item("R-1").amount), "2500.00")  # never changed

    def test_escalation_revokes_draft(self):
        approve_knowledge(self.tpl, self.founder)
        it = self.item("R-1")
        ap = draft_reminder(it, self.tpl, "email", self.founder)
        it.refresh_from_db()
        it.escalate(self.founder, "hardship", "fictional")
        ap.refresh_from_db()
        self.assertEqual((it.status, ap.status), ("paused", "revoked"))
        with self.assertRaises(ValidationError):
            it.escalate(self.founder, "dispute", " ")

    def test_approved_knowledge_frozen_by_versioning(self):
        approve_knowledge(self.tpl, self.founder)
        d = new_draft_version(self.tpl, self.founder, change_note="t")
        self.assertEqual((d.status, d.version), ("draft", 2))
