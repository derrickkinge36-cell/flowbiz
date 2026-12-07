"""Provider-neutral adapter. Only 'manual' and 'mock' exist.

A real model provider is NOT implemented. Adding one needs Derrick's written approval of
vendor, account, data terms, retention, location, minimisation and budget (decision D-005),
and an options note in docs/INTEGRATIONS_AND_DEPLOYMENT.md. Unknown providers are refused.
"""
from django.utils import timezone


class Provider:
    code = ""
    automatic = False

    def run(self, task, prompt, records):
        raise NotImplementedError


class ManualProvider(Provider):
    """Produces the prompt only. A human does the work (or pastes into an approved tool) and pastes back JSON."""
    code = "manual"

    def run(self, task, prompt, records):
        return None


class MockProvider(Provider):
    """Deterministic, offline. For synthetic testing of the pipeline. Never claims real-world facts."""
    code = "mock"
    automatic = True

    def run(self, task, prompt, records):
        ids = [r["id"] for r in records]
        base = {"task_id": str(task.pk), "role": task.role, "timestamp": timezone.now().isoformat(),
                "input_record_ids": ids, "sources": [f"{r['type']}:{r['id']}" for r in records],
                "facts": [], "assumptions": ["MOCK OUTPUT for testing only."], "missing_info": [], "risk_flags": [],
                "proposed_actions": [], "approval_required": False, "confidence": "low"}
        if task.role == "receivables":
            exc = [r for r in records if r.get("status") in ("exception", "paused")]
            base["facts"] = [{"statement": f"{r['invoice_ref']} has status {r['status']} with flags {r.get('flags', '[]')}",
                              "source": f"receivable:{r['id']}"} for r in exc]
            base["recommendation"] = (f"{len(exc)} of {len(records)} items need a human decision before any reminder. "
                                      "Resolve each flag with the client approver.")
            base["confidence"] = "medium"
            base["draft_kind"] = "exception_summary"
            base["draft"] = "\n".join(f"- {f['statement']}" for f in base["facts"]) or "- No exceptions in the selected items."
        elif task.role == "crm_sales":
            r = records[0] if records else {}
            base["recommendation"] = "Draft only. Confirm the pain point in a discovery call before any proposal."
            base["missing_info"] = ["budget signal", "decision maker confirmed"]
            base["draft_kind"] = "outreach_draft"
            base["draft"] = (f"Hello, thank you for the conversation about {r.get('label', 'your business')}. "
                             "Would a 20-minute call next week suit you to look at how enquiries are followed up?")
            base["proposed_actions"] = [{"type": "send", "description": "Derrick reviews and sends this message himself",
                                         "requires_human_approval": True}]
            base["approval_required"] = True
        elif task.role == "founder_ops":
            base["recommendation"] = f"Review {len(records)} selected records; oldest due items first."
            base["draft_kind"] = "internal_summary"
            base["draft"] = "\n".join(f"- {r['label']}" for r in records)
        else:
            base["recommendation"] = "Mock provider has no logic for this role. Use manual mode."
            base["missing_info"] = ["manual completion"]
        return base


PROVIDERS = {p.code: p for p in (ManualProvider(), MockProvider())}


def get_provider(code):
    if code not in PROVIDERS:
        raise ValueError(f"Provider '{code}' is not approved. Only manual and mock are available (see D-005).")
    return PROVIDERS[code]
