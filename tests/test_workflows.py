from django.core.exceptions import ValidationError

from clients.models import Client
from crm.models import Contact, Evidence, Lead, Organisation, Source
from delivery.models import Project, Service, WorkflowTemplate

from .base import FlowbizTestCase


class LeadPipelineTests(FlowbizTestCase):
    def setUp(self):
        org = Organisation.objects.create(name="[SYNTHETIC] Lead Co", is_synthetic=True)
        self.contact = Contact.objects.create(organisation=org, full_name="[SYNTHETIC] P", contact_permission="permitted", is_synthetic=True)
        self.lead = Lead.objects.create(organisation=org, primary_contact=self.contact, is_synthetic=True)

    def test_illegal_jump_and_empty_reason_refused(self):
        with self.assertRaises(ValidationError):
            self.lead.move_to("won", self.founder, "x")
        with self.assertRaises(ValidationError):
            self.lead.move_to("researched", self.founder, " ")

    def test_qualify_needs_evidence_and_contact_approval_needs_permission(self):
        self.lead.move_to("researched", self.founder, "r")
        with self.assertRaises(ValidationError):
            self.lead.move_to("qualified", self.founder, "q")
        Evidence.objects.create(statement="fictional", kind="hypothesis", lead=self.lead, is_synthetic=True)
        self.lead.move_to("qualified", self.founder, "q")
        with self.assertRaises(ValidationError):
            self.lead.move_to("contact_approved", self.fresh(self.operator), "op")
        self.contact.contact_permission = "refused"
        self.contact.save()
        self.lead.refresh_from_db()
        with self.assertRaises(ValidationError):
            self.lead.move_to("contact_approved", self.founder, "x")
        self.assertTrue(Contact.objects.get(pk=self.contact.pk).suppressed)

    def test_events_logged(self):
        self.lead.move_to("researched", self.founder, "r")
        self.assertEqual(self.lead.events.count(), 1)


class OnboardingAndDeliveryTests(FlowbizTestCase):
    def test_gates(self):
        client = self.make_client(gate="started")
        with self.assertRaises(ValidationError):
            client.move_onboarding("scope_confirmed", self.founder, "skip")
        with self.assertRaises(ValidationError):
            client.move_onboarding("authorised", self.fresh(self.operator), "op")
        client.agreement_reference = ""
        with self.assertRaises(ValidationError):
            client.move_onboarding("authorised", self.founder, "no ref")

    def test_work_blocked_before_data_gate(self):
        client = self.make_client(gate="scope_confirmed")
        svc = Service.objects.get(code="whatsapp-conversion")
        p = Project.objects.create(client=client, service=svc, template=WorkflowTemplate.objects.get(service=svc),
                                   name="t", is_synthetic=True)
        tasks = p.create_tasks_from_template(self.founder)
        self.assertEqual(len(tasks), 9)
        t = tasks[0]
        t.move_to("ready", self.founder, "x")
        with self.assertRaises(ValidationError):
            t.move_to("in_progress", self.founder, "x")

    def test_live_project_needs_approved_template(self):
        client = self.make_client()
        client.is_synthetic = False
        svc = Service.objects.get(code="whatsapp-conversion")
        p = Project.objects.create(client=client, service=svc, template=WorkflowTemplate.objects.get(service=svc), name="live")
        with self.assertRaises(ValidationError):
            p.create_tasks_from_template(self.founder)
