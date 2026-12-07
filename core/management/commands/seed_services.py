"""Create the four FLOWBIZ services and DRAFT workflow templates. Safe to re-run."""
from django.core.management.base import BaseCommand
from django.db import transaction

from delivery.models import Service, TemplateStep, WorkflowTemplate
from knowledge.models import KnowledgeItem

SERVICES = [
    ("whatsapp-conversion", "WhatsApp Revenue Conversion Systems", False,
     "No live messaging by FLOWBIZ or agents. No deceptive identity, pressure tactics, sensitive inferences or unsupported causal claims. Honour opt-outs.",
     [("Map enquiry journey, hours, FAQs, handoffs, bottlenecks", False, 0),
      ("Agree baseline and exact metric definitions with client", False, 3),
      ("Design workflow map, qualification fields, response library, escalation and follow-up", False, 7),
      ("QA response library (tone, claims, opt-out, escalation)", False, 9),
      ("Client approves response library", True, 10),
      ("Client configures their own WhatsApp tools (FLOWBIZ guides, client owns account)", False, 12),
      ("Pilot on agreed segment and date range", False, 14),
      ("Review exceptions, feedback, data quality and comparable outcomes", False, 28),
      ("Prepare pilot report draft for human review", True, 30)]),
    ("b2b-leads", "B2B Lead Generation and Appointment Setting", False,
     "No scraping, access-control bypass, bought lists, inferred private contact details or mass unsolicited messages. A human sends every message.",
     [("Derrick approves ICP, exclusions, geography, sector, offer, sources, channels", True, 0),
      ("Research accounts from permitted sources; record source and access date", False, 3),
      ("Qualify against approved criteria; separate fact from inference", False, 5),
      ("Prepare review batch for Derrick", False, 6),
      ("Draft personalised outreach per approved recipient", False, 7),
      ("Approve exact recipient, message and channel", True, 8),
      ("Human sends and records execution", False, 8),
      ("Classify replies, draft next steps, honour opt-outs", False, 12),
      ("Report with denominators, source coverage, opt-outs", False, 14)]),
    ("receivables-admin", "Receivables Follow-up (clerical AR administration)", False,
     "Clerical only. No ledger writes, fund handling, negotiation, threats, legal claims, third-party contact or success fees. Pending Kenyan legal review.",
     [("Obtain written scope and authorised client data; minimise fields", True, 0),
      ("Stage records and reconcile against client-provided data", False, 2),
      ("Flag duplicate, missing, conflicting, disputed, paid or unclear items", False, 3),
      ("Prepare ageing and exception report", False, 4),
      ("Draft neutral reminders from approved template and facts only", False, 5),
      ("Client approver reviews each recipient, amount, message, channel", True, 6),
      ("Human sends and records execution", False, 6),
      ("Record responses; escalate disputes and sensitive cases; pause contact", False, 10),
      ("Report counts and statuses; recovered cash only if client verifies", False, 14)]),
    ("maps-reviews", "Google Maps visibility and reviews (bonus add-on)", True,
     "Never fabricate, buy, gate or reward reviews, suppress legitimate negatives, use fake accounts, disclose private data or guarantee ranking.",
     [("Confirm client ownership and authority for profile access", True, 0),
      ("Dated baseline audit: completeness, category, hours, photos, duplicates, review count/rating", False, 2),
      ("Classify review themes and urgent issues", False, 4),
      ("Draft profile corrections and review replies", False, 5),
      ("Client/Derrick approves each correction and reply", True, 6),
      ("Human publishes and records execution", False, 6),
      ("Monthly report draft", False, 30)]),
]


DRAFT_KNOWLEDGE = [
    ("client-feedback-request", "Client: end-of-pilot feedback request", None, "template",
     "Hi [name], thank you for working with us on [service]. Before we decide next steps, could you share three things: what worked, "
     "what didn't, and whether you would continue? Honest answers help most. [Derrick to send personally.]"),
    ("client-referral-request", "Client: referral request (only after a good outcome they confirmed)", None, "template",
     "Hi [name], glad the pilot was useful. If you know another business owner who might want help with [problem], would you be happy "
     "to introduce us? Only if it feels right."),
    ("sales-referral-ask", "Sales: ask a contact for a warm referral", None, "template",
     "Hi [name], hope you're well. I've started FLOWBIZ, helping small businesses follow up on enquiries and admin more consistently. "
     "Do you know one or two business owners who struggle with [problem]? If so, would you be happy to ask them if I can get in touch? No pressure at all."),
    ("sales-first-contact-intro", "Sales: first contact after an introduction", None, "template",
     "Hello [name], [introducer] suggested I get in touch. I'm Derrick from FLOWBIZ. I'm speaking with [sector] owners about how they handle "
     "[problem], and I'd value your view. Would a 20-minute call or visit next week work for you?"),
    ("sales-follow-up-once", "Sales: single follow-up", None, "template",
     "Hello [name], just following up on my note from [day]. Happy to work around your schedule, or leave it if now isn't a good time."),
    ("sales-discovery-invite", "Sales: discovery invitation", None, "template",
     "Thanks, [name]. To make the most of your time, I'd like to understand how [process] works today. Would [day/time] or [day/time] suit you? "
     "30-40 minutes. Nothing to prepare."),
    ("sales-post-meeting-recap", "Sales: post-meeting thank-you and recap", None, "template",
     "Thank you for your time today, [name]. What I heard: [2-3 points]. Next step we agreed: [step, owner, date]. If I got anything wrong, please tell me."),
    ("receivables-reminder-neutral", "Receivables: neutral first reminder", "receivables-admin", "template",
     "Hello {debtor_name}, this is a friendly note from {business_name}. Our records show invoice {invoice_ref} "
     "for {currency} {amount} was due on {due_date}. If you have already paid, thank you, and please ignore this message. "
     "If anything on the invoice looks wrong, just reply and we will check it."),
    ("whatsapp-missed-enquiry-followup", "WhatsApp: follow-up after an unanswered enquiry", "whatsapp-conversion", "template",
     "Hello, thank you for contacting [business]. Sorry we missed your message earlier. Are you still looking for help with [item]? "
     "Reply STOP if you would prefer not to hear from us."),
    ("sop-human-send", "SOP: how a human sends an approved message", None, "sop",
     "1. Open the approval request in the review queue.\n2. Check recipient, channel and exact text.\n3. Approve only if all three are right.\n"
     "4. Copy the text and send it yourself from the client-approved account.\n5. Back in FLOWBIZ, record the human send.\n"
     "6. If anything changes before sending, edit the request. It returns to 'requested' and needs a fresh approval."),
    ("sop-receivables-escalation", "SOP: receivables escalation", "receivables-admin", "sop",
     "Pause contact and escalate to Derrick and the client approver for: dispute, hardship, wrong or deceased recipient, "
     "legal representation, complaint, threat, data mismatch, opt-out or any sensitive case. Never negotiate, threaten, "
     "or contact third parties. Record the category and a factual note."),
]


class Command(BaseCommand):
    help = "Seed services and draft workflow templates."

    @transaction.atomic
    def handle(self, *args, **opts):
        for code, name, bonus, exclusions, steps in SERVICES:
            svc, _ = Service.objects.update_or_create(code=code, defaults={"name": name, "is_bonus_addon": bonus, "hard_exclusions": exclusions})
            tpl, created = WorkflowTemplate.objects.get_or_create(service=svc, name=f"{name} standard workflow", version=1,
                                                                  defaults={"status": "draft", "purpose": "Draft v1 from master brief. Derrick to review and approve."})
            if created:
                for i, (title, needs_approval, day) in enumerate(steps, start=1):
                    TemplateStep.objects.create(template=tpl, order=i, title=title, requires_approval=needs_approval, days_from_start=day)
        for key, title, svc_code, kind, body in DRAFT_KNOWLEDGE:
            if not KnowledgeItem.objects.filter(key=key, client__isnull=True).exists():
                KnowledgeItem.objects.create(key=key, title=title, kind=kind, body=body, status="draft",
                                             service=Service.objects.get(code=svc_code) if svc_code else None,
                                             change_note="Starter draft from master brief. Review wording before approving.")
        self.stdout.write(self.style.SUCCESS("Services and draft templates ready. Templates are DRAFT until Derrick approves."))
