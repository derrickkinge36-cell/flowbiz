# Roles and agent permissions

## Human roles (created by `setup_roles`)

| Role | Can | Cannot |
|---|---|---|
| Founder | View, add, change all records. Approve contact, proposals, onboarding gates, review gates, SOPs, approval requests. Record human execution. | Delete through the Founder group (use a superuser deliberately). Edit or delete audit events. |
| Operator | View, add, change records and prepare drafts. | Any approval. Delete. Change audit trail. |
| Viewer | Read only. | Everything else. |

Superuser exists for setup and emergencies only.

## Agents (Stage 3, not built yet)

Agents will run as a separate restricted role, closer to Operator minus most write access:
- Read only the records a task needs.
- Create drafts (approval requests in `requested`, knowledge items with `drafted_by_agent`, report drafts).
- Optionally move their own task status with an audit trail.
- Never approve, send, publish, change client or financial source records, set price/scope/guarantees, connect accounts, spend money or deploy.

Every agent result will carry: task ID, role, timestamp, input record IDs, sources, facts, assumptions, recommendation, confidence, missing info, risk flags, proposed actions, approval required. No model provider is selected. Manual/mock mode is the default until Derrick approves a provider, data terms and budget (D-005).
