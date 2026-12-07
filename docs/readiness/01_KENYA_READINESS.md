# Kenya readiness workspace

Status: NEEDS PROFESSIONAL REVIEW
This is a record of questions, sources and decisions. It is not a legal, tax or accounting opinion. The live register is in the app: `/readiness/` (summary and gates) and Admin > Governance > Compliance items (detail).

## How an item moves

| Status | Meaning | Who |
|---|---|---|
| Unreviewed | Question recorded; source not yet read or not yet assessed | Anyone |
| Needs counsel / professional | A lawyer, accountant or other professional must answer | Derrick arranges |
| Action due | The answer is known and FLOWBIZ must do something by a deadline | Derrick |
| Cleared by named professional | A named professional answered in writing; evidence stored | Derrick records name and evidence |
| Not applicable (professional confirmed) | A professional confirmed it does not apply | Derrick records name and evidence |

The app refuses "cleared" or "not applicable" without a professional's name and the evidence reference.

## Gates enforced by the app

- A **real-client pilot cannot start** while any blocking item affecting "real client data" is unresolved (C-001, C-002, C-004, C-010, C-011 at the start). Receivables pilots also need "receivables launch" items resolved (C-008) and counsel review recorded on the brief.
- **Live AI providers** stay disabled in code (only manual and mock exist). C-004 and decision D-005 must be resolved before that changes, and changing it is a code change Derrick must approve.
- **External marketing** (FLOWBIZ's own outreach beyond warm introductions) shows BLOCKED on the readiness page while C-001, C-003, C-005 are open. The app does not send anything either way.
- **Receivables** is not offered while C-008 is open (pack status NEEDS PROFESSIONAL REVIEW).

## Areas covered

| Area | Items | Starting sources |
|---|---|---|
| Business structure and permits | C-012 | https://brs.go.ke/entities-registered/, https://brs.go.ke/companies-registry/, county permit office |
| ODPC registration and roles (controller/processor) | C-001 | https://www.odpc.go.ke/ (guidance note on registration, Feb 2024) |
| Lawful purpose, notices, processor terms | C-002, C-011 | Data Protection Act 2019; General Regulations 2021 |
| Cross-border data and model providers | C-004 | DPA 2019 Part VI; ODPC |
| Contact sourcing and direct marketing | C-003, C-005 | DPA 2019 s.37; Communications Authority |
| Receivables activity boundary | C-008 | Counsel to identify |
| eTIMS, invoicing, VAT, tax, bookkeeping | C-009, C-013 | https://www.kra.go.ke/services/service/16 |
| Records retention | C-010 | Counsel and accountant |
| Contracts, liability, IP, confidentiality, pilot terms | C-011 | Counsel template |
| WhatsApp and Google policies | C-006, C-007 | Official WhatsApp Business and Google policy pages |

## What was checked on 7 Dec 2026 (by Claude, reading official pages; not advice)

- **ODPC guidance note on registration:** registration required unless exempt; private entities with turnover of KES 5 million or more, or more than 10 employees, must register; some sectors must register regardless of size, including "direct marketing"; certificate valid two years; fees listed from KES 4,000. Whether FLOWBIZ's services count as direct marketing, and whether the 2024 note is still current, are questions for counsel.
- **KRA eTIMS:** all persons engaged in business are required to on-board eTIMS and issue electronic tax invoices; several solution options; register before installing.
- **BRS entity types:** eight forms listed; a business name is not a separate legal entity.

## Questions to take to counsel (first meeting)

1. Is FLOWBIZ a controller, a processor, or both, for each service? Must it register with the ODPC now, given the direct-marketing category?
2. What must the client agreement and free-pilot terms say about data processing, approvals, liability and termination?
3. Does B2B research and outreach on a client's behalf need consent, and how should opt-outs be handled?
4. Can clerical receivables reminders be offered at all, and with what limits?
5. Which records must be kept and for how long?
6. Any issue using cloud tools hosted outside Kenya (email, storage) for client data?
