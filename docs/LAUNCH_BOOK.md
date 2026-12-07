# FLOWBIZ Launch Book

Status: READY FOR DERRICK
Version 1.0, 7 Dec 2026. The live, computed view of this book is `/readiness/` in the app. Everything here is launch preparation: it is not proof of demand, results or legal clearance.

**Start with the [Founder operating guide](guide/FOUNDER_OPERATING_GUIDE.md):** the day-to-day steps, app paths, pilot controls, professional-review checks, weekly routine and website launch checklist.

## 1. The business in one paragraph

FLOWBIZ ("better systems, better business") designs, configures and implements AI agents and workflows for other businesses, starting in Kenya. A client's agent does only what that client has approved in writing (use case, knowledge, data, permitted actions, handoff, monitoring) and is tested on fictional data before it goes live. FLOWBIZ's own internal assistants stay draft-only: they never contact anyone, price, promise or publish. Derrick sources clients, runs discovery, scopes, builds, secures approvals, deploys with the client's authority, monitors, and supports or closes each engagement. Updated 7 Dec 2026; the previous human-run follow-up offer and receivables are retired. Day-to-day steps: [guide/FOUNDER_OPERATING_GUIDE.md](guide/FOUNDER_OPERATING_GUIDE.md). Earlier strategy notes (written for the previous offer): [playbook/01_STRATEGY.md](playbook/01_STRATEGY.md).

## 2. Products and boundaries

| Product | Status | Does | Never |
|---|---|---|---|
| WhatsApp AI Receptionist | DRAFT | Answers in-scope questions from approved knowledge, collects permitted details, hands over to a person | Go beyond approved knowledge, regulated advice, unapproved promises, bulk messaging, 24/7 claims without confirmed hosting and monitoring |
| B2B Lead Aggregation Workflows | DRAFT | Leads from approved sources into one searchable list; mapping, dedup, freshness, review | Scrape, use unapproved sources, buy lists, contact anyone unless authorised |
| Appointment Setter Agent | DRAFT | Captures requests, confirms details, checks availability where authorised, records only on calendar confirmation; otherwise drafts for a person | Say "booked" without confirmation, take payments |
| Google Listing Review System (bonus add-on) | DRAFT | Neutral review request to every customer on an agreed list, monitoring where access allows, reply drafts | Gating, incentives, fake or staff reviews, ranking promises |
| Legacy: human-run follow-up; receivables admin | RETIRED (receivables also C-008) | Not offered | n/a |

Platform rules and access checked 7 Dec 2026: [readiness/02_PRODUCT_PLATFORM_CHECKS.md](readiness/02_PRODUCT_PLATFORM_CHECKS.md). Outdated materials: guide section 12. The service packs, playbooks and one-pagers in the app and in [services/](services/) and [sales/](sales/) still describe the legacy offer and are marked LEGACY.

## 3. From prospect to proposal

The full 15-stage journey for the current model is in the founder guide, section 4. The steps below still apply for sourcing and proposals; materials marked LEGACY need rewording first.

1. Research from permitted sources: [sales/01_RESEARCH_CHECKLIST.md](sales/01_RESEARCH_CHECKLIST.md).
2. Reach out by hand using [sales/02_MESSAGE_TEMPLATES.md](sales/02_MESSAGE_TEMPLATES.md) (warm routes first while C-003/C-005 are open).
3. Before the meeting: lead summary > **Meeting prep** (facts with sources vs inferences).
4. Conversation: [playbook/03_INTERVIEW_GUIDE.md](playbook/03_INTERVIEW_GUIDE.md); log the Interview and Evidence the same day.
5. Demo if useful: [sales/05_DEMO_SCRIPT.md](sales/05_DEMO_SCRIPT.md) in public preview mode (`/demo/`, fictional product scenes; the script itself is LEGACY wording).
6. Proposal: lead summary > **Proposal draft** (all terms TBD until you decide), then the proposal approval request, your send, and the record.
7. Pilot brief: Admin > Services > Pilot briefs ([sales/07_PILOT_BRIEF_TEMPLATE.md](sales/07_PILOT_BRIEF_TEMPLATE.md)).
Objections: [sales/08_OBJECTIONS_FAQ.md](sales/08_OBJECTIONS_FAQ.md). Claims rules: [playbook/06_BRAND_VOICE_AND_CLAIMS.md](playbook/06_BRAND_VOICE_AND_CLAIMS.md).

## 4. Onboarding, delivery, offboarding

Nine-step lifecycle in each client workspace: [delivery/01_CLIENT_LIFECYCLE.md](delivery/01_CLIENT_LIFECYCLE.md). Incidents: [delivery/02_INCIDENT_PLAYBOOK.md](delivery/02_INCIDENT_PLAYBOOK.md). Data requests and retention: [delivery/03_DATA_REQUESTS_AND_RETENTION.md](delivery/03_DATA_REQUESTS_AND_RETENTION.md). Offboarding: [delivery/04_OFFBOARDING_CHECKLIST.md](delivery/04_OFFBOARDING_CHECKLIST.md).

Gates the app enforces for a real client: agreement recorded -> approved scope -> channels, approvers, data inventory with confirmed authority -> baseline -> agreed pilot brief before kickoff -> pilot start needs retention dates, named contacts, counsel review recorded and no open blocking readiness items -> closing needs the exit checklist.

## 5. Pricing assumptions

[admin/01_PRICING_WORKSHEET.md](admin/01_PRICING_WORKSHEET.md) and the worksheet file. All money inputs start at 0; outputs are floors for your decision, not offers (D-007).

## 6. Admin and professional review

Registration options: [admin/02_BUSINESS_REGISTRATION_CHECKLIST.md](admin/02_BUSINESS_REGISTRATION_CHECKLIST.md). eTIMS and accountant questions: [admin/03_ETIMS_AND_ACCOUNTANT_QUESTIONS.md](admin/03_ETIMS_AND_ACCOUNTANT_QUESTIONS.md). Monthly close: [admin/04_MONTHLY_CLOSE.md](admin/04_MONTHLY_CLOSE.md). Bank and payment setup: [admin/05_BANK_AND_PAYMENT_SETUP.md](admin/05_BANK_AND_PAYMENT_SETUP.md). Kenya readiness: [readiness/01_KENYA_READINESS.md](readiness/01_KENYA_READINESS.md).

## 7. Backup, restore, upgrade, rollback

```powershell
python manage.py backup_db                                   # writes data\backups\flowbiz-<time>.sqlite3 and checks integrity
python manage.py restore_db --backup data\backups\<file>     # restores to a COPY and compares counts; real DB untouched
python manage.py db_status                                   # read-only health check
```

Copy the latest backup off the laptop weekly (encrypted USB or an encrypted cloud folder you control). Test a restore on a copy each quarter.

**Upgrade:** `db_status` -> `backup_db` -> `migrate` -> `setup_roles` -> `seed_services` -> `seed_registers` -> `seed_service_packs` -> `test tests`. Seed commands only add missing drafts; they never approve or overwrite.
**Rollback:** stop the server, then `python manage.py restore_db --backup data\backups\<file taken before the upgrade> --replace-active` (type RESTORE; it takes a safety backup first), and put the previous code back.

## 8. Permission matrix

| Action | Founder (Derrick) | Operator | Viewer | Assistant roles |
|---|---|---|---|---|
| View records | yes | yes | yes | only role-allowed record types, redacted |
| Add/change records | yes | yes | no | no (drafts only) |
| Delete records | superuser only, deliberately | no | no | no |
| Approve messages, proposals, gates, templates, packs, pilot terms | yes | no | no | no |
| Record a human send / external action | yes | no | no | no |
| Draft receivables reminders | yes | yes (still needs approval) | no | draft text only |
| Accept/reject/return assistant output | yes | no | no | no |
| Decide incidents, data requests; clear readiness items | yes | no | no | no |
| Send, publish, pay, contact, deploy | a human outside the app | a human outside the app | no | never |

## 9. Data flow

```
Prospect sources (permitted) --> Derrick --> CRM records (source + date)
Client (written authority) --> CSV / notes --> import preview --> quarantine or commit --> client records
Records --> assistant context (minimum, redacted, data fenced) --> manual/mock provider --> validated draft --> human review
Draft --> approval request (exact text, recipient, channel, expiry) --> human sends outside the app --> records the send
Records --> weekly / pilot reports (draft) --> human edits and sends
Database --> backups (local, then encrypted off-laptop copy)
Demo database (fictional only) --> /demo/ showcase (read-only, separate file)
```

No data leaves the app automatically. Copying a manual-mode prompt into an outside tool is a disclosure: the app warns, and says STOP for real or personal data.

## 10. Assistant policy

Ten bounded roles, one role per task, manual or mock provider only. Each task records its purpose, shows a context preview, provenance, redactions and injection flags, and needs a human to accept, return or reject it. Assistants may research, organise, classify, draft and report. They may not send, publish, contact, approve, set prices or guarantees, change client or financial source records, handle money, connect accounts, spend or deploy. Details: [AGENT_PERMISSIONS.md](AGENT_PERMISSIONS.md).

## 11. Founder week

[playbook/04_FOUNDER_WEEKLY_RHYTHM.md](playbook/04_FOUNDER_WEEKLY_RHYTHM.md). Delegation triggers: [playbook/05_ROLE_MAP.md](playbook/05_ROLE_MAP.md).

## 12. Open decisions (approval queue for Derrick)

| # | Decision | Why it matters | Where |
|---|---|---|---|
| 1 | Rotate the secret key that appeared in `.env.example` | Before any real client data | README "Rotate the secret key" |
| 2 | Appoint counsel; take the first-meeting questions | Unblocks real client data, marketing, receivables | readiness/01_KENYA_READINESS.md |
| 3 | Appoint an accountant | eTIMS, tax, bookkeeping, legal form | admin/03 |
| 4 | Legal form and registration (C-012) | Contracts, bank, ODPC, tax | admin/02 |
| 5 | First service and niche (D-006) | Focus for sourcing | playbook/02 |
| 6 | Pricing (D-007) | Proposals stay TBD until then | pricing worksheet |
| 7 | Pilot eligibility, workload cap, duration, success criteria | Real pilot briefs cannot be approved until decided | Pilot briefs |
| 8 | Approve replacing the legacy service packs with the four products (needs re-seeding) | Proposal drafts and one-pagers still use legacy wording | Guide section 12 |
| 9 | Review and approve sales and client templates | Templates stay DRAFT | Admin > Knowledge items |
| 10 | Website copy, contact details, bio, which products to sell first | Nothing public until approved | `website/content.py`, `/site-content/`, guide section 11 |
| 11 | AI provider (D-005) | Stays disabled until decided and C-004 answered | INTEGRATIONS_AND_DEPLOYMENT.md |
| 12 | Hosting (D-008) | Stays local | Deployment plan template |
| 13 | Walk through the fictional product demo on your PC | Demo script is LEGACY wording | `/demo/` in preview mode |
| 14 | Off-laptop encrypted backup location | Backup marked ready only with recent backups | Section 7 |

## 13. Top risks

Unclear legal position on data processing and direct marketing (C-001, C-003, C-005); client agent errors, roles and liability (C-014); WhatsApp AI terms and fee changes (C-006); Google review policy and API access (C-007); untested demand (all hypotheses untested); one-person capacity (scenarios sheet); laptop loss (encryption and off-laptop backups); a manual prompt pasted into an outside AI tool with real data (warning in app). Register: Admin > Governance > Risks.

## 14. Deliberately disabled

Real AI providers; any sending, publishing or posting; account connections and integrations; payments and money movement; eTIMS invoicing and tax calculation; automatic deletion; public hosting; imports, exports and admin in demo mode; the website contact form (switched off, no submit code); analytics, chat widgets, mailing lists and third-party embeds on the website.

## 15. Verification (7 Dec 2026)

**AI agents website and guide release (6e15d77):** Linux 111 tests OK. Windows run 4 on Derrick's PC: backup, no migrations, 111 tests OK, restore to a copy OK, public and normal-mode route checks OK.
**Linux (cloud sandbox, Python 3.13, Django 5.2.20), readiness release:** `python manage.py test tests` -> 100 tests, OK. Manual checks: demo mode refuses the operational DB and admin; showcase and tour screenshots at desktop and phone width; pricing worksheet recalculated with 0 formula errors; migrations exercised on a scratch database after a backup.
**Windows (Derrick's PC, Python 3.12.10):** run 1 found a file-lock bug in backup/restore (fixed). Run 2 on this release (f431a54): backup, migrations, seeds, Django checks, 100 tests OK, restore to a copy with matching counts, and demo mode on its own database, all passed. Real database preserved.

## 16. File map

| Path | What |
|---|---|
| `manage.py`, `flowbiz/` | Django project, settings (reads `.env`), URLs |
| `core/` | Records base, audit, approvals, state machine helper, dashboard, review queue, library, readiness page, sales pages, management commands |
| `crm/`, `clients/`, `delivery/`, `knowledge/`, `reports/` | Pipeline, clients and billing/expenses, projects and tasks, SOPs/templates/decisions, metrics and reports |
| `imports/`, `receivables/` | CSV preview and quarantine; clerical receivables |
| `agents/` | Ten bounded assistant roles, context, QA, manual/mock providers |
| `governance/` | Incidents, data requests, risks, Kenya readiness items, hypotheses, support issues |
| `services/` | Service packs, service records, demo data, showcase, pilot kit |
| `website/` | Public website: `content.py` (all copy and contact details, with review status), views, context |
| `templates/` | Pages (workspace, website, showcase, admin extras) |
| `tests/` | Committed test suite |
| `docs/` | This book, founder guide (`guide/`), playbooks, sales, delivery, admin, readiness, registers, build log |
| `data/`, `demo_data/`, `.env`, `.venv/` | Local only, never committed |

## 17. Release notes (this release)

Plan phases 0-6 and readiness phases A-I: committed tests; backup/restore/status commands (Windows file-lock fix); founder home; client workspace with lifecycle; billing and expenses; SOP governance; incidents, data requests, retention; service packs with five-level status; prospect showcase with guided tour on a separate demo database; assistant hardening; pilot kit; business library; registers and Kenya readiness gates; meeting prep and proposal drafts; acquisition, delivery and admin documents; pricing worksheet; launch readiness page.

## 18. Public website (local preview, not published)

**Updated 7 Dec 2026 for the AI agents and workflows model.**

**Routes (public preview mode only):** `/` home, `/services/` products, `/services/whatsapp-ai-receptionist/`, `/services/b2b-lead-aggregation/`, `/services/appointment-setter/`, `/services/google-review-system/` (bonus add-on), `/how-it-works/` (10 steps), `/about/`, `/faq/`, `/contact/`, `/demo/` and `/demo/<product>/` (fictional scenes). Legacy pages (old services, receivables, the old guided tour) return "not found". In normal mode the public pages return "not found" and `/` is the login-protected dashboard. Internal review page: `/site-content/` (login required).

**Files:** `website/content.py` (all copy, contacts, product availability, legacy list, launch blockers, each with status), `website/demo_scenes.py` (fictional scenes), `website/views.py`, `website/context.py`, `templates/website/`, `templates/showcase/base.html`, `templates/workspace/site_content.html`, `core/middleware.py`, `tests/test_website.py`, `tests/test_showcase.py`.

**Local preview:** see the guide, section 11.

**Known limitations:** demo scenes are static fictional examples, not a running agent; no agent runtime, AI provider, WhatsApp, calendar or Google integration exists in this repository; the internal service packs and proposal drafts still use legacy wording.

**Awaiting approval:** all copy (DRAFT), contact details (none set), form destination and security, privacy notice and consent (C-002), legal name (C-012), founder bio, platform claims (C-006, C-007, C-014), hosting (D-008).

**Not implemented on purpose:** form submission, deployment, domain, analytics, integrations, any third-party service.
