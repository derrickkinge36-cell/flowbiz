# FLOWBIZ operating system

"better systems, better business"

Internal, local-first workspace for FLOWBIZ: discovery CRM, pipeline, client onboarding with gates, delivery tasks from versioned templates, SOPs and decisions, approvals, audit trail and weekly report drafts.

**Nothing in this app sends, publishes, charges or deploys.** It records work, enforces approval gates, and produces drafts. Derrick (or another authorised human) does every external action by hand and records it.

Founder and final decision-maker: Derrick.

## Status

Stages 1-3, the Infrastructure Completion Plan (phases 0-6) and the Full Business Readiness brief (phases A-I) are built and tested on Linux with synthetic data (7 Dec 2026). Windows: Plan Phase 1 checked on Derrick's PC; the later code still needs its Windows run. Start with the [Launch Book](docs/LAUNCH_BOOK.md); history in [docs/BUILD_LOG.md](docs/BUILD_LOG.md).

## Prerequisites (Windows)

- Python 3.12 or newer: https://www.python.org/downloads/ (tick "Add python.exe to PATH" during install)
- Git (optional, for backups to GitHub): https://git-scm.com/download/win

Check in PowerShell:

```powershell
python --version
```

## First-time setup (PowerShell, inside the FLOWBIZ folder)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"   # paste result as FLOWBIZ_SECRET_KEY in .env
python manage.py migrate
python manage.py setup_roles
python manage.py seed_services          # services, DRAFT workflows, starter DRAFT SOPs and templates
python manage.py seed_service_packs     # service packs for the four offers (DRAFT; never approves)
python manage.py seed_registers         # decisions, risks, hypotheses, Kenya readiness items (missing refs only)
python manage.py createsuperuser       # your own login; use a long password
```

Then in the admin (Users), add yourself to the **Founder** group so approval permissions are explicit.

Optional demo data (clearly marked `[SYNTHETIC]`):

```powershell
python manage.py load_synthetic_demo --username <your-username>
```

Use a separate data folder for demo data if you want to keep it apart from real records (set `FLOWBIZ_DATA_DIR` in `.env`).

## Run

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/ for the dashboard and http://127.0.0.1:8000/admin/ for records. It only listens on your own machine.

## Everyday use

| Job | Where |
|---|---|
| Add a prospect, contact, source, interview, evidence | Admin > Crm |
| Move a lead through the pipeline | Leads list > tick lead > action "Move pipeline stage" (reason required) |
| Onboard a client | Admin > Clients > Client; add scope version and data assets, then "Pass onboarding gate" |
| Start delivery | Admin > Delivery > Project (pick template) > action "Create tasks from template" |
| Approve an outbound message | Admin > Core > Approval requests > "Approve / reject / revoke / record human send" |
| Weekly report draft | `python manage.py weekly_report --out report.md` or `--client "<organisation name>"` |
| Export to CSV | Any list > tick rows > "Export selected to CSV (formula-safe)" |
| Everything waiting on you | http://127.0.0.1:8000/review/ |
| Client workspace | Home > a client, or Admin > Clients > "Open" |
| Incidents and data requests | Admin > Governance. Wrong-recipient, misdelivery, loss/theft, unauthorised access and client-instruction incidents pause the client automatically |
| Retention and billing | http://127.0.0.1:8000/retention/ and http://127.0.0.1:8000/billing/ |
| Import a CSV | Admin > Imports > "Upload CSV for preview", check rows, then "Commit VALID rows". Or `python manage.py import_csv --kind receivables --client "<name>" --file x.csv --username <you>` |
| Receivables | Admin > Receivables: Reconcile, Draft reminder for approval, Escalate and pause, Record sent / client says paid / verified |
| Receivables report | `python manage.py receivables_report --client "<name>" --out ageing.md` |
| Approve SOPs, message templates, workflows | Admin > Knowledge items or Workflow templates > tick > "Approve..." |
| Pilot readiness | Admin > Clients > open the client |
| Launch readiness (what is ready, draft, blocked) | http://127.0.0.1:8000/readiness/ |
| Business library (playbooks, templates, checklists) | http://127.0.0.1:8000/library/ |
| Meeting prep and proposal draft for a lead | Lead summary > "Meeting prep" / "Proposal draft" |
| Pilot brief, weekly check-ins, pilot reports | Admin > Services > Pilot briefs (actions build weekly or end-of-pilot draft reports) |
| Expenses for the accountant | Admin > Clients > Expenses; monthly summary on /billing/ |
| Kenya readiness items | Admin > Governance > Compliance items (clearing needs a named professional and evidence) |
| Pricing worksheet | docs/admin/FLOWBIZ_pricing_and_capacity_worksheet.xlsx |
| Assistant drafts | Admin > Agents > Agent tasks > Add (pick task type, input records as JSON, provider manual or mock) > action "Run". Manual: copy the prompt, paste the JSON result back with "Paste manual result". Then "Review assistant draft". |

Sample synthetic files to try the import: `samples/SYNTHETIC_receivables.csv` (has deliberate bad rows) and `samples/SYNTHETIC_contacts.csv`.

## Upgrading after new code arrives

Run these from the FLOWBIZ folder (the one containing `manage.py`), in PowerShell, with the venv active:

```powershell
python manage.py db_status            # read-only: which DB, integrity, pending migrations, counts
python manage.py backup_db            # always back up before migrating
python manage.py migrate
python manage.py setup_roles          # re-applies group permissions; does not touch users
python manage.py seed_services        # adds new draft templates; never approves or overwrites
python manage.py seed_registers       # loads decision and risk registers (missing refs only)
python manage.py seed_service_packs   # adds missing DRAFT service packs only
python manage.py seed_service_demos --username <you>   # optional: fictional demo run per service
python manage.py test tests           # committed test suite (uses a throwaway test database)
```

## Rotate the secret key

If the key was ever pasted into chat, email or `.env.example`, replace it before entering real client data:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Open `.env` in Notepad, replace the value after `FLOWBIZ_SECRET_KEY=`, save, restart the server. You will need to log in again. Keep `.env.example` as the placeholder `replace-me`.

## Data location

SQLite database at `data/flowbiz.sqlite3` (or `FLOWBIZ_DATA_DIR`). The `data/` folder is git-ignored and must never be committed.

## Backup and restore

```powershell
python manage.py backup_db                         # writes data/backups/flowbiz-YYYYMMDD-HHMMSS.sqlite3 and checks integrity
python manage.py backup_db --dest "D:\FLOWBIZ-backups"
```

Test a restore without touching your live data (writes a checked copy under `data/restore-test/`):

```powershell
python manage.py restore_db --backup data\backups\<file>.sqlite3
```

Real restore (only if the live database is damaged): stop the server, then run with `--replace-active`. It shows what it will replace, takes a safety backup of the current database, and only continues if you type `RESTORE`.

Keep at least one backup off the laptop (encrypted USB or approved cloud folder).

## Troubleshooting

- Run every command in **PowerShell**, from the FLOWBIZ folder that contains `manage.py`. Check with `dir manage.py`. Commands typed into Notepad or another folder will not work.
- The prompt should start with `(.venv)`. If not, run `.\.venv\Scripts\Activate.ps1` first.

- `FLOWBIZ_SECRET_KEY is not set`: create `.env` from `.env.example` and set the key.
- `python` not found: reinstall Python with "Add to PATH" ticked, or use `py` instead of `python`.
- PowerShell refuses to activate the venv: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- "Not allowed: X -> Y": the state machine refused an illegal move. The message lists allowed moves.

## Docs

- [Launch Book](docs/LAUNCH_BOOK.md) and [readiness matrix](docs/READINESS_MATRIX.md)
- Playbooks, sales toolkit, delivery, admin and Kenya readiness: docs/playbook, docs/services, docs/sales, docs/delivery, docs/admin, docs/readiness (also in the app at /library/)
- [Architecture, data model, state diagrams](docs/ARCHITECTURE.md)
- [Roles and agent permissions](docs/AGENT_PERMISSIONS.md)
- [Security and privacy](docs/SECURITY_PRIVACY.md)
- [Integrations and deployment](docs/INTEGRATIONS_AND_DEPLOYMENT.md)
- [Pilot readiness checklist](docs/PILOT_CHECKLIST.md)
- [Product brief](docs/strategy/product-brief.md) and [registers](docs/registers/)
- [Build log](docs/BUILD_LOG.md)

## Deliberately disabled

Any real AI provider (manual and mock only), any sending or publishing, any external integration or account connection, payments, eTIMS invoicing, public deployment. Approved wording, prices and pilot terms do not exist until Derrick approves them. See the Launch Book.

## Public website and showcase (public preview mode)

The public website (home, products, how it works, about, demo, FAQ, contact) for FLOWBIZ's AI agents and workflows, with fictional product demo scenes, runs in public preview mode. That mode uses its own database file (`demo_data\flowbiz-demo.sqlite3`) and refuses to touch your real database. There is no admin, no login and no operational page; only the public pages and `/demo/` answer, and only to GET requests. Outside this mode the public pages do not exist and `/` is your login-protected dashboard.

```powershell
$env:FLOWBIZ_DEMO_MODE = "true"
python manage.py demo_reset                     # wipes and reseeds the DEMO file only; refuses outside demo mode
python manage.py runserver 127.0.0.1:8001       # open http://127.0.0.1:8001/
Remove-Item Env:FLOWBIZ_DEMO_MODE               # back to normal mode in this window
```

Use a separate PowerShell window so your normal session keeps using the real database. Keep the preview on your own screen (127.0.0.1). It is not published and not for public hosting.

All website copy, contact details and their DRAFT/APPROVED status live in `website/content.py`. In the normal app, **Website content** on the home screen (`/site-content/`) lists every block's status and what must be filled before launch. The contact form is switched off and has no submit code. Legacy offers (human-run follow-up, receivables) and the old guided tour are retired from the public site. No analytics, scripts, fonts or embeds from other sites.

The founder operating guide is `docs/guide/FOUNDER_OPERATING_GUIDE.md` (also in the Business library).
