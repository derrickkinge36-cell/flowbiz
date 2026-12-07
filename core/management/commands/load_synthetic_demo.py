"""Load clearly labelled SYNTHETIC demo records. Never use for real data.

Walks one fictional lead through the pipeline, onboards it as a pilot client,
creates tasks from a template and records sample metrics.
"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from clients.models import Client, DataAsset, ScopeVersion
from crm.models import Contact, Evidence, Lead, Organisation, Source
from delivery.models import Project, Service, WorkflowTemplate
from reports.models import MetricDefinition, MetricObservation

TAG = "[SYNTHETIC]"


class Command(BaseCommand):
    help = "Load synthetic demo data (requires seed_services and a Founder user)."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True, help="Founder user to record as actor")

    @transaction.atomic
    def handle(self, *args, **o):
        User = get_user_model()
        try:
            me = User.objects.get(username=o["username"])
        except User.DoesNotExist:
            raise CommandError("User not found. Create it with createsuperuser first.")
        if Organisation.objects.filter(name__startswith=TAG).exists():
            self.stdout.write("Synthetic data already present. Nothing done.")
            return
        svc = Service.objects.get(code="whatsapp-conversion")
        today = timezone.localdate()
        syn = {"is_synthetic": True, "created_by": me}

        src = Source.objects.create(title=f"{TAG} Owner conversation notes", kind=Source.Kind.INTERVIEW,
                                    provenance="Fictional record for demo only.", **syn)
        org = Organisation.objects.create(name=f"{TAG} Mfano Bakery Ltd", sector="Food retail", location="Nairobi (fictional)", **syn)
        contact = Contact.objects.create(organisation=org, full_name=f"{TAG} Demo Owner", role="Owner",
                                         email="owner@example.com", preferred_channel="whatsapp",
                                         contact_permission=Contact.Permission.PERMITTED,
                                         permission_basis="Fictional: owner asked for a follow-up call.", **syn)
        lead = Lead.objects.create(organisation=org, primary_contact=contact, service=svc, source=src,
                                   pain="Fictional: enquiries go unanswered after 6pm.",
                                   next_action="Prepare discovery questions", next_action_due=today + timedelta(days=1),
                                   owner=me, **syn)
        Evidence.objects.create(statement="Fictional: owner estimates many evening enquiries go unanswered.",
                                kind=Evidence.Kind.HYPOTHESIS, lead=lead, **syn)
        for stage in ["researched", "qualified", "contact_approved", "contacted_by_human", "conversation", "discovery"]:
            lead.move_to(stage, me, "Synthetic demo walk-through")

        # A second lead left early in the pipeline
        org2 = Organisation.objects.create(name=f"{TAG} Kilele Hardware", sector="Hardware", location="Nakuru (fictional)", **syn)
        Lead.objects.create(organisation=org2, service=Service.objects.get(code="receivables-admin"),
                            next_action="Find a referral", next_action_due=today + timedelta(days=5), owner=me, **syn)

        # Onboard the first as a pilot client
        client = Client.objects.create(organisation=org, lead=lead, human_owner=me,
                                       agreement_reference="Fictional: signed pilot letter in Drive/FLOWBIZ/Clients/Demo",
                                       approved_channels="WhatsApp Business (client-owned, client sends)",
                                       named_approvers="Demo Owner", baseline="Not measured yet: to be agreed in week 1", **syn)
        org.relationship = Organisation.Relationship.PILOT
        org.save()
        ScopeVersion.objects.create(client=client, service=svc, summary="Fictional 4-week WhatsApp follow-up pilot.",
                                    status=ScopeVersion.Status.APPROVED, approved_by=me, approved_at=timezone.now(), **syn)
        DataAsset.objects.create(client=client, name="Fictional enquiry log sample", purpose="Map enquiry journey",
                                 fields_collected="date, enquiry type, response time (no names or numbers)",
                                 authority_status=DataAsset.Authority.CONFIRMED, retain_until=today + timedelta(days=90), **syn)
        for gate in ["authorised", "scope_confirmed", "data_access_approved"]:
            client.move_onboarding(gate, me, "Synthetic demo walk-through")

        tpl = WorkflowTemplate.objects.filter(service=svc).first()
        project = Project.objects.create(client=client, service=svc, template=tpl, name="Demo WhatsApp pilot",
                                         owner=me, due_date=today + timedelta(days=30), **syn)
        project.create_tasks_from_template(me)

        metric = MetricDefinition.objects.create(client=client, name="Enquiries answered within 1 hour",
                                                 definition="Fictional definition for demo.", unit="enquiries", **syn)
        MetricObservation.objects.create(metric=metric, period_start=today - timedelta(days=6), period_end=today,
                                         value_kind=MetricObservation.Kind.NOT_MEASURED, notes="Baseline not yet agreed.", **syn)
        self.stdout.write(self.style.SUCCESS("Synthetic demo loaded. All records are flagged is_synthetic and prefixed [SYNTHETIC]."))
