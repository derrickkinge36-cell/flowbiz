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

## Next: Stage 2 (pilot workflows), proposed
Templates refined per service with QA checklists and escalations; CSV import with schema validation, size limit, quarantine and preview; receivables staging and exception report (no ledger writes); draft review queue; SOP/template approval flow; pilot readiness checklist.
