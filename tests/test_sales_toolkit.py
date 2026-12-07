"""Phase D: meeting prep separates facts from inferences; proposal draft keeps terms as placeholders; sales templates are drafts."""
from io import StringIO

from django.core.management import call_command

from crm.models import Evidence, Lead, Organisation, Source
from delivery.models import Service
from knowledge.models import KnowledgeItem

from .base import FlowbizTestCase


class SalesToolkitTests(FlowbizTestCase):
    def setUp(self):
        call_command("seed_service_packs", stdout=StringIO())
        org = Organisation.objects.create(name="[SYNTHETIC] Prep Co", is_synthetic=True)
        self.lead = Lead.objects.create(organisation=org, service=Service.objects.get(code="receivables-admin"),
                                        pain="Invoices chased by phone (fictional)", is_synthetic=True)
        src = Source.objects.create(title="Fictional website", kind="public_web", url="https://example.com/about")
        Evidence.objects.create(lead=self.lead, statement="Sells on 30-day credit (fictional)", kind="fact", source=src)
        Evidence.objects.create(lead=self.lead, statement="Probably has 50+ debtors (guess)", kind="hypothesis")
        Evidence.objects.create(lead=self.lead, statement="Unsourced claim", kind="fact")

    def test_meeting_prep_separates_facts_and_flags_unsourced(self):
        self.client.force_login(self.viewer)
        r = self.client.get(f"/leads/{self.lead.pk}/prep/")
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        facts = body.split("Verified facts")[1].split("Inferences")[0]
        self.assertIn("Sells on 30-day credit", facts)
        self.assertIn("https://example.com/about", facts)
        self.assertNotIn("50+ debtors", facts)
        self.assertIn("1 fact(s) have no source", body)

    def test_proposal_draft_has_placeholders_and_review_banner(self):
        self.client.force_login(self.founder)
        r = self.client.get(f"/leads/{self.lead.pk}/proposal/")
        self.assertContains(r, "DRAFT for Derrick. Not approved. Not sent.")
        self.assertContains(r, "TBD - Derrick to decide", count=5)
        self.assertContains(r, "needs professional review before it can be offered")
        self.assertNotContains(r, "KES")

    def test_anonymous_refused(self):
        self.assertEqual(self.client.get(f"/leads/{self.lead.pk}/prep/").status_code, 302)

    def test_sales_templates_seeded_as_drafts(self):
        items = KnowledgeItem.objects.filter(key__startswith="sales-")
        self.assertGreaterEqual(items.count(), 5)
        self.assertFalse(items.exclude(status="draft").exists())
