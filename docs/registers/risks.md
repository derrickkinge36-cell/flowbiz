# Risk register

Likelihood and impact: L / M / H. Owner Derrick unless stated.

| ID | Risk | L | I | Mitigation | Status |
|---|---|---|---|---|---|
| R-001 | Receivables work is treated as regulated debt collection in Kenya | M | H | Keep MVP clerical only; no demands, negotiation, fund handling, success fees; qualified Kenyan legal review before selling (C-008) | Open |
| R-002 | Processing personal data without lawful basis or registration under the Kenya Data Protection Act 2019 | M | H | Record purpose/authority per client before processing; counsel review (C-001, C-002) | Open |
| R-003 | Agent sends or publishes without approval | L | H | No send capability in MVP; approval bound to exact payload, recipient, channel, expiry | Designed |
| R-004 | Unsolicited outreach breaches direct marketing rules or platform terms | M | H | Human-only sending; suppression list; verify rules before outreach (C-003, C-005) | Open |
| R-005 | WhatsApp or Google policy violation through client work (spam, fake reviews, review gating) | M | H | Hard exclusions in SOPs and QA checklist; check current policy (C-006, C-007) | Open |
| R-006 | Overbuilding before demand is proven | H | M | Stage gates; manual-first; automation only after pilot evidence | Open |
| R-007 | Client data leak from a laptop (loss, theft, malware) | M | H | Disk encryption, OS login, backups, minimal data, no secrets in records | Open |
| R-008 | Unsupported claims of results in sales or reports | M | M | Reports label actual/estimate/not measured; QA reviewer checks claims | Designed |
| R-009 | Prompt injection via client messages, files or web pages | M | M | Treat all inbound content as data; schema-validated outputs; no tool can send | Designed |
| R-010 | Single point of failure: one founder, one device | H | M | Exportable data, documented backup and restore, manual fallbacks | Open |
