"""Shared synthetic fixtures for FLOWBIZ tests. Everything here is fictional."""
from io import StringIO

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase

from clients.models import Client, DataAsset, ScopeVersion
from crm.models import Contact, Organisation
from delivery.models import Service


class FlowbizTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        out = StringIO()
        call_command("setup_roles", stdout=out)
        call_command("seed_services", stdout=out)
        cls.founder = User.objects.create_user("founder_t", password="x-test-only-pw-123", is_staff=True)
        cls.founder.groups.add(Group.objects.get(name="Founder"))
        cls.operator = User.objects.create_user("operator_t", password="x-test-only-pw-123", is_staff=True)
        cls.operator.groups.add(Group.objects.get(name="Operator"))
        cls.viewer = User.objects.create_user("viewer_t", password="x-test-only-pw-123", is_staff=True)
        cls.viewer.groups.add(Group.objects.get(name="Viewer"))

    def fresh(self, user):
        """Reload a user so permission caches are clean."""
        return User.objects.get(pk=user.pk)

    def make_client(self, name="[SYNTHETIC] Test Co", service_code="whatsapp-conversion", gate="data_access_approved"):
        me = self.founder
        org = Organisation.objects.create(name=name, is_synthetic=True)
        Contact.objects.create(organisation=org, full_name="[SYNTHETIC] Owner", email="owner@example.com",
                               contact_permission=Contact.Permission.PERMITTED, is_synthetic=True)
        client = Client.objects.create(organisation=org, human_owner=me, is_synthetic=True, agreement_reference="fictional",
                                       approved_channels="email", named_approvers="owner", baseline="not measured: fictional")
        svc = Service.objects.get(code=service_code)
        ScopeVersion.objects.create(client=client, service=svc, summary="fictional", status="approved", approved_by=me, is_synthetic=True)
        DataAsset.objects.create(client=client, name="fictional export", purpose="test", authority_status="confirmed", is_synthetic=True)
        order = ["authorised", "scope_confirmed", "data_access_approved", "baseline_agreed", "kickoff", "ready"]
        if gate != "started":
            for g in order[: order.index(gate) + 1]:
                client.move_onboarding(g, me, "synthetic test")
        return client
