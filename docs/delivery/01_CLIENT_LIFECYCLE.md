# Client lifecycle: from yes to close

Status: DRAFT
The client workspace (`/clients/<id>/`) shows these nine steps with a tick, an arrow on the current step, and what is missing.

| # | Step | Who | Where in the app | Gate |
|---|---|---|---|---|
| 1 | Opportunity accepted | Derrick | Lead stage "Won", or client agreement recorded | Human decision |
| 2 | Scope / proposal approved | Derrick, client | Scope version (approved); proposal approval request executed | Proposal sent only after approval and human send |
| 3 | Onboarding | Derrick, client approver | Client: channels, approvers, agreement ref; Data assets (purpose, authority, class, retention); access checklist; baseline; metric definitions; escalation owner | Gates: authorised -> scope confirmed -> data and access approved -> baseline agreed |
| 4 | Kickoff | Derrick, client | Onboarding gate "Kickoff"; pilot brief agreed (real clients) | Real clients need an agreed pilot brief |
| 5 | Project and tasks | Derrick | Project from an approved workflow template | Template must be approved (except synthetic) |
| 6 | Weekly delivery | Derrick / operator | Tasks (QA -> review -> approved -> executed), input requests as tasks, exceptions, support issues, approvals, pilot check-ins | Paused client blocks work; human records every external action |
| 7 | Reporting | Derrick | Weekly report command or pilot report actions | Drafts only; human reviews and sends |
| 8 | Stop / extend / paid | Derrick, client | Pilot brief exit decision | Paid only by separate written agreement |
| 9 | Close | Derrick | Pilot brief exit checklist, data requests, access checklist, billing status, learning | Closing needs the full exit checklist |

## Weekly delivery routine (per client)

1. Check the review queue and the client workspace.
2. Move tasks; request missing inputs from the client (log a task with "input request" in the title).
3. Log support issues and exceptions as they come.
4. Record the pilot check-in: hours, client feedback in their words, issues.
5. Build the weekly report, read it, edit it, send it yourself.

## Report honesty rules

Every figure says actual, estimate or not measured, with period, denominator and source. Outcomes count only when the client's records verify them. Say what we could not measure.
