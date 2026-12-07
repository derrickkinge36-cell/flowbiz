# FLOWBIZ founder operating guide

Status: READY FOR DERRICK
Written 7 Dec 2026 from the repository: Launch Book, service playbooks, sales toolkit, delivery and admin docs, and the app itself. Read it top to bottom once, then use it as a checklist.

## How to read this guide

Every instruction carries one of three labels:

- **[APP]** The app does this today. It is covered by the test suite (Linux, and Windows run 2 on 7 Dec 2026).
- **[DRAFT POLICY]** A working rule written for you. It has not been approved, so change it if it's wrong.
- **[NEEDS REVIEW]** Do not rely on it until a lawyer, an accountant or you have signed it off. The readiness item is named (C-001 to C-013, see `/readiness/`).

Two places in the app are referred to throughout:

- **Home** means the dashboard at `http://127.0.0.1:8000/` after you log in.
- **Admin** means "All records" (`/admin/`). Paths are written like **Admin > Crm > Leads**, using the exact section and list names shown on screen.

## 1. Services and their boundaries

| Service | What you sell | Hard boundary | Public status |
|---|---|---|---|
| WhatsApp enquiry follow-up | Map the enquiry journey, set a baseline, write a response library, set handoff and follow-up rules, run a pilot, report. | FLOWBIZ never operates the client's WhatsApp account or sends live messages. No bulk broadcasts. No regulated advice. | On the site as DRAFT |
| B2B leads and appointments | Research businesses against a client-approved profile, draft outreach, track replies and meetings. | No scraping, no bought lists, no guessed personal contacts. Every batch and message is approved by the client and sent by a person. | On the site as DRAFT |
| Google listing and reviews (bonus add-on) | Profile audit, corrections, review reply drafts, theme report. | No fake, bought, gated or incentivised reviews. No suppression of honest reviews. Ownership confirmed first. | On the site as DRAFT, marked add-on |
| Receivables admin support | Clerical only: organise invoice records and draft reminders for the client to approve and send. | No collection, demand letters, negotiation, funds, ledger edits or success fees. | **Hidden.** NEEDS PROFESSIONAL REVIEW (C-008) |

- **[APP]** Service packs live in **Admin > Services > Service packs**. The receivables pack cannot be approved while its status is "Needs professional review".
- **[APP]** On the public site, receivables returns "not found" until `website/content.py` sets `public: True` for it.
- **[DRAFT POLICY]** Do not change that flag until counsel has approved the scope in writing and C-008 is resolved with evidence.

## 2. Your role versus what the app and assistants do

| You (Derrick) | The app | Assistants (drafting tools) |
|---|---|---|
| Choose who to contact, and make every contact yourself | Stores leads, sources and evidence; scores qualification | May summarise public research you gave it |
| Approve proposals, pilot terms, packs, prices and public copy | Blocks approval while placeholders remain; hashes approved terms; any edit voids the approval | May draft messages, replies and reports |
| Send or publish every external message, then record it | Records approvals bound to exact content, channel and recipient | Never send, publish, approve or contact anyone |
| Decide continue/close with the client | Builds weekly and final reports from records | Output always lands as a draft for human review |
| Hold the relationship, complaints and anything sensitive | Keeps an audit trail of every change | No real client data until C-004 is cleared |

- **[APP]** Assistant tasks are in **Admin > Agents > Agent tasks**. The review options are approve, needs changes and reject. A note is required for needs changes and for reject.
- **[APP]** No AI provider is connected. Prompts are copy-and-paste only, and the copy box warns you before you copy anything that holds real or personal data.

## 3. The client journey at a glance

```
source -> research -> human contact -> discovery -> draft proposal / pilot -> approval
   -> onboarding -> baseline -> delivery -> weekly check-in and report -> continue or close -> offboarding
```

The next section walks through each step.

## 4. Step by step: where it happens, what you need

### 4.1 Source

- **Where [APP]:**
  1. **Admin > Crm > Sources**: add the source (title, URL, kind, date accessed, any use limits).
  2. **Admin > Crm > Organisations**: add the business.
- **Permitted sources [DRAFT POLICY]** (from `docs/sales/01_RESEARCH_CHECKLIST.md`):
  - warm introductions;
  - the business's own website, Google profile or official page;
  - directories whose terms allow this use;
  - official registers, for company facts only.
- **Needs [NEEDS REVIEW]:** C-003 (direct marketing) and C-005 (contact sourcing). Until counsel answers, prefer warm introductions.
- **Example (synthetic):** "Mfano Bakery (demo)", found via its own Instagram page, accessed 2 Dec 2026.

### 4.2 Research

- **Where [APP]:**
  - Record facts in **Admin > Crm > Evidences**, with kind = fact or hypothesis, each linked to a Source.
  - Then create the Lead in **Admin > Crm > Leads**, at stage "Identified" and then "Evidence reviewed".
- **Needs:**
  - at least two facts;
  - guesses marked as hypotheses;
  - a suppression check.
- **[APP]** The qualification score is computed from six fields. It is a prioritisation aid, not a forecast.

### 4.3 Human contact

- **Where [APP]:**
  1. Move the Lead to "Contact approved".
  2. You send the first message yourself, from your own account.
  3. Then set "Contacted by human" and record what you sent.
- **Templates [DRAFT POLICY]:** **Admin > Knowledge > Knowledge items**, the `sales-*` entries. Edit them before use.
- **Never:** automated sending, bulk messaging, or contacting a person who opted out.

### 4.4 Discovery

- **Where [APP]:**
  1. Open the Lead and use **Printable summary**.
  2. Then open `/leads/<id>/prep/` (Meeting prep) before the call.
  3. Log the conversation in **Admin > Crm > Interviews** the same day, with stage "Discovery".
- **Needs:** answers to the service's intake questions (see the service pack), and the problem in the client's own words.

### 4.5 Draft proposal or pilot

- **Where [APP]:**
  - Proposal: `/leads/<id>/proposal/` builds a draft from the pack. Every unknown shows as "TBD".
  - Pilot: **Admin > Services > Pilot briefs**, then add a brief (mode = real client).
- **Needs:** included and excluded work, data handling, channels, named approvers, and human contacts on both sides.

### 4.6 Approval

- **Where [APP]:** Pilot briefs have an approve action. It refuses while any field says "TBD - Derrick to decide". On approval it stores a hash of the terms, and any later edit voids the approval.
- **Process:**
  1. Set the Lead to "Proposal approved".
  2. You send the proposal yourself and set "Proposal sent by human".
  3. Record where the signed copy is kept in **Client agreement reference**.
- **Needs [NEEDS REVIEW]:** C-011 (client agreement and pilot terms) before the first real pilot.

### 4.7 Onboarding

- **Where [APP]:**
  1. **Admin > Clients > Clients** (the **Open** link goes to the client workspace).
  2. Work through the gates: Authorised, Scope confirmed, Data and access approved, Baseline agreed, Kickoff held, Ready for delivery.
- **[APP]** A real client cannot reach "Kickoff held" without an agreed real-client pilot brief.
- **[APP]** A pilot cannot start while blocking readiness items remain open for real client data (or receivables).
- **Records:**
  - **Admin > Clients > Scope versions**
  - **Admin > Clients > Data assets** (what, where, who, retention)
  - **Admin > Governance > Data requests** where needed

### 4.8 Baseline

- **Where [APP]:**
  - Define each measure first in **Admin > Reports > Metric definitions**, then record values in **Metric observations**.
  - For WhatsApp, also record anonymised rows in **Admin > Services > Enquiry samples** (period = baseline). Never include names, numbers or message text.
- **Needs:** an agreed definition for each measure, the date range, and the client's sign-off that the baseline is fair.

### 4.9 Delivery

- **Where [APP]:**
  - **Admin > Delivery > Projects** and **Tasks** hold the work queue.
  - **Admin > Core > Approval requests** holds every outgoing item.
  - Review queue: `/review/` from Home.
- **[APP]** An approval binds the exact content, channel, recipient and client. An edit needs a new approval. The status "Executed by human" is set only after a person has sent the item.

### 4.10 Weekly check-in and report

- **Where [APP]:**
  1. On the pilot brief, add a check-in (hours used, client feedback, issues).
  2. Run the report action to build a draft report (**Admin > Reports > Reports**).
  3. Read and edit the report.
  4. Send it yourself and mark it sent.
- **Needs:** hours against the workload cap, exceptions, and anything you could not measure (say so in the report).

### 4.11 Continue or close

- **Where [APP]:**
  1. Use the final report action on the pilot brief.
  2. Set the exit decision (continue / close).
- **[DRAFT POLICY]** A paid continuation needs a separate written agreement after the end-of-pilot review. It never rolls over automatically.

### 4.12 Offboarding

- **Where [APP]:** the pilot brief's exit checklist:
  - data returned;
  - retention recorded on each data asset;
  - access revoked;
  - final report shared by a human;
  - learning recorded.
- **Also read** `docs/delivery/04_OFFBOARDING_CHECKLIST.md`.
- **Retention queue:** `/retention/`.
- **Needs [NEEDS REVIEW]:** C-010 (records retention periods).

## 5. Records, approvals, evidence and client inputs by step

| Step | Record | Your approval | Evidence kept | Client gives |
|---|---|---|---|---|
| Source | Source, Organisation | none | URL and date accessed | nothing |
| Research | Evidence, Lead | Lead to "Contact approved" | 2+ facts | nothing |
| Contact | Lead stage, Interview | the message you send | what was sent, when | reply |
| Discovery | Interview | none | notes the same day | problem, current process |
| Proposal/pilot | Pilot brief | brief approval (hash) | proposal version | written agreement |
| Onboarding | Client, Scope version, Data assets | each gate | agreement reference | authority, access, data sample |
| Baseline | Metric definitions, observations | baseline agreed gate | date range, source | anonymised records |
| Delivery | Tasks, Approval requests | each outgoing item | approval and "executed by human" | approval of each item |
| Check-in | Pilot check-ins, Reports | each report before sending | hours, exceptions | feedback |
| Close | Exit fields, Decision | exit decision | final report | continue/close decision |
| Offboarding | Data assets, Retention | deletion or return | retention record | confirmation of return |

## 6. Controlling the one-month free pilot

A free pilot is an option you may offer. It is not a standing promise. The terms below are **placeholders for you to decide**. The app keeps them as "TBD - Derrick to decide" until you fill them in, and will not approve a real-client brief while any remain.

| Term | Your decision (fill in) | Control in the app |
|---|---|---|
| Who qualifies (eligibility) | TBD - Derrick to decide | `eligibility` field; approval refused while TBD |
| Scope (included / excluded) | Per client | `included_work`, `excluded_work` |
| Workload cap (hours or items per week) | TBD - Derrick to decide | `workload_cap`; check-ins record hours against it |
| Duration and dates | TBD (one month proposed, not approved) | `duration`, `start_date`, `end_date` |
| Free or paid | TBD | `price_status`; amount blank until you decide |
| Success measures | TBD - agree with each client | `success_measures`, using Metric definitions |
| Data handling | Per client | `data_handling`, Data assets, readiness gates |
| Review dates | Weekly check-in plus end-of-pilot review | `review_schedule`, check-ins |
| Response expectations | TBD - Derrick to decide | `response_expectations` |
| Exit and retention | TBD - Derrick to decide | `exit_and_retention`, exit checklist |

**[DRAFT POLICY] Stop rules worth deciding now:**
- Pause the pilot if the cap is exceeded two weeks running.
- Pause if the client stops approving drafts for a week.
- Pause if a complaint or data incident is open (**Admin > Governance > Incidents**).

## 7. Per service: delivery, QA, escalation, reporting, close

**WhatsApp enquiry follow-up**
- **Delivery:** journey map, then baseline (Enquiry samples), then response library (Knowledge items, approved by the client), then the client configures their own tools, then the pilot segment.
- **QA:** every library entry has a purpose, the exact text, the approver and a version. Run the QA checker on drafts.
- **Escalate** to the owner the same day: complaints, refunds, large orders, unusual requests. On an opt-out, confirm once and add to suppression.
- **Report** weekly: median first response, follow-up completion, qualified enquiries, orders where the records show them.
- **Close:** hand over the final library and rules, return the sample data, and record retention.

**B2B leads and appointments**
- **Delivery:** approved profile and exclusions, then research batches (Prospect accounts), then client batch approval, then drafts, then per-message approval, then a human sends.
- **QA:** facts vs inferences are labelled, sources are dated, and no personal contacts are guessed.
- **Escalate:** any complaint or "how did you get my details" goes to you at once. Suppress, and record it in Support issues.
- **Report** weekly with denominators: researched, approved, contacted, replied, meetings held.
- **Close:** hand over the tracker, delete prospect data per the agreed retention.

**Google listing and reviews (add-on)**
- **Delivery:** confirm ownership, then a dated audit (Listing audits), then corrections, then sort reviews (Review items), then reply drafts, then approval, then a human publishes.
- **QA:** no incentive wording, no personal data in replies, a calm tone with complaints.
- **Escalate:** reviews alleging harm, legal threats or staff misconduct go to the client owner the same day.
- **Report** monthly: items fixed, replies posted, urgent items escalated, themes.
- **Close:** confirm the client removes any delegated access you held.

**Receivables admin support (hidden)**
- Do not sell or deliver this service until C-008 is resolved.
- The demo exists only as a synthetic example, and it is now hidden from the public preview.

## 8. Check with the lawyer and the accountant first

**Lawyer (before any real client data or outreach):**
- [ ] C-001: ODPC registration. The ODPC note lists "direct marketing" as a mandatory sector regardless of size. Confirm whether FLOWBIZ must register, as controller or processor.
- [ ] C-002: lawful basis, processor terms and the privacy notice. The website needs this before any form goes live.
- [ ] C-003 and C-005: direct-marketing consent, opt-out wording, and permitted B2B contact sources.
- [ ] C-004: cross-border transfer, and any AI provider for real data.
- [ ] C-008: whether the receivables scope is lawful as clerical support, and the exact wording.
- [ ] C-010: retention periods.
- [ ] C-011: client agreement and pilot terms.
- [ ] Website: privacy notice, consent text beside the form, and the footer legal name.

**Accountant (before the first invoice):**
- [ ] C-009: eTIMS, VAT and invoice format.
- [ ] C-012: business structure and county permit.
- [ ] C-013: bookkeeping method. Also read `docs/admin/03_ETIMS_AND_ACCOUNTANT_QUESTIONS.md`.

To record an answer: go to **Admin > Governance > Compliance items**, open the item, and add the professional, the date and the evidence. Only a user with the approver permission (the Founder group) can mark it resolved.

## 9. Weekly founder routine

[DRAFT POLICY] Adapted from `docs/playbook/04_FOUNDER_WEEKLY_RHYTHM.md`.

- **Monday, pipeline (2-3 h):**
  - Clear overdue lead actions on Home.
  - Source 5-10 businesses from permitted sources.
  - Move researched leads forward or reject them with a reason.
- **Tuesday to Thursday, conversations:**
  - Meeting prep before each call.
  - Log interviews the same day.
  - Send your own follow-ups and record them.
  - Draft proposals and pilot briefs.
- **Wednesday, delivery (1-2 h):**
  - Review queue (`/review/`).
  - Client workspaces: blocked tasks and onboarding gaps.
  - Pilot check-ins.
- **Friday, reports and admin (2 h):**
  - Weekly reports: build, edit and send them yourself.
  - Billing (`/billing/`) and expenses with receipt references.
  - Risks and readiness items due.
  - Run `python manage.py backup_db` and copy the backup off the laptop.
- **Monthly:**
  - Monthly close (`docs/admin/04_MONTHLY_CLOSE.md`).
  - Retention queue.
  - Test a restore on a copy.
  - Review hypotheses with evidence.

## 10. Website: ready to publish, or not yet

The website runs only as a local preview (section 11). It is **not ready to publish**. Each item below must be ticked first.

| Item | Status 7 Dec 2026 | Where |
|---|---|---|
| Contact details (email, phone, WhatsApp or booking link) approved | NOT SET | `website/content.py` CONTACT |
| Enquiry form destination, security check, retention rule | NOT SET; form switched off, no submit code | CONTACT |
| Privacy notice and consent wording reviewed by counsel | NEEDS PROFESSIONAL REVIEW (C-002) | CONTACT |
| Business legal name and registration for the footer | NOT SET (C-012) | BRAND |
| Founder bio | NOT SET | ABOUT |
| All public copy moved to APPROVED by you | All DRAFT | `/site-content/` |
| Service availability: receivables stays hidden | HIDDEN until C-008 | SERVICES |
| Platform policy checks for WhatsApp and Google wording | UNREVIEWED (C-006, C-007) | readiness |
| Hosting: written cost, security and data plan approved | NOT APPROVED (D-008) | `docs/INTEGRATIONS_AND_DEPLOYMENT.md` |
| Analytics, chat widgets, mailing lists | None installed. Add only with separate approval. | n/a |

When every line is done, the remaining work is a separate, reviewed change: add a form submit handler, deploy, and set up a domain. None of that has been built.

## 11. How to preview the website

Use a separate PowerShell window so your normal app keeps the real database:

```
cd "C:\Users\derri\Documents\03 Projects\FLOWBIZ"
.venv\Scripts\activate
$env:FLOWBIZ_DEMO_MODE="true"
python manage.py demo_reset          # only if the demo database is empty or stale
python manage.py runserver 127.0.0.1:8001
```

Then open `http://127.0.0.1:8001/`.

- **[APP]** In this mode only the public pages and the synthetic demo answer, and only to read requests. Admin, login and all internal pages return "not found".
- To review content statuses, use your normal app at `http://127.0.0.1:8000/site-content/` (login required).
