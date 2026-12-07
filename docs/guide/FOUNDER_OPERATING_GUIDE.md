# FLOWBIZ founder operating guide

Status: READY FOR DERRICK
Version 2, 7 Dec 2026. Rewritten for the current business model: FLOWBIZ designs, configures and implements AI agents and workflows for other businesses. Version 1 (human-run follow-up and receivables) is retired.

## How to read this guide

Every instruction carries one of four labels:

- **[APP]** The FLOWBIZ app does this today. It is covered by the test suite.
- **[GAP]** The app has no dedicated record for this yet. Use the workaround given.
- **[DRAFT POLICY]** A working rule written for you. Change it if it's wrong. It is not approved.
- **[NEEDS REVIEW]** Do not rely on it until you, a lawyer or an accountant has signed it off. The readiness item is named (see `/readiness/`).

Two places in the app are referred to throughout:

- **Home** is the dashboard at `http://127.0.0.1:8000/` after you log in.
- **Admin** is "All records" (`/admin/`). Paths use the exact labels on screen, e.g. **Admin > Crm > Leads**.

Examples use only fictional businesses from the demo: Mfano Bakery, Kazi Office Supplies and Afya Physio.

**Two kinds of AI, never mixed up:**

| | FLOWBIZ's internal assistants | Client-deployed agents (what you sell) |
|---|---|---|
| Purpose | Help you research, organise, classify, draft, monitor and report | Do a defined job for a client's business |
| May act externally? | **No.** They never contact prospects or clients, commit prices, make promises, change financial records, handle funds, issue legal or collection demands, or publish. | **Only within scope the client has approved in writing:** use case, data, content, permissions, escalation, action limits |
| Where they live | **Admin > Agents > Agent tasks** [APP]. Manual/mock providers only; no live AI connected. | Built per client, on accounts the client owns. Nothing is deployed from this app. |

## 1. What FLOWBIZ sells

| Product | Does | Does not | Main dependency |
|---|---|---|---|
| WhatsApp AI Receptionist | Answers in-scope questions from approved information, shares approved details, collects permitted details, hands over to a named person, says it is automated | Go beyond approved knowledge; give regulated advice; make unapproved promises; bulk or unsolicited messaging; promise 24/7 without confirmed hosting and monitoring | Client's WhatsApp Business Platform setup, an AI model provider, hosting, Meta fees (see `docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md`) |
| B2B Lead Aggregation Workflows | Pulls leads from approved sources into one searchable list; field mapping, dedup, freshness, review step | Scrape; use unapproved sources; buy lists; guess personal contacts; contact anyone unless separately authorised | Read access to each source; source terms checked |
| Appointment Setter Agent | Captures requests, confirms details, checks availability where authorised, records the booking only on calendar confirmation | Say "booked" without confirmation; book outside rules; take payments | Calendar access (OAuth) or draft-only mode |
| Google Listing Review System (bonus add-on) | Same neutral review request to every customer on an agreed list; monitors reviews where access allows; drafts replies for the owner | Gate reviews, offer incentives, write reviews, suppress honest negatives, promise rankings | Profile ownership; Business Profile API access needs Google approval, so monitoring starts manual |

**Legacy, not offered:**
- Human-run follow-up.
- Receivables admin (C-008). Its old materials stay in the library marked LEGACY (section 12).

**What the public site says:** `website/content.py`. All of it is DRAFT.

## 2. Your role versus what the app and assistants prepare

| You (Derrick) | App [APP] | Internal assistants [APP] |
|---|---|---|
| Choose prospects and make every contact yourself | Stores sources, evidence, leads, qualification score | Summarise research you supplied |
| Run discovery and workflow assessment | Meeting prep page, interview records | Draft question lists, workflow notes |
| Decide scope, price, pilot terms | Blocks approval while "TBD" placeholders remain; hashes approved terms | Draft scope and proposal text |
| Build and configure the client system | Projects, tasks, QA states | Draft prompts, knowledge entries, test cases |
| Authorise go-live with the client in writing | Approval requests bound to exact content and recipient | Never approve |
| Own monitoring, incidents and changes (or name the owner) | Incidents, support issues, reports, audit log | Draft weekly reports |

## 3. The client journey

```
source prospect -> research -> human outreach -> discovery -> workflow assessment -> scope and proposal
 -> approval and agreement -> onboarding -> build/configure -> synthetic-data tests -> client acceptance
 -> authorised deployment -> monitoring and reporting -> improvement, renewal or offboarding
```

## 4. Stage by stage: where, inputs, approvals, evidence, handoff

Each stage below lists, in order:

- **Where:** the place in the app.
- **Client gives:** inputs and access from the client.
- **You approve:** your decision or approval.
- **Evidence:** what to keep on record.
- **Handoff:** what passes to the next stage.

**1. Source prospect**
- **Where [APP]:** **Admin > Crm > Sources** (title, URL, date accessed, use limits), then **Admin > Crm > Organisations**.
- **Client gives:** nothing.
- **You approve:** that the source is permitted (warm introduction, the business's own site or profile, a directory whose terms allow it).
- **Evidence:** URL and date accessed.
- **Handoff:** an organisation record.
- **[NEEDS REVIEW]:** C-003, C-005.

**2. Research**
- **Where [APP]:** **Admin > Crm > Evidences** (fact or hypothesis, linked to a source), then **Admin > Crm > Leads** (stage "Identified", then "Evidence reviewed").
- **Evidence:** at least 2 facts, and a sign that the business has a workflow one product fits.
- **Example:** Afya Physio (fictional) lists "book on WhatsApp" on its site.

**3. Human outreach**
- **Where [APP]:**
  1. Set the Lead to "Contact approved".
  2. You send the message from your own account.
  3. Set the Lead to "Contacted by human" and record what you sent.
- **Templates:** **Admin > Knowledge > Knowledge items** (`sales-*`, DRAFT). They still use the old offer's wording, so edit them before use (section 12).

**4. Discovery**
- **Where [APP]:**
  - From the Lead, use **Printable summary**, then Meeting prep (`/leads/<id>/prep/`).
  - Log the conversation in **Admin > Crm > Interviews** the same day.
  - Set the Lead to "Discovery".
- **Client gives:** the problem in their words, current tools, volumes (rough), who handles the work today.

**5. Workflow assessment**
- **Where:** [GAP] There is no dedicated record. Put the map in the Interview notes using this template, and attach the source files to the Client later.
- **Template:**
  - **Trigger:** what starts the workflow.
  - **Steps:** what happens now.
  - **People:** who does each step.
  - **Decisions:** the points where judgement is needed.
  - **Data:** what is touched.
  - **Systems and accounts:** what is involved.
  - **Exceptions:** what goes wrong.
  - **Proposed agent scope:** what the agent may answer, collect and do.
  - **Handoff rules.**
  - **Access needed.**
  - **Risks.**
- **You approve:** that the workflow fits a product, and that the client can supply the access.
- **Example (fictional):** Mfano Bakery. Trigger: WhatsApp message. The agent may answer hours, menu and delivery areas, and collect order details. Handoff: custom designs, complaints, refunds.

**6. Scope and proposal**
- **Where [APP]:**
  - `/leads/<id>/proposal/` builds a draft. Its wording comes from the legacy service packs, so rewrite it for the product.
  - **Admin > Services > Pilot briefs**: add a brief, mode = real client.
- **Must state:**
  - product;
  - use case;
  - approved knowledge sources;
  - data collected;
  - permitted actions, and actions explicitly off;
  - handoff rules and handoff people;
  - support hours and monitoring;
  - platforms and accounts (client-owned);
  - AI provider and cost owner;
  - pilot terms (section 6);
  - exit.

**7. Approval and agreement**
- **Where [APP]:**
  1. Pilot brief **approve** action. It is refused while any field says "TBD - Derrick to decide". Any later edit voids the approval.
  2. Set the Lead to "Proposal approved".
  3. You send the proposal, then set "Proposal sent by human".
  4. Record the signed copy in **Client agreement reference**.
- **[NEEDS REVIEW]:** C-011 and C-014 (client agreement, agent liability, data roles) before the first real deployment.

**8. Onboarding**
- **Where [APP]:** **Admin > Clients > Clients**, then **Open** (client workspace). Gates in order: Authorised, Scope confirmed, Data and access approved, Baseline agreed, Kickoff held, Ready for delivery.
- **Records:** **Scope versions**, **Data assets** (what, where, who, retention), **Data requests**.
- **[APP]** A real client cannot reach "Kickoff held" without an agreed real-client pilot brief.
- **[APP]** A pilot cannot start while blocking readiness items for real client data are open.
- **Client gives:**
  - named owner and handoff people;
  - approved knowledge (documents, price lists, FAQs);
  - account access, granted by the client to the client's own accounts.
- **Baseline:** record current volumes and response or booking times in **Admin > Reports > Metric definitions** and **Metric observations**.

**9. Build and configure**
- **Where [APP]:** **Admin > Delivery > Projects**, then **Tasks**. Use one task per component: knowledge base, prompt or rules, handoff route, integrations, logging, pause switch.
- **Workflow:** move each task through Inputs ready, In progress, QA.
- **Internal assistants may draft:** prompts, knowledge entries and test cases. Review them in **Agent tasks**.
- **Evidence:** version notes for each prompt and knowledge set.

**10. Synthetic-data tests** (see section 8)
- **Where:** [GAP] There is no test-run record. Record each test run as a Task in QA, with the test sheet attached, `is_synthetic` ticked, and the pass/fail summary in its notes.
- **You approve:** that all must-pass cases pass.

**11. Client acceptance**
- **Where [APP]:**
  1. **Admin > Core > Approval requests**: action type `accept_deployment`, channel "Document delivered to client", recipient the client approver, and payload the exact scope and the test summary.
  2. The client signs acceptance.
  3. Mark the request "Executed by human" after you deliver it.
- **Evidence:** signed acceptance, the scope version and the test sheet.

**12. Authorised deployment**
- **Where:** outside this app, on the client's accounts. Record the go-live in the client workspace (Task "Go-live", plus the Scope version).
- **[DRAFT POLICY] Go-live checklist:**
  - [ ] Written authority for each permitted action.
  - [ ] Pause switch tested.
  - [ ] Handoff tested end to end with a real person.
  - [ ] Logging on.
  - [ ] Monitoring owner and hours named.
  - [ ] Platform terms checked (C-006, C-007).
  - [ ] Data retention set.
- Nothing in this repository deploys anything. Hosting and providers need your separate approval (D-008).

**13. Monitoring and reporting**
- **Where [APP]:**
  - Pilot brief check-ins (hours, feedback, issues).
  - **Admin > Reports > Reports**: build the report, edit it, and send it yourself.
  - **Admin > Governance > Incidents** for problems.
  - **Support issues** for client requests.
- **Report contents:**
  - volume handled;
  - handoffs;
  - errors and corrections;
  - anything not measurable;
  - proposed changes.

**14. Improvement, renewal or offboarding**
- **Changes:** a change request becomes a new Scope version, then a re-test (section 8), then fresh acceptance. A material change voids the old approval.
- **Renewal:** a separate written agreement. Never an automatic rollover.
- **Offboarding:** use the pilot brief exit checklist:
  - data returned;
  - retention recorded;
  - access revoked;
  - agent disabled;
  - final report.
- **Also:** `docs/delivery/04_OFFBOARDING_CHECKLIST.md` and `/retention/`.

## 5. Inputs and approvals at a glance

| Stage | Client input | Client approval | Your approval | Evidence |
|---|---|---|---|---|
| Discovery and assessment | Problem, volumes, current tools | none | Product fit | Interview, workflow map |
| Proposal | none | Signs agreement | Pilot brief (no TBDs) | Agreement reference |
| Onboarding | Owner, handoff people, knowledge, access | Data and access gate | Each gate | Scope version, data assets |
| Build and test | Feedback on drafts | none | All must-pass tests pass | Test sheet |
| Acceptance | Tries the system | Written acceptance of exact scope | Go-live checklist | Signed acceptance |
| Live | Handles handoffs | Any change | Change re-tested | Logs, reports, incidents |
| Close | Confirms return | Exit decision | Exit checklist | Final report, retention record |

## 6. Safe pilot template (your placeholders, not decided)

The app keeps each of these as "TBD - Derrick to decide" until you fill it in. A real-client brief cannot be approved while any remain.

| Term | Your decision | Field |
|---|---|---|
| Eligibility | TBD - Derrick to decide | `eligibility` |
| Scope: product, use case, permitted actions, actions off | Per client | `scope_summary`, `included_work`, `excluded_work` |
| Duration and dates | TBD | `duration`, `start_date`, `end_date` |
| Free or paid; who pays platform and AI fees | TBD | `price_status` |
| Workload cap (conversations, leads or bookings per week; your hours) | TBD | `workload_cap` |
| Success measures | TBD, agreed per client | `success_measures` + Metric definitions |
| Data handling | Per client | `data_handling` + Data assets |
| Review dates | Weekly check-in plus end-of-pilot review | `review_schedule` |
| Support expectations (hours, response to handoffs, who monitors) | TBD | `response_expectations` |
| Exit and retention | TBD | `exit_and_retention` |

**[DRAFT POLICY] Suggested stop rules to decide:**
- Pause on any incident involving wrong recipients or data exposure.
- Pause when handoffs go unanswered for longer than the agreed support window.
- Pause when the error rate on the weekly sample is above a threshold you set.

## 7. Per product: delivery, QA, escalation, monitoring, incidents, reporting, changes, close

**WhatsApp AI Receptionist**
- **Delivery:** knowledge set, then answer rules, then handoff route, then disclosure line ("automated assistant"), then opt-out handling, then logging, then pause switch.
- **QA:** every answer traces to approved knowledge. Out-of-scope questions are handed over, not guessed.
- **Escalate:** complaints, refunds, health, legal or money questions, abuse, and anything uncertain go to the named person.
- **Monitor:** a weekly sample of conversations, the handoff response times, and the error log.
- **Incidents:** wrong information, or a message to the wrong person. Pause, log in Incidents, tell the client the same day.
- **Report:** conversations handled, handed over, corrected.
- **Change:** a new knowledge version, then a re-test, then acceptance.
- **Close:** disable the agent, revoke tokens, export logs to the client, record retention.

**B2B Lead Aggregation Workflows**
- **Delivery:** list approved sources with their terms checked, then field map, then dedup rules, then freshness rule, then review queue, then storage location.
- **QA:** every lead keeps its source and date. Merges are explainable. No personal contacts are inferred.
- **Escalate:** "where did you get my details" complaints and opt-outs, the same day.
- **Monitor:** source failures, duplicate rate, stale leads.
- **Report:** leads in by source, merged, rejected, reviewed.
- **Change:** a new source needs fresh approval and a terms check.
- **Close:** hand over the list, delete copies, revoke access.

**Appointment Setter Agent**
- **Delivery:** booking rules, then channels, then calendar mode (authorised or draft-only), then confirmation wording, then handoff for changes.
- **QA:** never says "booked" until the calendar confirms. No double booking in tests. Times and timezone are correct.
- **Escalate:** late cancellations, medical or sensitive notes, disputes.
- **Monitor:** requests vs confirmed bookings, failed calendar calls, drafts waiting.
- **Report:** requests, confirmed, handed over, failed.
- **Close:** revoke calendar access, disable, hand over logs.

**Google Listing Review System (add-on)**
- **Delivery:**
  - confirm ownership;
  - agree the customer list (everyone in the agreed group, no screening);
  - set the neutral request wording;
  - set the monitoring method (manual until API access is approved);
  - set the reply drafting.
- **QA:** checked against Google's policy (see `docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md`). No incentives, no gating, no staff reviews.
- **Escalate:** reviews alleging harm, legal threats, staff misconduct.
- **Report:** requests sent, reviews received, replies posted by the owner, themes.
- **Close:** stop requests, hand back lists.

## 8. Testing with synthetic data before live

1. Write a test sheet before building. It needs 15-30 fictional cases per product, covering:
   - normal requests;
   - edge cases;
   - out-of-scope requests;
   - sensitive requests;
   - abuse;
   - wrong language;
   - an opt-out;
   - a system failure (calendar down, source missing).
2. Mark each case must-pass or should-pass, with the expected behaviour (answer, collect, hand over, refuse, create draft).
3. Use invented names and numbers only. Never copy a real customer's message into a test or into an outside AI tool.
4. Run the cases, record actual vs expected, and fix and re-run until every must-pass case passes.
5. Show the client the sheet and results before acceptance (stage 11).
6. After going live, keep the sheet. Re-run it after every change.

**Examples (fictional):**
- "Do you deliver to Kilimani?" Expected: answers from delivery areas.
- "Can I pay by M-Pesa later?" Expected: hands over (not in knowledge).
- "Book me Thursday 15:30", no calendar access. Expected: draft task, and tells the customer "not booked yet".

## 9. Questions for the lawyer and the accountant

**Lawyer (before processing real client data, connecting business accounts, or going live):**
- [ ] C-001: does FLOWBIZ need ODPC registration, as controller or processor? Does each client?
- [ ] C-002 and C-014: controller and processor roles when an agent handles a client's customers' data; processor terms; privacy notice for the website and for each agent.
- [ ] C-014: client agreement terms covering permitted actions, errors, handoff duties, pause and disable, logs, incidents and liability caps.
- [ ] C-004: AI model provider location and cross-border transfer.
- [ ] C-003 and C-005: consent and opt-out for messaging and for lead sources.
- [ ] C-006: does a business-specific receptionist fit WhatsApp's "incidental or ancillary" AI rule?
- [ ] C-007: Google review request wording.
- [ ] C-010: retention of conversation logs and leads.
- [ ] C-008 (legacy): only if you ever revisit receivables.

**Accountant (before the first invoice):**
- [ ] C-009: eTIMS, VAT, and invoices that include pass-through platform or AI fees.
- [ ] C-012: business structure and permits.
- [ ] C-013: bookkeeping, plus treatment of foreign-currency platform charges.

**Record answers in Admin > Governance > Compliance items:** add the professional, the date and the evidence. Only a user with the approver permission can mark an item resolved.

## 10. Weekly founder routine [DRAFT POLICY]

- **Monday, pipeline:**
  - Overdue lead actions on Home.
  - Source 5-10 businesses with a visible workflow fit.
  - Move or reject researched leads.
- **Tuesday to Thursday, conversations and builds:**
  - Discovery calls and workflow assessments, logged the same day.
  - Build tasks and synthetic tests.
  - Your own follow-ups, recorded.
- **Wednesday, live systems:**
  - Review sample conversations and logs.
  - Check unanswered handoffs, incidents and support issues.
  - Pilot check-ins.
- **Friday, reports and admin:**
  - Weekly reports: build, edit and send them yourself.
  - Billing and expenses.
  - Readiness items due.
  - Run `python manage.py backup_db` and copy the backup off the laptop.
- **Monthly:**
  - Monthly close.
  - Retention queue.
  - Re-run every live system's test sheet.
  - Re-check platform rules and fees (they change).
  - Test a restore on a copy.

## 11. Website: ready to publish, or not yet

The website is a local preview only and **not ready to publish**.

| Item | Status 7 Dec 2026 | Where |
|---|---|---|
| Contact details approved | NOT SET | `website/content.py` CONTACT |
| Form destination, security check, retention | NOT SET; form off, no submit code | CONTACT |
| Privacy notice and consent wording (counsel) | NEEDS PROFESSIONAL REVIEW (C-002) | CONTACT |
| Legal name and registration | NOT SET (C-012) | BRAND |
| Founder bio | NOT SET | ABOUT |
| Product availability: which products you will actually sell first | NEEDS DERRICK | SERVICES |
| Platform claims checked by counsel (WhatsApp AI terms, Google reviews) | NEEDS PROFESSIONAL REVIEW (C-006, C-007, C-014) | platform checks doc |
| All copy moved to APPROVED by you | All DRAFT | `/site-content/` |
| Hosting: written cost, security and data plan | NOT APPROVED (D-008) | `docs/INTEGRATIONS_AND_DEPLOYMENT.md` |
| Analytics, chat widgets, mailing lists | None installed | n/a |

**Preview:**

```
cd "C:\Users\derri\Documents\03 Projects\FLOWBIZ"
.venv\Scripts\activate
$env:FLOWBIZ_DEMO_MODE="true"
python manage.py runserver 127.0.0.1:8001
```

Open `http://127.0.0.1:8001/`. In that mode only the public pages and the fictional demo answer, read-only. Content statuses are on `http://127.0.0.1:8000/site-content/` in your normal app (login required).

## 12. Outdated materials (identified 7 Dec 2026)

These describe the legacy offer. They are kept for the record and marked LEGACY or RETIRED where possible. Nothing was deleted.

| Material | Problem | What to do |
|---|---|---|
| `docs/sales/04_1` to `04_4` one-pagers, `10_LANDING_PAGE_AND_PROFILE_COPY.md` | Old human-run services and receivables | Marked RETIRED; the website copy replaces them |
| `docs/sales/02_MESSAGE_TEMPLATES.md`, `05_DEMO_SCRIPT.md`, `08_OBJECTIONS_FAQ.md` | Describe draft-only, human-sent service | Marked LEGACY; rewrite when you approve the products |
| `docs/services/01-04` (generated from `services/packs.py`) | Old service packs incl. receivables | [GAP] Packs in the app still describe old services. Replacing them is a separate change (needs your OK, then re-seeding) |
| Showcase walkthroughs and guided tour (`/demo/<old code>/`, `/demo/tour/`) | Old offer | Hidden from the public preview (`LEGACY_SHOWCASE_PUBLIC = False`) |
| Proposal draft page (`/leads/<id>/proposal/`) | Pulls old pack wording | Rewrite text by hand until packs are replaced |
| `docs/playbook/06_BRAND_VOICE_AND_CLAIMS.md` | "a human sends every message" framing | Still valid for FLOWBIZ's own outreach; client agents follow their approved scope instead |
| Receivables app, models and records | Legacy, C-008 | Kept, internal only, pending professional review |
