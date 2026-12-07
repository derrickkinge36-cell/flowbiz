# Decision register

| ID | Decision | Status | Owner | Date | Rationale | Affects | Review |
|---|---|---|---|---|---|---|---|
| D-001 | App stack | DECIDED: Django + SQLite, local-first, single user | Derrick | 7 Dec 2026 | Built-in auth, permissions, admin CRUD, reviewable migrations; least custom code | All stages | At Stage 2 |
| D-002 | Home for code and docs | DECIDED: Documents/03 Projects/FLOWBIZ on PC + private GitHub repo `flowbiz` | Derrick | 7 Dec 2026 | Local-first with off-laptop backup | All | |
| D-003 | Timezone handling | ASSUMED (reversible): store UTC, display Africa/Nairobi | Claude | 6 Dec 2026 | Per brief | Data model | Stage 1 end |
| D-004 | Sample data | ASSUMED (reversible): synthetic only, every record flagged `is_synthetic` | Claude | 6 Dec 2026 | Per brief; never fabricate local data | Data | |
| D-005 | AI provider | OPEN. Stage 3 built with manual/mock only; real provider refused in code | Derrick | 7 Dec 2026 | No client data to any model before approval of vendor, terms, retention, location, budget | Stage 3+ | Before first pilot |
| D-006 | First pilot service and niche | OPEN | Derrick | | Decide after discovery interviews | Stage 2 to 4 | |
| D-007 | Pilot pricing | OPEN; any price is a hypothesis until approved | Derrick | | | Sales | |
| D-008 | Public deployment | NOT APPROVED; local only | Derrick | 6 Dec 2026 | Per brief | Ops | |
