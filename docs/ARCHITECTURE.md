# Architecture and data model

## Shape

One Django project, one SQLite file, one user's laptop. The Django admin is the main UI, plus a dashboard at `/`. No external calls.

```
Browser (127.0.0.1) -> Django (auth, permissions, CSRF) -> model methods (state machines, gates) -> SQLite
                                                       \-> AuditEvent (append-only)
Management commands: setup_roles, seed_services, load_synthetic_demo, weekly_report, backup_db, restore_db, db_status, seed_registers, seed_service_packs, seed_service_demos, demo_reset
```

Rules live in model methods, not the UI, so every path (admin, shell, future API) goes through the same checks. `core/workflow.py::transition()` is the single gate for state changes: it checks the allowed map, runs a guard, requires a reason, saves, and writes an audit event.

## Apps and records

| App | Records |
|---|---|
| core | BaseRecord (UUID, timestamps, created_by, data_class, is_synthetic), AuditEvent, ApprovalRequest |
| crm | Organisation, Contact (permission, suppression), Source, Interview, Evidence (fact / hypothesis / recommendation), Lead, PipelineEvent |
| clients | Client (onboarding record and gates), ScopeVersion, DataAsset (inventory, purpose, authority, retention), BillingItem (not a ledger) |
| delivery | Service, WorkflowTemplate, TemplateStep, Project, Task, WorkException |
| knowledge | KnowledgeItem (global SOP / template / client knowledge, versioned), Decision |
| reports | MetricDefinition, MetricObservation (actual / estimate / not measured), Report |
| imports | ImportBatch, StagedRow (CSV preview and quarantine) |
| receivables | ReceivableItem (clerical copy of client records, not a ledger) |
| agents | AgentTask, role registry, router, result contract, context builder, QA reviewer, manual/mock providers |
| services | ServicePack (DRAFT / READY FOR DERRICK / NEEDS PROFESSIONAL REVIEW / APPROVED / RETIRED), EnquirySample, ProspectAccount (outreach gates), ListingAudit (ownership required), ReviewItem (no incentives, urgent escalates), PilotBrief (placeholder terms, gates, exit checklist), PilotCheckIn |
| governance (additions) | ComplianceItem (Kenya readiness; gates real pilots), Experiment (hypotheses), SupportIssue |
| clients (additions) | Expense (human-entered, no account numbers) |

Times are stored in UTC and shown in Africa/Nairobi. Every record has a data class (public, internal, confidential, personal, sensitive). Contacts are always personal.

## State machines (enforced server-side)

### Lead
```
identified -> researched -> qualified -> contact_approved -> contacted_by_human -> conversation
  -> discovery -> proposal_draft -> proposal_approved -> proposal_sent_by_human -> won | lost
Any open stage -> on_hold or lost/rejected. rejected/lost -> identified (reopen).
```
Guards: qualify needs a source or evidence. contact_approved needs approver permission and a contact with recorded permission who is not suppressed. proposal_approved needs approver permission. proposal_sent_by_human needs an approval request that a human has recorded as executed.

### Onboarding
```
started -> authorised -> scope_confirmed -> data_access_approved -> baseline_agreed -> kickoff -> ready
```
One step at a time (backward one step allowed). Approver only. Gates: agreement reference, approved scope version, approved channels + named approvers + every data asset with confirmed authority, recorded baseline (or explicit "not measured"). Delivery tasks cannot start until `data_access_approved`.

### Delivery task
```
queued -> inputs_incomplete | ready -> in_progress -> qa -> review -> approved_for_human_execution
  -> executed_by_human -> reported -> closed
paused and exception reachable from working states.
```
Review gate needs approver permission. Steps flagged as external actions need a valid approval request, and cannot be marked executed until the approval records human execution.

### Approval request
```
requested -> approved | rejected | expired
approved -> revoked | expired | executed_by_human
```
Bound to action type, exact payload, recipient, channel, client, scope note and expiry via a SHA-256 hash. Any edit to a bound field after approval sends it back to `requested`. Expired requests cannot be approved or executed. Rejecting or revoking needs a reason.

### CSV import
```
upload -> preview (rows valid or quarantined, unknown columns dropped) -> committed | discarded
```
Limits: .csv only, 2 MB, 5,000 rows. Quarantine reasons: missing required value, bad number/date/email, formula-like cell, duplicate invoice in the same file. Commit needs approver permission, writes valid rows only, and never overwrites existing records. A re-imported invoice with a different amount is flagged `conflicting_amount`, not changed. Discarding clears staged data. Receivables imports are blocked until the client passes the data/access gate.

### Receivable item
```
staged -> reconciled_ok | exception
reconciled_ok -> reminder_drafted -> sent_by_human -> client_says_paid -> verified_paid_by_client -> closed
any working state -> paused (escalation)
```
Reconcile only adds flags. Blocking flags: missing due date, missing contact, non-positive amount, conflicting amount, client says paid/disputed/unclear. A reminder can only be drafted for a reconciled, overdue item with no escalation, from an approved receivables template, and it must pass the prohibited-language check (no legal threats, CRB, penalties, final demands and so on). Templates may only use: debtor_name, invoice_ref, amount, currency, due_date, business_name. Escalation (dispute, hardship, wrong or deceased recipient, legal representation, complaint, threat, mismatch, opt-out, sensitive) pauses the item and revokes any pending draft. Verified payment needs approver permission and is the only payment the report counts.

### SOPs, templates, workflow templates
```
draft -> approved -> retired (when a newer version is approved)
```
Approver only. Approved content is frozen; changes create a new draft version.

### Assistant task
```
queued -> running -> draft_ready -> review -> accepted | rejected -> archived
running -> needs_information (result failed contract) | blocked (context refused)
```
Data flow: human creates task -> router picks role -> context builder loads allowed records, redacts contact data, flags injection -> prompt -> provider (manual or mock) -> contract validation -> QA review -> human review -> optional approval request or knowledge draft. See docs/AGENT_PERMISSIONS.md.

### Planned
Incident/deletion: received -> contained -> assessed -> human decision -> action recorded -> closed.

## Migrations

Plain files under `*/migrations/`. Review before applying. Always run `backup_db` before `migrate` on real data.
