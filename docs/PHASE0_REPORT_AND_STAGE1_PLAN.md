# Phase 0 report and Stage 1 plan

6 Dec 2026. Prepared for Derrick.

## 1. What exists

Nothing for FLOWBIZ yet. I looked (folder names only, no contents) in Projects, Documents, Documents/03 Projects, Documents/Codex and Desktop on your Windows PC. No FLOWBIZ folder, repo, README, AGENTS.md, code, tests or config. Your one GitHub repo (ai-front-desk) is a separate project and I did not open it. I did not install anything, call any service or read any secrets.

Unverified: whether Python, Node and Git are installed on your PC. That matters for the stack.

## 2. What is missing

Everything in Stage 1: a home folder, an app, a data model, access control, audit trail, CSV import/export, SOP and template store, reporting.

## 3. Risks and constraints

- Single device, single founder. Backups and exports matter from day one.
- Receivables work may be regulated in Kenya. Keep it clerical until counsel says otherwise.
- Kenya Data Protection Act obligations apply as soon as real client or prospect data is stored. Use synthetic data until C-001 and C-002 are answered.
- Overbuilding risk. The brief favours manual-first; the plan below keeps the app small.

See docs/registers/risks.md and compliance-questions.md.

## 4. Stack options

| Option | Tradeoff |
|---|---|
| **A. Django + SQLite (recommended)** | Built-in login, roles, permissions and an admin screen give working CRUD for every record type in days. Migrations are plain reviewable files. Needs Python 3.12+ on your PC. |
| B. TypeScript (Next.js or similar) + SQLite | Matches tooling you may already have (Node). More code to write for auth, admin screens and permissions, so slower to reach Stage 1. |
| C. Spreadsheet / Notion workspace first | Fastest start, zero code. Weak on approval enforcement, audit trail and access control, which the brief requires. Good stopgap, poor foundation. |

Recommendation: A. It is the smallest maintainable thing that can enforce approval state machines and audit server-side. Single user, runs on your laptop, no hosting cost, SQLite file is easy to back up.

## 5. Stage 1 plan (Foundation)

**Target:** a local app where you can record a discovery lead, move it through the pipeline, onboard a pilot client, create service tasks, and prepare and export a report, with no external APIs.

**Files (Option A):**
- `README.md`, `.gitignore`, `.env.example`, `requirements.txt`, `manage.py`
- `flowbiz/settings.py` (UTC storage, Africa/Nairobi display, secure defaults, secrets from env)
- `core/` users and roles, audit events, approval requests (state machine)
- `crm/` organisations, contacts, consent and suppression, sources and evidence, interviews, leads, pipeline events
- `clients/` clients, onboarding with gates, scope versions
- `delivery/` projects, tasks, checklists, workflow templates
- `knowledge/` SOPs, templates, decisions (versioned, draft/approved)
- `reports/` metric definitions, observations, weekly report draft, CSV export with formula-injection protection
- `fixtures/synthetic_demo.json` (every record flagged synthetic)
- `docs/` data model, state diagrams, agent permissions, security and privacy, build log

**Acceptance criteria:**
1. Create an organisation, contact and lead with source, date and confidence.
2. Move the lead through stages; illegal jumps are refused server-side; each move logs actor, time, reason.
3. Convert to a client; onboarding blocks work until gates (authorised, scope confirmed, data/access approved) are passed.
4. Create a project and tasks from a service template.
5. Produce a weekly report draft from recorded data, with "not measured" labels, and export to CSV safely.
6. Approval requests bind to exact payload and expire; an edit invalidates approval.
7. All of the above works offline with synthetic data.

**Verification:** you said not to add tests unless asked. I will run manual checks against the criteria above and log them. If you want automated tests for the state machines and approval gates, say so; I recommend them for those two pieces only.

## 6. Decisions for you now

1. Stack (A, B or C).
2. Where the code lives: a new folder on your PC (e.g. Documents/03 Projects/FLOWBIZ) and/or a new private GitHub repo.

Everything else (pilot service, niche, pricing, approvers, AI provider, hosting) can wait until discovery.

## 7. Reversible defaults I have assumed

UTC storage with Nairobi display; synthetic data only; no AI provider (manual/mock mode); local only, no deployment; single user (you) with roles ready for collaborators later.
