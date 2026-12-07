"""The bounded assistant roles. Code, not configuration: changing a role is a reviewed code change.

Each role lists the record types it may read and the draft kinds it may produce.
No role can send, publish, approve, pay, change client or financial source records,
set price/scope/guarantees, connect accounts, spend or deploy.
"""
from dataclasses import dataclass, field

FORBIDDEN_ACTIONS = {"send", "publish", "approve", "pay", "refund", "transfer", "collect", "delete", "connect_account",
                     "deploy", "set_price", "set_scope", "guarantee", "sign_contract", "edit_ledger", "contact"}


@dataclass(frozen=True)
class Role:
    code: str
    name: str
    purpose: str
    readable: tuple = ()
    draft_kinds: tuple = ()
    never: tuple = field(default_factory=tuple)


ROLES = {r.code: r for r in [
    Role("founder_ops", "Founder Operations Assistant", "Priorities, overdue tasks, meeting prep, decision log, internal summaries.",
         ("task", "lead", "decision", "client"), ("internal_summary", "meeting_prep"), ("external sending", "strategy changes")),
    Role("discovery", "Market Research and Discovery Assistant", "Interview guides, evidence synthesis, source log, hypotheses.",
         ("interview", "evidence", "source", "organisation"), ("interview_guide", "evidence_synthesis", "hypothesis"),
         ("invented facts", "contacting anyone")),
    Role("crm_sales", "CRM and Sales Preparation Assistant", "Sourced qualification, pipeline suggestions, proposal and outreach drafts.",
         ("lead", "organisation", "evidence", "interview"), ("qualification_note", "outreach_draft", "proposal_draft"),
         ("contacting anyone", "pricing commitments")),
    Role("onboarding", "Client Onboarding Assistant", "Onboarding checklist, missing inputs and risks, kickoff draft.",
         ("client", "scope", "data_asset"), ("missing_inputs", "kickoff_draft"), ("accepting scope, terms, data or access",)),
    Role("whatsapp", "WhatsApp Conversion Assistant", "Process maps, classifying approved samples, response library drafts, reports.",
         ("client", "knowledge"), ("process_map", "response_library_draft", "report_draft"), ("live messages", "account changes")),
    Role("b2b_research", "B2B Prospect Research Assistant", "Sourced account candidates and drafts under approved criteria.",
         ("organisation", "source", "evidence"), ("account_candidates", "outreach_draft"), ("scraping", "assumed enrichment", "sending")),
    Role("receivables", "Receivables Operations Assistant", "Explain exceptions, prepare report and reminder-template drafts.",
         ("receivable", "client"), ("exception_summary", "report_draft", "template_draft"),
         ("ledger writes", "fund handling", "demands", "negotiation", "auto-contact")),
    Role("maps_reviews", "Maps and Reputation Assistant", "Listing audit, review classification, response drafts.",
         ("client", "knowledge"), ("listing_audit", "review_reply_draft", "report_draft"), ("publishing", "soliciting reviews")),
    Role("qa_risk", "Quality and Risk Reviewer", "Checks source support, minimisation, scope, claims. Returns pass or needs human review.",
         ("agent_task",), ("qa_review",), ("approving external actions",)),
    Role("reporting", "Reporting Assistant", "Reports from recorded data with definitions, coverage, dates and caveats.",
         ("metric", "task", "lead", "receivable", "client"), ("report_draft",), ("fabricated baselines", "causal claims")),
]}

# Simple router: task type -> role. No agent picks another agent.
ROUTES = {
    "weekly_priorities": "founder_ops", "meeting_prep": "founder_ops",
    "interview_guide": "discovery", "synthesise_evidence": "discovery",
    "qualify_lead": "crm_sales", "draft_outreach": "crm_sales", "draft_proposal": "crm_sales",
    "onboarding_gaps": "onboarding", "kickoff_draft": "onboarding",
    "whatsapp_response_library": "whatsapp", "whatsapp_process_map": "whatsapp",
    "account_research": "b2b_research",
    "explain_receivable_exceptions": "receivables", "draft_reminder_template": "receivables",
    "maps_audit": "maps_reviews", "review_reply_drafts": "maps_reviews",
    "qa_review": "qa_risk",
    "weekly_report": "reporting",
}


def route(task_type):
    if task_type not in ROUTES:
        raise ValueError(f"Unknown task type '{task_type}'. Known: {sorted(ROUTES)}")
    return ROLES[ROUTES[task_type]]
