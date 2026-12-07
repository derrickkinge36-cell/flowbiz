# FLOWBIZ Launch Book

Status: READY FOR DERRICK
Version 1.0, 7 Dec 2026. The live, computed view of this book is `/readiness/` in the app. Everything here is launch preparation: it is not proof of demand, results or legal clearance.

**Start with the [Founder operating guide](guide/FOUNDER_OPERATING_GUIDE.md):** the day-to-day steps, app paths, pilot controls, professional-review checks, weekly routine and website launch checklist.

## 1. The business in one paragraph

FLOWBIZ ("better systems, better business") helps Kenyan small and medium businesses follow through on revenue and customer admin. It is a done-with-you service: FLOWBIZ maps the work, prepares drafts and keeps records; the client approves every external action and a human sends it. Derrick's job is sourcing prospects, holding conversations, making approvals and decisions. The system prepares the rest. Strategy: [playbook/01_STRATEGY.md](playbook/01_STRATEGY.md).

## 2. Offers and boundaries

| Service | Status | We do | We never do |
|---|---|---|---|
| WhatsApp Revenue Conversion | DRAFT | Journey map, response library, follow-up rules, baseline, weekly report | Send messages, run the account, auto-reply without oversight, bulk broadcasts |
| B2B Lead Generation | DRAFT | ICP, research from permitted sources, approved batches, drafts, reply and meeting tracking | Scrape, buy lists, guess private contacts, mass message, promise meetings |
| Receivables Follow-up | NEEDS PROFESSIONAL REVIEW (C-008) | Clerical only: stage, reconcile, ageing, exceptions, neutral drafts | Demand letters, threats, negotiation, funds, ledger changes, success fees |
| Google Maps and reviews (add-on) | DRAFT | Ownership check, audit, approved edits, review themes, reply drafts | Fake/bought/gated/incentivised reviews, suppressing reviews, ranking promises |

Playbooks: [services/](services/). One-pagers: [sales/](sales/) files starting 04_.

## 3. From prospect to proposal

1. Research from permitted sources: [sales/01_RESEARCH_CHECKLIST.md](sales/01_RESEARCH_CHECKLIST.md).
2. Reach out by hand using [sales/02_MESSAGE_TEMPLATES.md](sales/02_MESSAGE_TEMPLATES.md) (warm routes first while C-003/C-005 are open).
3. Before the meeting: lead summary > **Meeting prep** (facts with sources vs inferences).
4. Conversation: [playbook/03_INTERVIEW_GUIDE.md](playbook/03_INTERVIEW_GUIDE.md); log the Interview and Evidence the same day.
5. Demo if useful: [sales/05_DEMO_SCRIPT.md](sales/05_DEMO_SCRIPT.md) on the separate demo database (`/demo/` and `/demo/tour/`).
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
| 8 | Review and approve (or edit) service packs | One-pagers and proposals stay DRAFT | Admin > Service packs |
| 9 | Review and approve sales and client templates | Templates stay DRAFT | Admin > Knowledge items |
| 10 | Contact details, bio and claims on landing/profile copy | Nothing public until approved | sales/10 |
| 11 | AI provider (D-005) | Stays disabled until decided and C-004 answered | INTEGRATIONS_AND_DEPLOYMENT.md |
| 12 | Hosting (D-008) | Stays local | Deployment plan template |
| 13 | Rehearse the demo on your PC (demo database already built there) | Showcase marked NEEDS DERRICK until then | sales/05 |
| 14 | Off-laptop encrypted backup location | Backup marked ready only with recent backups | Section 7 |

## 13. Top risks

Unclear legal position on data processing and direct marketing (C-001, C-003, C-005); receivables treated as debt collection (C-008); untested demand (all hypotheses untested); one-person capacity (scenarios sheet); laptop loss (encryption and off-laptop backups); a manual prompt pasted into an outside AI tool with real data (warning in app). Register: Admin > Governance > Risks.

## 14. Deliberately disabled

Real AI providers; any sending, publishing or posting; account connections and integrations; payments and money movement; eTIMS invoicing and tax calculation; automatic deletion; public hosting; imports, exports and admin in demo mode; the website contact form (switched off, no submit code); analytics, chat widgets, mailing lists and third-party embeds on the website.

## 15. Verification (7 Dec 2026)

**Website release (7 Dec 2026, later):** Linux `python manage.py test tests` -> 108 tests, OK. Windows: see the Build Log entry for this release.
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

**Routes (public preview mode only):** `/` home, `/services/`, `/services/whatsapp-conversion/`, `/services/b2b-leads/`, `/services/maps-reviews/` (add-on), `/how-it-works/`, `/about/`, `/faq/`, `/contact/`, `/demo/` and `/demo/tour/`. Receivables (`/services/receivables-admin/` and its demo page) returns "not found" until C-008 clears. In normal mode these return "not found" and `/` is the login-protected dashboard. Internal review page: `/site-content/` (login required).

**Files:** `website/content.py` (every word of public copy, contact settings, launch blockers), `website/views.py`, `website/context.py`, `templates/website/`, `templates/showcase/` (now in the site style), `templates/workspace/site_content.html`, `core/middleware.py` (public paths, read-only, Content-Security-Policy blocking scripts, frames, outside assets and form posts), `tests/test_website.py`.

**Awaiting your approval:** all content blocks (DRAFT), contact details (none set), form destination, privacy notice and consent text (counsel, C-002), legal name (C-012), founder bio, platform wording (C-006, C-007), hosting plan (D-008). Checklist: guide section 10.

**Not implemented on purpose:** form submission, deployment, domain, analytics, any third-party service.
