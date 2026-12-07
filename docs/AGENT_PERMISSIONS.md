# Roles and agent permissions

## Human roles (created by `setup_roles`)

| Role | Can | Cannot |
|---|---|---|
| Founder | View, add, change all records. Approve contact, proposals, onboarding gates, review gates, SOPs, approval requests. Record human execution. | Delete through the Founder group (use a superuser deliberately). Edit or delete audit events. |
| Operator | View, add, change records and prepare drafts. | Any approval. Delete. Change audit trail. |
| Viewer | Read only. | Everything else. |

Superuser exists for setup and emergencies only.

## Assistants (Stage 3, built 7 Dec 2026)

Assistants are not user accounts and have no permissions of their own. An assistant task is a record that a human creates and runs. Code in `agents/` enforces the limits.

**Roles** (`agents/roles.py`): Founder Operations, Market Research and Discovery, CRM and Sales Preparation, Client Onboarding, WhatsApp Conversion, B2B Prospect Research, Receivables Operations, Maps and Reputation, Quality and Risk Reviewer, Reporting. Each role has a fixed list of record types it may read and draft kinds it may produce. A simple router maps a task type to exactly one role. Assistants never call each other.

**Providers** (`agents/providers.py`):
- `manual`: the app builds the prompt; a human produces the result and pastes the JSON back.
- `mock`: deterministic offline output for synthetic testing.
- Any other provider is refused. No AI vendor is connected (D-005).

**Warning on manual mode:** pasting a prompt into any outside AI tool sends that data to the vendor. Until you approve a provider, its terms and data handling, only do that with synthetic data. Real client data stays in the app.

**What the code enforces:**
- Context holds only the records given to the task, of types the role may read. Sensitive records (receivables) are readable only by the Receivables and Reporting roles.
- Emails, phone numbers, ID-like numbers and contact/permission fields are redacted before the prompt is built.
- Record text is wrapped in `<records>` tags and described as data. Instruction-like text ("ignore previous instructions", "send this to", "approve automatically") is flagged and forces human review.
- Results must match the contract: task_id, role, timestamp, input_record_ids, sources, facts (each with a source), assumptions, recommendation, confidence (low/medium/high, defined), missing_info, risk_flags, proposed_actions, approval_required, and optional draft/draft_kind. Unknown keys, foreign record IDs, unsourced facts, wrong role, disallowed draft kinds and external actions (send, publish, pay, contact and so on) without `requires_human_approval` are rejected.
- Quality and Risk review (deterministic) checks for guarantees, percentage-uplift claims, legal or compliance claims, threats, pretending to be human, fake or incentivised reviews, personal contact data in output, missing sources, overconfidence, and any action needing approval. The result is `pass` or `needs_human_review`. It cannot approve anything.
- States: queued, running, draft_ready, needs_information, blocked, review, accepted, rejected, archived. Only a human with `review_agent_task` (Founder group) can accept or reject. Accepting a QA-flagged result requires a written note.
- An accepted outbound draft can become an approval request in `requested` state, tagged with the role. It still needs its own approval and a human send. Accepted template or SOP drafts become knowledge drafts flagged `drafted_by_agent`, which still need approval.
- Every step is in the audit trail.

## Hardening (Plan Phase 5, 7 Dec 2026)

- Every assistant task records a **purpose** (required in the admin form) and, once run, a **context preview**: record count and types, highest data class, number of redacted fields, number of real (non-synthetic) records, and injection flags.
- **Copy warning** above the manual-mode prompt. If the context holds real records or personal/sensitive data, it says STOP: do not paste into an outside AI tool unless Derrick approved that tool, the client's consent covers it and the data class allows it.
- **Review outcomes:** accept, needs changes, reject. All three are human-only (`agents.review_agent_task`). Needs changes and reject require a note. Accepting a QA-flagged result requires a note. Needs changes returns the task to the queue for rework.
- **Injection defences:** zero-width characters stripped and whitespace collapsed before matching; data cannot contain a `</records>` tag (it is replaced), so it cannot close the data fence; extra patterns for "new instructions:", "do not tell Derrick", "without approval", "mark it as paid/approved"; raw and scrubbed text are both checked.
- **Redaction** tested against Kenyan phone formats (+254, 07xx, 01xx, with spaces or dashes), plus-addressed emails and 7-8 digit ID numbers. Redaction is pattern-based and can miss things, which is why the copy warning exists.
