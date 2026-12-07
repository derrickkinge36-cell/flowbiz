from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone

from core.models import ApprovalRequest, AuditEvent

from .base import FlowbizTestCase


class ApprovalBindingTests(FlowbizTestCase):
    def req(self, **kw):
        d = dict(action_type="send_proposal", recipient="Owner <owner@example.com>", channel="email",
                 payload="Hello, proposal attached.", requested_by=self.operator, is_synthetic=True)
        d.update(kw)
        return ApprovalRequest.objects.create(**d)

    def test_operator_cannot_approve(self):
        with self.assertRaises(PermissionDenied):
            self.req().approve(self.fresh(self.operator))

    def test_edit_after_approval_voids_it(self):
        ap = self.req()
        ap.approve(self.founder)
        self.assertTrue(ap.is_valid_for_execution())
        ap.payload += " 20% discount!"
        ap.save()
        ap.refresh_from_db()
        self.assertEqual(ap.status, "requested")
        with self.assertRaises(ValidationError):
            ap.record_human_execution(self.founder)

    def test_recipient_and_channel_are_bound(self):
        for field, value in (("recipient", "Someone else"), ("channel", "sms")):
            ap = self.req()
            ap.approve(self.founder)
            setattr(ap, field, value)
            ap.save()
            ap.refresh_from_db()
            self.assertEqual(ap.status, "requested", field)

    def test_expired_cannot_be_approved_or_executed(self):
        ap = self.req(expires_at=timezone.now() - timedelta(minutes=1))
        with self.assertRaises(ValidationError):
            ap.approve(self.founder)
        self.assertEqual(ap.status, "expired")

    def test_revoke_and_reject_need_reason(self):
        ap = self.req()
        with self.assertRaises(ValidationError):
            ap.reject(self.founder, " ")
        ap.approve(self.founder)
        ap.revoke(self.founder, "client changed mind")
        with self.assertRaises(ValidationError):
            ap.record_human_execution(self.founder)

    def test_execution_once_only(self):
        ap = self.req()
        ap.approve(self.founder)
        ap.record_human_execution(self.founder, "sent myself")
        with self.assertRaises(ValidationError):
            ap.record_human_execution(self.founder)
        self.assertTrue(AuditEvent.objects.filter(action="human_executed_approved_action").exists())


class AuditTests(FlowbizTestCase):
    def test_audit_append_only(self):
        ap = ApprovalRequest.objects.create(action_type="x", recipient="r", channel="email", payload="p", is_synthetic=True)
        ap.approve(self.founder)
        ev = AuditEvent.objects.first()
        with self.assertRaises(ValidationError):
            ev.save()
        with self.assertRaises(ValidationError):
            ev.delete()
