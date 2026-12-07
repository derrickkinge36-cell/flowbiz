# FLOWBIZ capability and readiness matrix

Source: "FLOWBIZ Full Business Readiness" brief from Derrick, 7 Dec 2026 (his file `FLOWBIZ-Full-Business-Readiness-Claude-Brief.md`). It supersedes the Infrastructure Completion Plan. That plan's phases 0-6 were built first and are mapped below. History in docs/BUILD_LOG.md is kept as written.

Statuses: **BUILT** (code or document exists and tests pass on Linux), **PARTIAL**, **NOT BUILT**, **NEEDS DERRICK** (a founder decision), **NEEDS PROFESSIONAL REVIEW**. "Verified" always says where: Linux sandbox or Derrick's Windows PC. The first table records status at the start of the brief and is kept as written. Current Windows status is in the end-of-build table: run 2 (f431a54) and run 3 (3c39c7e, website release, 108 tests OK) both passed on Derrick's PC.

Re-baseline (7 Dec 2026, Linux sandbox): repo `derrickkinge36-cell/flowbiz` (private), branch main at 712a555, clean tree. Python 3.13 / Django 5.2.20 in the sandbox. `python manage.py test tests` -> 75 tests OK. `.env`, `data/`, `demo_data/`, `.venv/`, `*.sqlite3`, `exports/` are ignored. No tracked secrets or client files. Derrick's PC: Python 3.12 venv, .env present (value never read), data/flowbiz.sqlite3 plus one backup; code there is at Plan Phase 1 (cfd96f9) because later copies are blocked until the pending Remote Control card is answered.

| Brief phase | Requirement | Status at start | Where / what is left |
|---|---|---|---|
| A | Inspect, secrets by presence only | BUILT | db_status, gap matrix |
| A | Windows Python 3.12, checks, migrations, Founder perms, DB state | NOT VERIFIED | Needs Derrick to approve the Remote Control card |
| A | Backup + restore on a copy | BUILT (Linux) | backup_db, restore_db; Windows run pending |
| A | Temporary scripts -> committed tests | BUILT | tests/ (75) |
| A | Security review (auth, roles, scoping, approvals, audit, CSV, prompts, logging, secrets) | BUILT (Linux) | SECURITY_PRIVACY.md; key rotation step in README |
| A | Secret rotation note | BUILT | README "Rotate the secret key"; Derrick told to rotate (key found in .env.example) |
| B | Strategy pack: mission, positioning hypotheses, catalogue, alternatives, exclusions, problem statements | PARTIAL | strategy/product-brief.md; full playbook to add |
| B | Candidate ICP sheets + evidence requirements + discovery questions | NOT BUILT | to add (docs + app) |
| B | Registers with owner/status/source/date/confidence/rationale/next review | PARTIAL | docs registers exist; Decision/Risk models exist; compliance and experiments not in app |
| B | Discovery records (pain, workaround, urgency, frequency, buyer, budget, alternatives, objections, WTP) | BUILT | Lead + Interview fields |
| B | Founder weekly rhythm, role map, brand voice/claims guide | NOT BUILT | to add |
| B | Home screen with linked counts | BUILT | `/`; add pilot learning |
| C | Pack per service with all fields, DRAFT until approved | BUILT | services app; 5-level content status to add |
| C | Internal playbook documents per service | NOT BUILT | to add |
| C | Synthetic end-to-end walkthrough per service | BUILT | seed_service_demos, /demo/ |
| D | Acquisition templates, meeting prep, one-pagers, demo script, proposal, pilot brief doc, FAQ, case-study template, landing copy | NOT BUILT | Pilot brief model exists (Phase 6); rest to add |
| D | CRM stages, qualification, next actions, loss reasons, source attribution, suppression | PARTIAL | loss reason is free text; to add structured reasons |
| E | Lifecycle in one client workspace | PARTIAL | workspace exists; lifecycle stepper, support issues, offboarding to add |
| E | Incidents, pause, retention, export/deletion, SOP approvals | BUILT | governance app |
| F | Pricing worksheet, unit economics, capacity | NOT BUILT | to add (all inputs hypothetical) |
| F | Quote/invoice admin register | BUILT | BillingItem |
| F | Expense/cash-flow prep, accountant export | NOT BUILT | to add |
| F | Registration, eTIMS, bank/payment, monthly close checklists | NOT BUILT | to add, marked for professional review |
| G | Kenya readiness workspace with sources and statuses | PARTIAL | compliance register (doc only); app model and gates to add |
| H | Showcase on separate read-only DB | BUILT | /demo/, demo_reset; guided tour to add |
| H | Agents: preview, redaction, warning, review notes, QA, audit | BUILT | Phase 5; provenance display to add |
| H | Pilot kit | BUILT | PilotBrief, check-ins, reports, exit checklist |
| I | Launch book + in-app readiness view | NOT BUILT | to add |

The approval queue for Derrick is kept in docs/LAUNCH_BOOK.md (section "Open decisions").

## Status after the build (7 Dec 2026, end of session)

| Brief phase | Status | Notes |
|---|---|---|
| A Re-baseline and reliability | BUILT; VERIFIED on Linux and on Derrick's Windows PC | Windows run 2 (f431a54): 100 tests OK, backup, migrate, restore to copy, demo DB separation. Run 3 (3c39c7e): 108 tests OK, backup, migrate, route checks (restore not repeated; no restore code changed) |
| Website and founder guide (7 Dec request) | BUILT; VERIFIED on Linux and on Derrick's Windows PC; NOT PUBLISHED | Local preview only. All copy DRAFT; contacts, privacy notice, consent, legal name, bio and hosting await Derrick/counsel. Receivables hidden (C-008) |
| B Playbook and cockpit | BUILT (content DRAFT) | docs/playbook, /library/, registers in app, home links |
| C Productised services | BUILT (packs DRAFT / receivables NEEDS PROFESSIONAL REVIEW) | docs/services, five-level status |
| D Acquisition toolkit | BUILT (content DRAFT) | docs/sales, meeting prep, proposal draft, DRAFT templates |
| E Lifecycle and delivery | BUILT | lifecycle stepper, support issues, docs/delivery |
| F Commercial and admin | BUILT (NEEDS PROFESSIONAL REVIEW) | worksheet, expenses, checklists |
| G Kenya readiness | BUILT; every item open | /readiness/, gates enforced |
| H Showcase, agents, pilot kit | BUILT | guided tour, provenance, pilot kit |
| I Launch book and readiness view | BUILT (READY FOR DERRICK) | docs/LAUNCH_BOOK.md, /readiness/ |

Nothing is marked READY that Derrick has not approved or that has not been verified. The open decisions are listed in the Launch Book, section 12.
