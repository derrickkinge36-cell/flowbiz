# Integrations and deployment

Status: DRAFT

## Integrations

None. Every workflow runs manually: Derrick copies an approved draft, sends it from the client-approved tool, then records execution on the approval request.

Before any integration, write an options note covering purpose, current official docs and eligibility, cost, data sent and where it is stored, scopes, security, and the manual fallback. Candidates later: email/calendar, WhatsApp Business Platform, Google Business Profile, accounting, CRM, cloud storage, an LLM provider. Each needs Derrick's approval. Client-owned accounts preferred.

## AI model provider (not connected)

The assistant layer is provider-neutral (`agents/providers.py`). To add a real provider, first write an options note here covering: vendor and model, account owner, current official terms and data-use policy, data location and retention, whether inputs are used for training, cost per month at expected volume, which roles and record types it may receive, redaction rules, and the fallback (manual mode). Then Derrick approves it in the decision register (D-005). The provider must return the same JSON contract, and all validation, QA and human review stay in place.

## Deployment

Local only (D-008). Public deployment needs Derrick's explicit approval of a written plan covering: provider and region, domain and TLS, authentication, tested backup and restore, monitoring and logs, updates and rollback, cost, data terms, access owners, incident contact, retention and client notice.

## Deployment plan template (NOT APPROVED, D-008)

Fill this in only if Derrick wants hosting. Until he approves it in writing, the app stays on his laptop.

| Item | To decide |
|---|---|
| Purpose (who uses it from where) | |
| Host and region (data location, C-004) | |
| Domain and TLS | |
| Authentication (strong passwords, 2FA, who has accounts) | |
| Backups (where, encrypted, how often, restore tested) | |
| Logging and monitoring | |
| Updates and rollback | |
| Monthly cost | |
| Data terms with the host; retention | |
| Incident contact | |
| Client notice (where their data is) | |
| Settings to change | FLOWBIZ_DEBUG=false, HTTPS settings (the four `check --deploy` warnings), ALLOWED_HOSTS |

The showcase must never be deployed with operational data. If it is ever hosted, it runs in demo mode on its own server with only the demo database.
