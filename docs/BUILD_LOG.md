# Build log

Dates are Africa/Nairobi (EAT, UTC+3).

## Stage 0: Discovery (6 Dec 2026): COMPLETE

**Target:** inspect existing repo/environment before any edits; report and propose Stage 1.

**Findings**
- No FLOWBIZ project directory found on the linked device (checked names only under ~/Projects, ~/Documents, ~/Documents/03 Projects, ~/Documents/Codex, ~/Desktop). No folder access was requested or granted, so no file contents were read.
- Only GitHub repo accessible: derrickkinge36-cell/ai-front-desk (not FLOWBIZ; not opened).
- No README, AGENTS.md, manifest, tests or config exist for FLOWBIZ. Project is a blank start.
- Device: Windows x64. Home folder shows prior tooling (.supabase, .n8n, .vscode, node_modules). Installed runtimes (Python, Node, Git) NOT verified.
- Secrets: none found or inspected.

**Commands run:** directory name listings only. Nothing installed, no network services, no accounts, no paid calls.

**Checks:** none (no code).

## Stage 1: Foundation (7 Dec 2026): BUILT, MANUALLY VERIFIED WITH SYNTHETIC DATA

**Decision:** Derrick chose Django + SQLite, on his PC plus a private GitHub repo (D-001, D-002).

**Target:** record a discovery lead, move it through the pipeline, onboard a pilot, create service tasks, prepare and export a report, all offline.

**Built:** six Django apps (core, crm, clients, delivery, knowledge, reports); server-side state machines for leads, onboarding, tasks and approvals; payload-bound approval requests; append-only audit trail; role groups (Founder, Operator, Viewer); dashboard; formula-safe CSV export; weekly report drafts with actual/estimate/not measured labels; backup command with integrity check; four services with DRAFT workflow templates from the brief; synthetic demo loader.

**Environment used for checks:** Linux cloud sandbox, Python 3.13, Django 5.2.20, fresh SQLite. NOT yet run on Derrick's Windows PC.

**Commands run:**
```
python manage.py makemigrations ...   # initial migrations created
python manage.py check                # 0 issues
python manage.py migrate; setup_roles; seed_services; load_synthetic_demo --username derrick_demo
python manage.py shell < verify.py    # scripted manual checks, not committed (no test suite per brief)
python manage.py shell < web.py       # page loads and admin actions via Django test client
python manage.py backup_db            # integrity: ok
python manage.py weekly_report --out internal.md
python manage.py check --deploy       # 4 expected HTTPS warnings (local HTTP only)
```

**Results:** 29 of 29 scripted checks passed, covering: illegal pipeline jump refused; empty reason refused; qualifying without evidence refused; operator cannot approve proposal, onboarding gate or approval request; skipping onboarding gates refused; task blocked before data/access gate; authorise without agreement reference refused; tasks created from template; approval voided by edit after approval; voided and expired approvals cannot execute; executed approval cannot be re-executed; proposal marked sent only after recorded human execution; opt-out auto-suppresses; reports label NOT MEASURED; CSV neutralises formulas; audit events append-only. Web: dashboard redirects anonymous users to login; all main admin pages return 200; state-change form renders and refuses an illegal move; report download and CSV export work; operator gets 403 on audit add page.

**Fix during verification:** proposal_sent guard originally required a still-valid approval, which is impossible once execution is recorded. Changed to require an approval in executed_by_human state.

**Not verified:** Windows setup steps in README; real browser UI walk-through by a human; restore from backup.

**Open:** GitHub repo creation was refused by this session's GitHub access. Derrick to create `flowbiz` (private) or grant access.

## Stage 2: Pilot workflows (7 Dec 2026): BUILT, MANUALLY VERIFIED WITH SYNTHETIC DATA

**Target:** run synthetic examples end-to-end and verify exceptions and approval gates, without ledger writes or sending.

**Built:**
- `imports` app: CSV upload with preview, quarantine, dropped-column minimisation, size/row limits, no-overwrite commit, discard that clears staged data. Admin upload page and `import_csv` command.
- `receivables` app: clerical receivable items, reconciliation flags, ageing buckets, exception/escalation handling that pauses contact and revokes pending drafts, reminder drafts from approved templates only with deterministic prohibited-language QA and a field allowlist, human-send recording, client-says-paid vs client-verified, ageing/exception report (`receivables_report`).
- Approval actions for SOPs/message templates (versioned, approved content frozen, older versions retired) and for workflow templates.
- Review queue page (`/review/`) listing everything waiting for a human.
- Pilot readiness check on each client, plus docs/PILOT_CHECKLIST.md.
- Starter DRAFT SOPs and templates seeded (neutral receivables reminder, WhatsApp follow-up, human-send SOP, escalation SOP). None approved.
- Synthetic sample CSVs in `samples/`.
- New permissions in `setup_roles` (re-run it after updating).

**Commands run (Linux sandbox, Python 3.13, Django 5.2.20, fresh DB):**
```
python manage.py makemigrations   # delivery 0002, imports 0001, receivables 0001
python manage.py check            # 0 issues
python manage.py shell < verify.py   # Stage 1 regression: 29/29
python manage.py shell < web.py      # Stage 1 pages: all 200, illegal move blocked
python manage.py shell < verify2.py  # Stage 2: 53/53
python manage.py import_csv --kind contacts --file samples/SYNTHETIC_contacts.csv ...  # 2 valid, 1 quarantined
```

**Stage 2 checks covered:** import blocked before data gate; non-CSV, oversize and missing-column files refused; preview writes nothing; bad amount, formula cell and in-file duplicate invoices quarantined; ID-number column dropped and not stored; operator cannot commit imports; only valid rows written; no double commit; re-import never overwrites and flags conflicting amount; reconciliation routes conflict, missing contact and dispute to exceptions; drafting blocked for unapproved template, not-yet-due and exception items; operator can draft but not approve; threatening language and disallowed template fields rejected; approved templates frozen; send recorded only after approval and human execution; only approver can verify payment; escalation pauses and revokes the draft; report counts only client-verified payments; imported contacts start with permission UNKNOWN; discard clears data; re-import creates no duplicate contacts; template approvals approver-only; readiness flags missing items; new pages load; admin upload and escalate form work.

**Fixes during verification:** SOP approval failed when no owner was set; approver now becomes owner by default.

**Design choice to review:** when the same invoice number appears twice in one file, both rows are quarantined rather than guessing which is right.

**Not verified:** Windows run, real browser walk-through by a human, restore from backup.

## Stage 3: Bounded assistants (7 Dec 2026): BUILT, MANUALLY VERIFIED WITH SYNTHETIC DATA

**Target:** useful drafts on approved or synthetic input, with no prohibited execution. No real model.

**Built:** `agents` app with 10 roles and a task router; AgentTask state machine (human-only accept/reject); minimal context builder with redaction and prompt-injection flags; prompt templates per role (`agents/prompts/`); JSON result contract validator; deterministic Quality and Risk reviewer; manual and mock providers only, others refused; accepted outbound drafts become `requested` approval requests tagged with the role; accepted template/SOP drafts become agent-flagged knowledge drafts; admin actions (run, paste manual result, review, create approval request); assistant items in the review queue; new Founder permission `review_agent_task`.

**Commands run (Linux sandbox, Python 3.13, Django 5.2.20, fresh DB):**
```
python manage.py makemigrations agents   # agents 0001
python manage.py check                   # 0 issues
python manage.py shell < verify.py       # Stage 1 regression: 29/29
python manage.py shell < verify2.py      # Stage 2 regression: 53/53
python manage.py shell < verify3.py      # Stage 3: 40/40
```

**Stage 3 checks covered:** routing; unknown task types and providers refused; mock run reaches review; outbound draft requires approval flag; QA routes it to human review; prompt wraps records as data; operator cannot accept; QA-flagged accept needs a note; accepted draft becomes a requested approval that still cannot execute unapproved; forbidden record type blocks the task; manual mode waits for a pasted result; phone, email and debtor contact redacted; invalid JSON, unsourced facts, foreign IDs, unflagged send, wrong role, bad confidence, extra keys and disallowed draft kinds rejected; guarantee and percentage claims caught; injection text flagged and forces review; receivables summary cites records; internal summaries cannot become outbound approvals; agent drafts become flagged knowledge drafts; tasks cannot skip to accepted; audit populated; admin pages and forms work.

**Fix during verification:** strengthened the redaction check to use an item that has a contact (the first version could pass trivially).

**Known limits:** redaction is pattern-based and can miss unusual formats; injection detection is a keyword list, not a guarantee. Human review remains the control. The mock provider only has logic for receivables, CRM drafts and founder summaries.

**Not verified:** Windows run, human browser walk-through, restore from backup.

## Direction change (7 Dec 2026)

Derrick replaced "Stage 4: two paying pilots" with the FLOWBIZ Infrastructure Completion Plan: finish the core OS, service packs and a safe prospect showcase before prospecting. Phases 0 to 7 below follow that plan.

## Plan Phase 0: Re-baseline (7 Dec 2026): DONE

See docs/INFRASTRUCTURE_GAP_MATRIX.md. PC code matched GitHub main; PC is not a git checkout; live DB and one backup present; `.env.example` held a real-looking key (not printed) and was reset to the placeholder. No database or `.env` touched.

## Plan Phase 1: Reliability and Windows parity: IN PROGRESS

**Linux (cloud sandbox, Python 3.13.18, Django 5.2.20):**
- Committed test suite `tests/` (replaces the temporary scripts): approvals and audit, pipeline/onboarding/delivery gates, imports, receivables, agents, web/permissions, backup/restore. `python manage.py test tests` -> **40 tests, OK**.
- New `restore_db` (restore to a checked copy; replacing the active DB needs `--replace-active` plus typed RESTORE and takes a safety backup first) and `db_status` (read-only: path, integrity, pending migrations, counts, synthetic counts; prints no secrets).
- File-database exercise: migrate -> backup_db (integrity ok) -> restore_db to copy (integrity ok, counts match) -> db_status (0 unapplied).
- Quieter logs: expected 403s no longer print stack traces.
- README: upgrade steps, key rotation, restore, PowerShell troubleshooting.
- No new migrations in this phase.

**Windows (Derrick's PC):** pending, see next entry.

## Plan Phase 2: Complete the internal operating system (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:**
- Founder home (`/`): pipeline by stage (links to filtered lists), lead actions due, ageing, approvals, overdue and blocked tasks, onboarding, client reports due, exceptions, incidents, data requests, retention, overdue FLOWBIZ invoices, open decisions, SOP reviews, backup-age warning, paused-client banner.
- Client workspace (`/clients/<id>/`): readiness, scope, channels/approvers, data inventory, baseline/metrics, projects/tasks, exceptions/incidents/requests, approvals, receivables, reports, billing, client knowledge. Every query scoped to the one client; views are logged.
- Printable discovery summary (`/leads/<id>/summary/`) without contact details. Lead gains current workaround, frequency, objections.
- Billing admin: quote vs invoice, quote statuses, payment-status source/date, verifier, follow-up task; "verified paid" needs verifier and source; billing report (`/billing/`). No payments, ledger or tax logic.
- SOP governance: new "reviewed" status (not approval), sources, reviewed-by; version/change history page (`/knowledge/<key>/`).
- New `governance` app: Incident (received -> contained -> assessed -> decision -> action -> closed; misdelivery, wrong recipient, loss/theft, unauthorised access and client instruction auto-pause the client), DataRequest (received -> authority checked -> scoped -> approved -> action recorded -> closed, or refused; human-only; deletion is recorded, never performed by the app), Risk register model. Retention queue (`/retention/`) with no auto-delete.
- Paused clients block task start/approval/execution, imports, reminder drafts and recording any external action.
- `seed_registers` loads decision and risk registers from docs (missing refs only).

**Migrations (all additive):** crm 0002 (3 lead fields), knowledge 0002 (sources, reviewed_by, status choices), clients 0002 (billing fields), governance 0001.

**Linux:** `python manage.py test tests` -> **49 tests, OK**.
**Windows:** not yet run for this phase.

## Plan Phase 3: Service packs (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:**
- New `services` app. `ServicePack` for each of the four offers: summary, ideal fit, exclusions, intake questions, data fields, scope boundaries, workflow, human roles, QA checklist, escalations, deliverables, metric definitions (with denominators), sample timeline, client responsibilities, what we do not promise, open decisions. All created as **DRAFT**. Approval needs Derrick's permission and a written note; nothing approves automatically. Price and terms stay open.
- Service records: `EnquirySample` (WhatsApp baseline, no names or numbers), `ProspectAccount` (B2B research with source, fit evidence, inference notes; approving for outreach needs an approver; "sent" needs an executed human approval), `ListingAudit` (needs confirmed ownership), `ReviewItem` (urgent reviews cannot be answered from a draft; replies with incentives or "change your review" asks are refused; "published" needs an executed human approval).
- `seed_service_packs` (missing packs only, never approves) and `seed_service_demos --username <you>` (one fictional end-to-end run per service; skips if present). Every demo report opens with "SYNTHETIC EXAMPLE - NOT A CLIENT RESULT". Receivables ageing reports for synthetic clients carry the same banner. The receivables demo drafts a reminder approval request from the still-DRAFT template and says so.

**Migrations:** services 0001 (additive, new tables only).

**Linux:** `python manage.py test tests` -> **56 tests, OK** (7 new). File-DB exercise: migrate, setup_roles, seed_services, seed_service_packs, seed_service_demos on a fresh scratch DB; report banner confirmed.
**Windows:** not yet run for this phase.

## Plan Phase 4: Prospect showcase (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:**
- Demo mode (`FLOWBIZ_DEMO_MODE=true`): uses `demo_data/flowbiz-demo.sqlite3` (or `FLOWBIZ_DEMO_DATA_DIR`), never `data/flowbiz.sqlite3`. Settings refuse to start if the demo path resolves to the operational DB.
- `DemoModeMiddleware`: in demo mode only `/demo/` is reachable (admin, dashboard, review, billing etc. return 404, even for a logged-in user); only GET/HEAD allowed; `noindex` and `no-store` headers. Outside demo mode `/demo/` returns 404.
- Showcase pages: landing (`/demo/`) and one walkthrough per service: fit, workflow, onboarding gates, tasks, service records, approval gates, draft weekly report, what we do not promise. Persistent banner "Synthetic example, not a client result... Nothing is sent from this demo". Pack status shown as DRAFT. Email addresses masked. Price and terms not shown. Queries filter to synthetic records only.
- Accessibility: skip link (first Tab stop), landmarks, table headers and captions, visible focus ring, no JavaScript, responsive grid (no horizontal scroll at 390 px).
- `demo_reset`: refuses unless demo mode is on and the DB file ends in `-demo.sqlite3` and is not the operational DB; then migrate, flush, roles, services, packs, a no-login owner account, and the four service demos.

**Linux:** `python manage.py test tests` -> **61 tests, OK** (5 new). Manual: demo_reset refused outside demo mode; rebuilt scratch demo DB in demo mode; runserver in demo mode: /demo/ pages 200, /admin/ 404, POST 405; Playwright screenshots at 1200 px and 390 px reviewed; first Tab lands on "Skip to content".
**Windows:** not yet run for this phase.

## Plan Phase 5: Assistant workspace hardening (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** purpose field; context preview (records, types, highest data class, redactions, real-record count, flags); copy warning that escalates to STOP for real or personal/sensitive context; "needs changes" review outcome; notes required for reject and needs-changes; stronger injection checks (zero-width characters, whitespace tricks, `</records>` fence-breaking, new patterns); review queue now lists needs-changes tasks. Details in docs/AGENT_PERMISSIONS.md. Providers remain manual and mock only.

**Migrations:** agents 0002 (4 new fields, new state choice; additive).

**Linux:** `python manage.py test tests` -> **68 tests, OK** (7 new adversarial and review tests).
**Windows:** not yet run for this phase.

## Plan Phase 6: Pilot kit (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** `PilotBrief` (all brief fields; price, duration, eligibility, workload cap, success measures, response expectations and exit/retention default to "TBD - Derrick to decide"; price status TBD/proposed/approved, amount only for paid). States: draft -> approved by Derrick -> agreed with client -> running -> closed (or withdrawn). Terms hash: edits after approval return to draft; agreed terms are locked. Synthetic vs real mode must match the client. Real-client start gates (data access, retention dates, human contacts, counsel review; receivables needs counsel review done). Real clients cannot reach the onboarding kickoff gate without an agreed brief; pilot readiness shows this line. `PilotCheckIn` (weekly hours, feedback, issues). Weekly and end-of-pilot draft reports (`services/pilot.py`). Exit checklist gates closing. New permission `services.approve_pilot_terms` (Founder only). The WhatsApp demo now includes a synthetic pilot brief with placeholders and two check-ins.

**Behaviour change to note:** for real (non-synthetic) clients the kickoff gate now needs an agreed pilot brief.

**Migrations:** services 0002 (new tables only).

**Linux:** `python manage.py test tests` -> **75 tests, OK** (7 new).
**Windows:** not yet run for this phase.

## Full Business Readiness brief received (7 Dec 2026, 11:00 UTC)

Derrick's expanded brief supersedes the Infrastructure Completion Plan. Plan phases 0-6 above stay as built; docs/READINESS_MATRIX.md maps them to the brief's phases A-I. Work continues from commit 712a555. No work was discarded.

## Brief Phase B: Business playbook and registers (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:**
- docs/playbook/: strategy brief (mission, positioning hypotheses, catalogue, problem statements, alternatives, exclusions), candidate ICP sheets with evidence requirements, discovery interview guide, founder weekly rhythm, role map with delegation triggers, brand voice and claims guide. All DRAFT.
- Business library in the app (`/library/`): lists docs by section with their Status line; renders Markdown safely (all text escaped; path traversal refused; login required). Printable.
- Registers in the app: Decision and Risk gain source, confidence (and rationale for risks). New ComplianceItem (Kenya readiness: sources, checked date, source notes, applicability, evidence, status, named professional, deadline, affected workflows, next review) and Experiment (hypotheses; "supported" needs evidence). New SupportIssue (client questions and problems).
- `seed_registers` now also loads hypotheses (H-) and 13 readiness items. Three items record what the official BRS, ODPC and KRA pages said on 7 Dec 2026 (read by Claude; not legal conclusions). Notable: the ODPC guidance note lists "direct marketing" among sectors that must register regardless of size (C-001, needs counsel).
- Gate: a real-client pilot cannot start while any blocking readiness item for real client data (or receivables launch) is unresolved. Clearing an item needs a named professional and evidence.
- Lead: structured loss reason (required to mark lost) and a qualification signal count (0-6, not a forecast).

**Migrations:** crm 0003, knowledge 0003, governance 0002 (all additive).

**Linux:** `python manage.py test tests` -> **82 tests, OK**.
**Windows:** Remote Control session started 11:04 UTC for Plan Phase 1 checks on the PC's current code; results pending.

## Brief Phase C: Productised services (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** Service packs now use the brief's statuses: DRAFT, READY FOR DERRICK, NEEDS PROFESSIONAL REVIEW, APPROVED, RETIRED. The receivables pack starts at NEEDS PROFESSIONAL REVIEW and cannot be approved until a note records the professional review and it moves to READY FOR DERRICK. Admin action "Set review status" (note required); approval stays Derrick-only with a note. New proposal-scope paragraph per pack. Four internal playbooks in docs/services/ (generated by `python manage.py export_playbooks` from the pack content plus service-specific sections: WhatsApp journey/library/opt-outs/baseline; B2B ICP sheet, permitted sources, evidence standard, batch review; receivables authorised CSV, checks, exceptions, neutral reminder; Maps ownership, audit, themes, banned practices). Each links to its fictional demo walkthrough.

**Migrations:** services 0003 (status length, proposal_scope, review_note; data step moves an existing draft receivables pack to NEEDS PROFESSIONAL REVIEW and fills blank proposal scopes; approves nothing). Exercised on a scratch Phase-3 database after `backup_db`.

**Linux:** `python manage.py test tests` -> **83 tests, OK**.
**Windows:** not yet run for this phase.

## Windows verification run 1 (Derrick's PC, 7 Dec 2026, code at cfd96f9 = Plan Phase 1)

**Verified on Windows:** Python 3.12.10, Django 5.2.20. db_status: integrity ok, 0 unapplied migrations, DEBUG off, secret key configured. backup_db: ok (integrity ok). Migrate on a copy: nothing to apply; counts match. setup_roles: ok; Founder group has 0 members (Derrick's account is a superuser, so it already has every permission). `check`: no issues; `check --deploy`: only the 4 expected HTTPS warnings. Real database untouched.
**Failed on Windows:** tests 38/40. Two backup/restore tests errored with WinError 32 when deleting temp files: `with sqlite3.connect(...)` does not close connections, and Windows keeps the file locked. Restore-to-copy step not run (stop rule).
**Fix (Linux-verified, Windows re-run pending):** new core/sqlite_util.py (`opened`, `copy_db`) closes every connection; backup_db, restore_db, db_status and the test use it. New regression test checks every connection the restore path opens is closed and the files can be deleted.

## Brief Phase D: Client acquisition toolkit (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** docs/sales/: research checklist with permitted/forbidden sources and a DRAFT ICP scoring matrix; nine message templates (referral ask, intro request, first contact, published-channel first contact gated on C-003/C-005, single follow-up, discovery invitation, agenda, recap, close the loop); meeting prep guide; four one-page service sheets (generated with the playbooks; receivables marked not offered); 10-15 minute demo talk track; proposal template; one-month pilot brief template; objections/FAQ; case-study template requiring written permission and client-record evidence; landing page and capability profile copy with [APPROVE] placeholders (local only).
App: meeting prep brief per lead (`/leads/<id>/prep/`: sourced facts with links and access dates, inferences, unsourced-fact warning, conversations, questions, service intake, disqualifiers, objections). Proposal draft per lead (`/leads/<id>/proposal/`: from lead and pack; all terms and price "TBD - Derrick to decide"; professional-review banner; nothing sent). Five sales templates seeded as DRAFT knowledge items by `seed_services`.

**Migrations:** none.
**Linux:** `python manage.py test tests` -> **88 tests, OK**.
**Windows:** not yet run for this phase.

## Brief Phase E: Client lifecycle and delivery (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** Client workspace now opens with a nine-step lifecycle (accepted -> scope -> onboarding -> kickoff -> project/tasks -> weekly delivery -> reports -> stop/extend/paid -> close), each step done / current / to do with what is missing (clients/lifecycle.py). Workspace also shows pilot briefs (with open placeholders) and open support issues, with links to add either. Support issues need a resolution note to close. Two more DRAFT templates: end-of-pilot feedback request and referral request (only after a client-confirmed good outcome). docs/delivery/: lifecycle SOP with gates, incident playbook and data-request/retention playbook (both NEEDS PROFESSIONAL REVIEW), offboarding checklist matching the app's exit checklist.

**Migrations:** none (SupportIssue came with governance 0002).
**Linux:** `python manage.py test tests` -> **90 tests, OK**.
**Windows:** not yet run for this phase.

## Brief Phase F: Commercial and admin readiness (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** docs/admin/FLOWBIZ_pricing_and_capacity_worksheet.xlsx (Assumptions, Pricing, Scenarios; 71 formulas, all visible; money inputs start at 0; hours are labelled placeholders; tax/fee rate is a placeholder for the accountant; recalculated with LibreOffice: 0 errors; formulas spot-checked with test inputs, then the test copy was discarded). New Expense register (human-entered; refuses anything that looks like an account number; receipt reference; accountant question field; "checked by accountant"). Billing page gains a monthly admin prep section (quotes/invoices issued that month, expenses by category, missing receipts, links). CSV export for accountant uses the existing admin export action. Checklists (NEEDS PROFESSIONAL REVIEW): business registration (with what the BRS page lists, read 7 Dec 2026), eTIMS and accountant questions (with what the KRA eTIMS page says), monthly close, bank and payment setup. Nothing chooses a legal form, files, opens accounts or moves money.

**Migrations:** clients 0004 (Expense table; additive).
**Linux:** `python manage.py test tests` -> **93 tests, OK**.
**Windows:** not yet run for this phase.

## Brief Phase G: Kenya readiness workspace (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** `/readiness/` page: launch areas with computed statuses (READY, DRAFT, NEEDS DERRICK, NEEDS PROFESSIONAL REVIEW, BLOCKED; READY only for approved or verified things), Kenya workflow gates with open item refs, and every readiness item with status, checked date and linked sources. docs/readiness/01_KENYA_READINESS.md: how items move, which gates the app enforces, areas and starting sources, what the ODPC, KRA and BRS pages said on 7 Dec 2026 (read by Claude, not advice), and first questions for counsel. Home screen links to Launch readiness and the Business library.

**Migrations:** none.
**Linux:** `python manage.py test tests` -> **96 tests, OK**.
**Windows:** not yet run for this phase.

## Brief Phase H: Showcase tour and assistant provenance (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** Guided tour in the showcase (`/demo/tour/1/` to `/9/`): intake and discovery, scope and pilot brief (terms shown as TBD), onboarding gates, baseline, work queue, human approvals, weekly check-ins, weekly report, exit and decision, using the fictional WhatsApp client. Linked from the demo home. The demo seed now includes a synthetic pilot brief and two check-ins. Demo mode still exposes only `/demo/` (no admin, imports, exports, providers or writes). Assistant tasks in the admin now show provenance (each input record, synthetic or REAL, data class) and the task's audit trail, beside the context preview, copy warning and review notes from Plan Phase 5. Providers remain manual/mock only. The pilot kit from Plan Phase 6 covers the brief's pilot requirements; Phase B added the readiness-item gate on starting a real pilot.

**Checks:** Playwright screenshots of tour steps at 1200 px and 390 px reviewed (no horizontal scroll); step navigation spacing fixed after review.
**Migrations:** none.
**Linux:** `python manage.py test tests` -> **98 tests, OK**.
**Windows:** not yet run for this phase.

## Brief Phase I: Launch Book and readiness (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Built:** docs/LAUNCH_BOOK.md (business, offer boundaries, prospect-to-proposal path, lifecycle and gates, pricing, admin and professional review, backup/restore/upgrade/rollback, permission matrix, data flow, assistant policy, founder week, approval queue of 14 open decisions, risks, deliberately disabled features, verification, file map, release notes). README updated (status, setup adds seed_registers, everyday-use rows, disabled features, docs). Deployment plan template added (NOT APPROVED). Readiness matrix gains an end-of-build status table. Library renders Markdown links (library-internal .md and http(s) only; anything else shown as text). Only Founders can mark a readiness item cleared or not applicable (admin refuses Operators).

**Migrations:** none.
**Linux:** `python manage.py test tests` -> **100 tests, OK**.
**Windows:** pending: copy code to the PC, back up, migrate, run tests, restore to a copy.

## Windows verification run 2 (Derrick's PC, 7 Dec 2026, code f431a54): PASSED

Python 3.12.10, Django 5.2.20, PowerShell, existing .venv. Code obtained by cloning the private repo with Derrick's existing git sign-in to a temp folder and copying it in (excluding .git, .env, .env.example, data, demo_data, .venv; nothing deleted).
- db_status ok; `backup_db` -> data\backups\flowbiz-20261207-142302.sqlite3 (integrity ok).
- `migrate` applied all new migrations (through services 0003). setup_roles, seed_services, seed_registers (8 decisions, 10 risks, 4 hypotheses, 13 readiness items), seed_service_packs (4 packs; receivables NEEDS PROFESSIONAL REVIEW; none approved).
- `check`: no issues. `check --deploy`: only the 4 expected HTTPS warnings.
- `python manage.py test tests` -> **100 tests, OK** (162.9 s). The Windows file-lock fix is confirmed.
- `restore_db` to a copy: integrity ok, counts match backup=True; live database untouched.
- Demo mode in a separate process: uses demo_data\flowbiz-demo.sqlite3; all demo records synthetic. Normal mode afterwards: real DB intact, 0 unapplied migrations, user count unchanged.

## Website and founder guide (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Status reconciliation first.** Derrick's PC copy of this log still showed an earlier 38/40 Windows run and a pending restore check. That was out of date, not a new failure: the Windows run 2 entry above (100 tests OK, restore to a copy OK, on f431a54) was committed afterwards as doc-only commit cdfb776 and had not been copied to the PC. Verified status before this release: Windows run 2 PASSED.

**Built:**
- Public website in public preview mode (the existing isolated demo mode and demo database): home, services overview, WhatsApp, B2B and Maps/reviews (add-on) pages, how it works (7 steps), about/approach, demo and tour (restyled to match), FAQ, contact.
- All public copy, contact settings and launch blockers in `website/content.py`, each block with a DRAFT/READY FOR DERRICK/NEEDS PROFESSIONAL REVIEW/APPROVED/RETIRED status. DRAFT banner shows until everything is approved.
- Receivables kept as a hidden draft (NEEDS PROFESSIONAL REVIEW): not in navigation, public page and its demo page return 404.
- Contact form rendered switched off (disabled fieldset, no submit code, POST refused) with a "before launch" list. No contact details invented; all are None.
- Middleware: public paths only in public preview mode, GET/HEAD only, noindex, no-store, no-referrer and a Content-Security-Policy that blocks scripts, frames, outside assets and form posts. Public paths return 404 in normal mode.
- Internal `/site-content/` review page (login required), linked from the home screen as "Website content". Launch readiness gains "Public website (local preview)" and "Founder operating guide" rows.
- docs/guide/FOUNDER_OPERATING_GUIDE.md (READY FOR DERRICK): services and boundaries, role split, the full journey with app paths, records/approvals/evidence table, pilot controls left as Derrick placeholders, per-service delivery/QA/escalation/reporting/close, lawyer and accountant checklist, weekly routine, website ready/not-ready checklist, preview steps. Linked from the Launch Book and the library (new "Founder operating guide" section).
- Text wordmark, system fonts, no external assets. Keyboard skip link, visible focus, native details/summary for FAQ and the mobile menu, reduced-motion respected.

**Checks:** Playwright screenshots at 1280 px and 390 px (mobile menu open) reviewed; no console errors. Manual route check in public mode: public pages 200; `/services/receivables-admin/`, `/demo/receivables-admin/`, `/admin/`, `/site-content/`, `/library/` 404.
**Tests changed:** `tests/test_showcase.py` now expects the receivables demo page to be hidden and `/` to be the public home in public mode (tightened, not weakened). New `tests/test_website.py` (8 tests).
**Migrations:** none. Database untouched.
**Linux:** `python manage.py test tests` -> **108 tests, OK**.
**Windows:** run 3 PASSED (see next entry).

## Windows verification run 3 (Derrick's PC, 7 Dec 2026, code 3c39c7e): PASSED

Code: temp clone at %TEMP%\flowbiz-src moved to 3c39c7e, copied in with robocopy (34 files, 0 failed, nothing deleted; .env, .env.example, data, demo_data, .venv untouched). No git command run in the FLOWBIZ folder.
- `backup_db` -> data\backups\flowbiz-20261207-151614.sqlite3 (integrity ok).
- `migrate`: no migrations to apply. `check`: no issues.
- `python manage.py test tests` -> **108 tests, OK** (73.7 s).
- Public preview mode (port 8001, demo DB, demo_reset: 4 synthetic demos, all DRAFT): 200 for /, /services/, the three public service pages, /how-it-works/, /about/, /faq/, /contact/, /demo/, /demo/tour/. 404 for /services/receivables-admin/, /demo/receivables-admin/, /admin/, /site-content/.
- Normal mode (port 8002): / -> 302 to /admin/login/?next=/; /services/ -> 404.
- `db_status`: real database intact, integrity ok, 0 unapplied migrations, 1 user, DEBUG off, demo mode off.
- This entry and the readiness matrix update were committed after the run (doc-only, 4526fb2 and 62787b5). They reach the PC with the next code copy.

## Website and guide for the AI agents and workflows model (7 Dec 2026): BUILT, VERIFIED ON LINUX

**Why:** Derrick's spec of 7 Dec 2026 (12:43 UTC) changed the business model: FLOWBIZ designs, configures and implements AI agents and workflows for other businesses. The site and guide built earlier the same day described the previous human-run offer.

**Built:**
- Public site rewritten (`website/content.py`, all DRAFT): four products (WhatsApp AI Receptionist, B2B Lead Aggregation Workflows, Appointment Setter Agent, Google Listing Review System as bonus add-on), each with what it does, what's agreed per deployment, access needed, safeguards, what it won't do and what isn't promised; ten-step how-it-works; about; FAQ; contact (form still off, no contacts invented).
- The site explains that client authorisation and scope determine each deployed agent's actions, and that FLOWBIZ's internal assistants stay draft-only.
- New fictional demo scenes (`website/demo_scenes.py`, `/demo/<product>/`): receptionist handing over a custom request, leads merged from approved sources with freshness and review, an appointment held as a draft for a person without calendar access, and a neutral review request sent to everyone with a negative review escalated.
- Legacy: human-run follow-up and receivables listed as RETIRED in `website/content.py`; old per-service walkthroughs and guided tour hidden from the public preview (`LEGACY_SHOWCASE_PUBLIC = False`); old one-pagers and landing copy marked RETIRED; old templates, demo script, objections and generated playbooks marked LEGACY (export_playbooks now writes the note). Nothing deleted.
- Platform checks recorded with dates and URLs: docs/readiness/02_PRODUCT_PLATFORM_CHECKS.md (WhatsApp Business Solution Terms AI-provider clause, WhatsApp pricing changes, Google review policy, Business Profile API access, Google Calendar API pricing). New readiness item C-014 (client-deployed agents: roles, liability, agreement); C-006 and C-007 questions updated (new installs; existing databases keep their rows: seed uses get_or_create).
- Founder operating guide v2 (docs/guide/FOUNDER_OPERATING_GUIDE.md): products, role split, the 15-stage journey with app paths and stated gaps, inputs/approvals table, pilot template with Derrick placeholders, per-product delivery/QA/escalation/monitoring/incidents/reporting/change/close, synthetic testing method, lawyer and accountant questions, weekly routine, website checklist, outdated materials list.
- Launch Book sections 1, 2, 12, 13 and 18 updated; README updated; readiness demo row updated.

**Checks:** Playwright screenshots (1280 px and 390 px, no horizontal scroll) reviewed. Banned-claims test extended (no "answer anything", "24/7", guarantees, percentages, prices).
**Migrations:** none. Database untouched.
**Linux:** `python manage.py test tests` -> **111 tests, OK**.
**Windows:** run 4 PASSED (see next entry).

## Windows verification run 4 (Derrick's PC, 7 Dec 2026, code 6e15d77): PASSED

- Temp clone moved to 6e15d77; robocopy exit 3 (38 copied, 0 failed, nothing purged; .env, .env.example, data, demo_data, .venv excluded). No git command in the FLOWBIZ folder.
- `backup_db` -> data\backups\flowbiz-20261207-164035.sqlite3 (integrity ok).
- `migrate`: no migrations to apply. `check`: no issues.
- `python manage.py test tests` -> **111 tests, OK** (83.1 s).
- `restore_db` to a copy: data\restore-test\restored-20261207-164432.sqlite3, integrity ok, counts match, active database untouched.
- Public preview mode (demo DB rebuilt, 4 synthetic demos): 15 public routes 200 (home, products, 4 product pages, how it works, about, FAQ, contact, demo, 4 demo scenes). 404 for /services/receivables-admin/, /demo/receivables-admin/, /demo/tour/, /services/whatsapp-conversion/, /admin/, /site-content/.
- Normal mode: / -> 302 to /admin/login/?next=/; /services/ -> 404. (PowerShell 5.1 Invoke-WebRequest cannot stop at a redirect; checked with a raw HttpWebRequest.)
- `db_status`: integrity ok, 1 user, 0 unapplied migrations, DEBUG off, demo mode off.
- Not checked on Windows: a visual walk-through in a browser (screenshots were reviewed on Linux).
- This entry was committed after the run (doc-only); it reaches the PC with the next copy.

**Known gaps:** no agent runtime or integrations exist (by design until approved); internal service packs and proposal drafts still use legacy wording (decision 8 in the Launch Book); workflow assessments and synthetic test runs have no dedicated app record (guide gives workarounds).

## Next
Derrick reviews the website preview and the founder guide, fills in `website/content.py` items, and works through Launch Book section 12. Stage 4 (paying pilots) follows those decisions. Public hosting stays off until a written plan is approved.
