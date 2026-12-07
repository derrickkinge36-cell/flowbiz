# Integrations and deployment

## Integrations

None. Every workflow runs manually: Derrick copies an approved draft, sends it from the client-approved tool, then records execution on the approval request.

Before any integration, write an options note covering purpose, current official docs and eligibility, cost, data sent and where it is stored, scopes, security, and the manual fallback. Candidates later: email/calendar, WhatsApp Business Platform, Google Business Profile, accounting, CRM, cloud storage, an LLM provider. Each needs Derrick's approval. Client-owned accounts preferred.

## AI model provider (not connected)

The assistant layer is provider-neutral (`agents/providers.py`). To add a real provider, first write an options note here covering: vendor and model, account owner, current official terms and data-use policy, data location and retention, whether inputs are used for training, cost per month at expected volume, which roles and record types it may receive, redaction rules, and the fallback (manual mode). Then Derrick approves it in the decision register (D-005). The provider must return the same JSON contract, and all validation, QA and human review stay in place.

## Deployment

Local only (D-008). Public deployment needs Derrick's explicit approval of a written plan covering: provider and region, domain and TLS, authentication, tested backup and restore, monitoring and logs, updates and rollback, cost, data terms, access owners, incident contact, retention and client notice.
