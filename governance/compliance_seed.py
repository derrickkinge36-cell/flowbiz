"""Starting Kenya readiness items. Source notes summarise what an official page said on the checked date; they are not legal conclusions.
Every item starts unresolved. Only a named professional (with evidence) can clear one."""
from datetime import date

CHECKED = date(2026, 12, 7)
ODPC = "https://www.odpc.go.ke/wp-content/uploads/2024/02/ODPC-Guidance-Note-on-Registration-of-Data-Controllers-and-Data-Processors.pdf"
BRS = "https://brs.go.ke/entities-registered/\nhttps://brs.go.ke/companies-registry/"
KRA = "https://www.kra.go.ke/services/service/16"

ITEMS = [
    dict(ref="C-001", area="Data protection: registration", status="needs_counsel", checked_on=CHECKED, sources=ODPC,
         workflows=["real_client_data", "external_marketing", "business_setup"],
         question="Must FLOWBIZ register with the ODPC as a data controller and/or processor, in which role(s), and before what activity?",
         source_notes="ODPC guidance note (Feb 2024), read 7 Dec 2026 by Claude: controllers/processors handling personal data of people in Kenya must register "
                      "unless exempt. Private entities with annual turnover of KES 5 million or more, or more than 10 employees, must register. "
                      "Some sectors must register regardless of size; the list includes 'direct marketing', 'hospitality' and 'financial services'. "
                      "Certificate valid two years. Fees listed from KES 4,000 (micro/small) to KES 40,000.",
         applicability="Hypothesis: B2B outreach and WhatsApp follow-up work may be treated as direct marketing, which would make registration "
                       "mandatory regardless of FLOWBIZ's size. FLOWBIZ may be a processor for clients and a controller for its own prospect records. "
                       "Counsel to confirm roles and whether the 2024 guidance is still current."),
    dict(ref="C-002", area="Data protection: lawful basis and processor terms", status="needs_counsel", workflows=["real_client_data"],
         sources="Data Protection Act 2019\nData Protection (General) Regulations 2021\nhttps://www.odpc.go.ke/",
         question="What lawful basis, notices and written processor terms are needed before FLOWBIZ handles a client's customer data?"),
    dict(ref="C-003", area="Direct marketing: consent and opt-out", status="needs_counsel", workflows=["external_marketing", "platform_use"],
         sources="Data Protection Act 2019 s.37\nhttps://www.ca.go.ke/",
         question="What consent and opt-out rules apply to email, SMS and WhatsApp messages sent by clients (and by FLOWBIZ to its own prospects)?"),
    dict(ref="C-004", area="Cross-border transfer and AI providers", status="needs_counsel", workflows=["live_ai_provider", "real_client_data"],
         sources="Data Protection Act 2019 Part VI\nhttps://www.odpc.go.ke/",
         question="Are transfers to cloud tools or AI providers outside Kenya allowed for client data, and on what safeguards?"),
    dict(ref="C-005", area="B2B contact sourcing", status="needs_counsel", workflows=["external_marketing"],
         sources="Data Protection Act 2019\nTerms of use of each source directory",
         question="What may FLOWBIZ collect and use when researching business contacts for a client's outreach?"),
    dict(ref="C-006", area="WhatsApp platform policy", status="unreviewed", workflows=["platform_use"],
         sources="https://business.whatsapp.com/policy\nhttps://www.whatsapp.com/legal/commerce-policy\nhttps://www.whatsapp.com/legal/business-solution-terms (AI provider clause; Last Modified 6 Mar 2026; checked 7 Dec 2026)",
         question="Does a business-specific AI receptionist fall within the 'incidental or ancillary' AI use the WhatsApp Business Solution Terms allow? Which policies limit opt-in, templates and follow-ups? See docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md."),
    dict(ref="C-007", area="Google Business Profile and review policy", status="unreviewed", workflows=["platform_use"],
         sources="https://support.google.com/contributionpolicy/\nhttps://support.google.com/business/answer/3038177",
         question="Which Google rules govern profile edits, review requests and replies (no incentives, no gating, no fake reviews)? Policy page checked 7 Dec 2026; Business Profile API access requires an approved request. See docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md."),
    dict(ref="C-008", area="Receivables activity boundary", status="needs_counsel", workflows=["receivables_launch"],
         sources="Relevant Kenyan statutes and regulators to be identified by counsel",
         question="Could clerical receivables follow-up count as debt collection or another regulated activity? Is any licence needed?",
         applicability="Receivables stays clerical (no demands, negotiation, funds, ledger changes, success fees) until counsel answers."),
    dict(ref="C-009", area="eTIMS, VAT and invoicing", status="needs_counsel", checked_on=CHECKED, sources=KRA, workflows=["billing"],
         question="What are FLOWBIZ's own eTIMS, VAT, income tax and invoicing obligations, and which eTIMS option fits?",
         source_notes="KRA eTIMS page, read 7 Dec 2026 by Claude: 'All persons engaged in business are required to on-board eTIMS and issue "
                      "electronic tax invoices.' Options include the online portal, eTIMS Client, eTIMS Lite (web via eCitizen, USSD *222#, app) and "
                      "system-to-system integration. Registration for eTIMS comes before installing a solution. Where a supplier is a small business under "
                      "KES 5 million turnover, buyer-initiated invoicing is described.",
         applicability="Accountant to confirm which option and obligations apply once FLOWBIZ's legal form and turnover are known."),
    dict(ref="C-010", area="Records retention", status="needs_counsel", workflows=["real_client_data", "billing"],
         sources="Counsel and accountant to advise", question="How long must FLOWBIZ keep client, business and tax records, and when must it delete?"),
    dict(ref="C-011", area="Client agreement and pilot terms", status="needs_counsel", workflows=["real_client_data"],
         sources="Counsel template", question="Minimum client and free-pilot terms: scope, data processing, approvals, liability, IP, confidentiality, termination."),
    dict(ref="C-012", area="Business structure and permits", status="needs_counsel", checked_on=CHECKED, sources=BRS + "\nCounty single business permit (county site)",
         workflows=["business_setup", "billing"],
         question="Which legal form should FLOWBIZ use, and which registrations and county permits are needed?",
         source_notes="BRS 'Entities registered' page, read 7 Dec 2026 by Claude: lists business name (not a legal entity; owner personally "
                      "responsible), private limited company (up to 50 members), public limited company, company limited by guarantee, LLP (separate "
                      "legal personality), limited partnership, foreign company and trust.",
         applicability="Choice of form is Derrick's decision with an accountant or lawyer. Nothing is chosen or submitted here."),
    dict(ref="C-013", area="Bookkeeping", status="needs_counsel", workflows=["billing"], sources="Accountant",
         question="What bookkeeping records and monthly routine does the accountant need from FLOWBIZ?"),
    dict(ref="C-014", area="Client-deployed AI agents: roles, liability and agreement", status="needs_counsel",
         workflows=["real_client_data", "live_ai_provider"], checked_on=CHECKED,
         sources="docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md",
         question="When FLOWBIZ builds and runs an agent for a client: who is data controller/processor, what the client agreement must say about permitted actions, errors, handoff, pause/disable, logs, incidents and liability, and whether any agent action (booking, messaging, lead storage) needs extra consent or notices."),
]
