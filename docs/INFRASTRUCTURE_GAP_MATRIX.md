# Infrastructure gap matrix

Re-baselined 7 Dec 2026 against the actual checkout (GitHub main @ 0dbe41e) and Derrick's PC folder.

## Baseline facts

- **PC folder** `Documents\03 Projects\FLOWBIZ`: code files match GitHub main byte-for-byte by size and timestamp; no user code edits found. Has `.venv` (Python 3.12 bytecode present), `.env`, `data\flowbiz.sqlite3` (770 KB, real/working DB) and one backup `data\backups\flowbiz-20261207-131241.sqlite3`. **Not a git checkout** (no `.git`).
- **Secret hygiene:** `.env.example` on the PC contained a real-looking secret key (not the placeholder). Value was not printed. I restored the placeholder template. `.env` was not read or changed. Treat the current key as exposed: generate a fresh one before real client data (see README).
- **Repo hygiene:** `.env`, `*.sqlite3`, `data/`, `.venv/` are git-ignored; no secrets or databases tracked.
- **Earlier checks** (29 + 53 + 40) ran on Linux from temporary scripts that are not committed. Windows, human browser walk-through and restore: unverified.

## Matrix

| Capability | Evidence now | Gap | Phase | Owner | Approval dependency |
|---|---|---|---|---|---|
| Committed automated tests | None in repo (scripts were temporary) | Port to Django tests per safety boundary | 1 | Claude | None |
| Windows parity | PC has venv, DB, backup | Tests and migrate never run on Windows; README troubleshooting thin | 1 | Claude + Derrick's PC | Derrick approves the Remote Control run |
| Backup / restore | `backup_db` exists; one backup on PC | No restore command; restore never exercised | 1 | Claude | Overwriting active DB needs Derrick's typed confirmation |
| Secret key | Key exposed in `.env.example` and possibly chat | Fresh key needed | 1 | Derrick | Derrick generates it |
| Repeatable synthetic demo | `load_synthetic_demo` (skips if present) | Fine for ops DB; demo DB separation missing | 1, 4 | Claude | None |
| Founder home / work queue | Dashboard + review queue | No filtered links, pipeline-by-stage, reports due, pilot questions, backup reminder | 2 | Claude | None |
| Discovery and sales | Lead, Interview, Evidence, Contact | Objections, loss reason exists; no printable discovery summary; no draft pilot brief | 2, 6 | Claude | Price/terms stay placeholders |
| Client workspace | Admin pages + readiness | No single client page joining scope, data, projects, approvals, reports | 2 | Claude | None |
| Billing admin | BillingItem (basic) | Quote status, payment-status source/date, follow-up task, billing report | 2 | Claude | No processor/bank/tax logic |
| SOP governance | Versioned KnowledgeItem, approve action | No "reviewed" status, no change-history view, no decision/risk view | 2 | Claude | Derrick approves content |
| Incidents | None | Model, states, pause rules | 2 | Claude | Human decisions |
| Data requests / deletion | DataAsset retention fields | Request workflow, retention queue, no auto-delete | 2 | Claude | Human confirms every deletion |
| Service packs (4 offers) | Draft workflow templates + starter SOPs | Full packs: fit, intake, fields, QA, exceptions, deliverables, metrics, timeline, "not promised" | 3 | Claude | All stay DRAFT until Derrick approves |
| Prospect showcase | None | Separate demo DB, read-only views, guided walkthrough, landing page | 4 | Claude | Copy stays draft; no public hosting |
| Agent workspace | 10 roles, manual/mock, contract, QA | Context preview + copy warning, needs-changes review, adversarial tests | 5 | Claude | Provider stays unselected (D-005) |
| Pilot kit | PILOT_CHECKLIST.md, readiness check | Pilot brief record, weekly/end reports, exit checklist | 6 | Claude | Terms, price, eligibility are Derrick's |
| Release readiness | README, docs | Upgrade/rollback, playbooks, deployment draft, release notes | 7 | Claude | Deployment unapproved |
| Legal/compliance | Register with 12 open questions | Counsel review | Gate | Derrick | Kenyan counsel/accountant |
