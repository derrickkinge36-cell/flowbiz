"""Service-specific playbook sections (DRAFT). Rendered into docs/services/*.md by `export_playbooks`."""

PROPOSAL_SCOPE = {
    "whatsapp-conversion": "FLOWBIZ will map the enquiry journey, agree a baseline from an anonymised sample, design qualification fields, a response library, "
                           "follow-up and handoff rules, guide the client to set these up in their own WhatsApp Business account, review a pilot segment and report weekly. "
                           "The client sends all messages.",
    "b2b-leads": "FLOWBIZ will agree an ICP and exclusions with the client, research accounts from permitted sources, present batches for approval, "
                 "draft outreach for approval, track replies and appointments, and report weekly. A human sends every message.",
    "receivables-admin": "NOT FOR SALE until counsel review (C-008). Draft scope: FLOWBIZ will stage the client's authorised invoice list, reconcile it, report ageing "
                         "and exceptions, prepare neutral reminder drafts for approval and track responses. The client keeps the ledger and confirms payments.",
    "maps-reviews": "FLOWBIZ will confirm listing ownership, record a dated baseline audit, propose corrections for approval, classify reviews, draft replies "
                    "for approval and report monthly. A human publishes every change and reply.",
}

STATUS = {"whatsapp-conversion": "DRAFT", "b2b-leads": "DRAFT", "receivables-admin": "NEEDS PROFESSIONAL REVIEW", "maps-reviews": "DRAFT"}

SPECIFICS = {
    "whatsapp-conversion": """## Enquiry journey (map with the client)

1. Source: click-to-chat link, Instagram, Facebook, referral, walk-in follow-up.
2. First contact: who sees it, within which hours.
3. First reply: what is said, how fast (baseline from the sample).
4. Qualification: the fields the client agrees (e.g. item, quantity, date needed, location, budget range).
5. Quote or answer.
6. Follow-up: when, how many times, when to stop.
7. Handoff: which enquiries go to the owner (complaints, refunds, large orders, unusual requests).
8. Outcome: order, booking, lost, still open (only if the client's records show it).

## Channels and hours

Record the channels in use, staffed hours, after-hours expectation and who covers. Disclose automation where any is used (labels, quick replies, away messages).

## Response library (structure)

Greeting and first reply; missed-enquiry follow-up; price/availability answer; quote follow-up; after-hours reply; handoff to owner; complaint acknowledgement; opt-out confirmation. Every entry: purpose, when to use, exact text, who approved it, version. Starter entries are DRAFT templates in the app.

## Complaints and opt-outs

Complaint: acknowledge, do not argue, hand to the owner the same day. Opt-out (STOP, "don't message me"): confirm once, record suppression, never message again.

## Baseline method

Two weeks of anonymised enquiries: date/time, source, type, first response minutes (blank if none), followed up, qualified, outcome. No names, numbers or message text.

## Sample output

See the fictional "Mfano Bakery" walkthrough in the demo (`/demo/whatsapp-conversion/`).
""",
    "b2b-leads": """## ICP sheet (agree in writing with the client)

Sector(s), company size, geography (towns/counties), buyer role, trigger signals, offer fit, deal size range, exclusions (sectors, named companies, current clients).

## Permitted sources

Allowed: the client's own CRM and referrals; public company websites; public business directories whose terms allow it; events the client attended; public procurement or registry pages for company facts. Record source and access date for every account.
Not allowed: scraping; bought or rented lists; guessing private emails or numbers; personal social media profiles; anything the source's terms forbid.

## Evidence standard

Each account needs at least two facts from a source that match the ICP. Inferences are written separately and marked. Confidence: high (2+ facts, recent), medium, low.

## Channel and contact review

Contact a role through a channel the business published for business enquiries, or through the client's own relationship. Check suppression before every batch. Record the lawful basis note on the contact (see C-003, C-005).

## Batch review

Batches of 10-20 accounts. Client approves, rejects or suppresses each account before any message is drafted.

## Tracking

Prospect states: candidate -> approved for outreach -> drafted -> sent by human -> replied -> appointment booked -> appointment held, or rejected/suppressed/opted out. Report with denominators.

## Sample output

See the fictional "Kilele IT Services" walkthrough (`/demo/b2b-leads/`).
""",
    "receivables-admin": """**Live service is gated on qualified Kenyan legal review (C-008).** Until then, demos use fictional data only.

## Authorised minimum CSV

Columns: invoice_ref, debtor_name, debtor_contact (approved channel only), amount, currency, issue_date, due_date, status. Never ID numbers, bank details or unrelated personal data. Written authority from the client for each file.

## Import and checks

Upload -> preview -> rows with problems are quarantined (duplicates, missing amounts, bad dates, formula-like text) -> human commits the clean rows. Nothing overwrites existing records.

## Reconciliation and ageing

Flags: duplicate, missing contact, not yet due, disputed, already paid, amount mismatch. Ageing buckets: not yet due, 1-30, 31-60, 61-90, 90+, no due date.

## Exceptions (pause and hand to the client)

Dispute, hardship, wrong or deceased recipient, legal representation, complaint, threat, data mismatch, opt-out, anything sensitive.

## Neutral reminder

From the approved template only. Friendly, factual, offers a way to flag errors. No threats, deadlines with consequences, CRB mentions, legal language or "final demand". The QA checker blocks these patterns.

## Approval and send record

Client approver approves each exact reminder (recipient, channel, text). A human sends it and records the send. Payments count only when the client confirms in writing.

## Sample output

See the fictional "Baraka Hardware Supplies" walkthrough (`/demo/receivables-admin/`).
""",
    "maps-reviews": """## Ownership and access

The client confirms they own or manage the listing. Access is delegated through Google's manager roles, never by sharing a password.

## Dated baseline audit

Category, hours, services, contact details, photos count, duplicates, review count, average rating, notes. Date every audit.

## Approved edits

Propose corrections as a list. The client approves each. A human makes the change and records it.

## Review themes and replies

Classify each review: service, price, quality, waiting time, staff, other. Urgent (allegation, safety, legal threat, compensation, personal data): escalate to the owner, no draft. Other reviews: reply draft that thanks, addresses the point, invites direct contact where useful, and never mentions incentives or asks for a change.

## Banned

Fake, bought, gated or incentivised reviews; asking anyone to change or remove a review; suppressing legitimate reviews; fake profiles; disclosing customer details; ranking promises.

## Sample output

See the fictional "Upendo Salon" walkthrough (`/demo/maps-reviews/`).
""",
}
