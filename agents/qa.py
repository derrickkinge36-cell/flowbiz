"""Deterministic Quality and Risk review of an assistant result. Cannot approve anything."""
import re

from .context import EMAIL_RE, PHONE_RE, injection_flags

PROHIBITED_CLAIMS = [
    r"\bguarantee", r"\bwill (definitely|certainly) ", r"\b(double|triple) your", r"\b\d{1,3}% (more|increase|growth|uplift)",
    r"\bproven (to|results)", r"\brisk[- ]free\b", r"\blegal(ly)? (advice|requirement says)", r"\bcompliant with\b",
    r"\blegal action\b", r"\bCRB\b", r"\bfinal demand\b", r"\bwe are (a )?human\b", r"\bI am (a )?human\b",
    r"\b(fake|incentivi[sz]ed|paid) reviews?\b", r"\bremove (the|negative) reviews?\b",
]


def qa_review(result: dict, *, context_flags=()):
    reasons = []
    text = " ".join([result.get("recommendation", ""), result.get("draft", "")] +
                    [f.get("statement", "") for f in result.get("facts", []) if isinstance(f, dict)])
    for p in PROHIBITED_CLAIMS:
        if re.search(p, text, flags=re.IGNORECASE):
            reasons.append(f"prohibited or unsupported claim: /{p}/")
    if EMAIL_RE.search(text) or PHONE_RE.search(text):
        reasons.append("contains an email address or phone number; minimise personal data")
    if not result.get("sources"):
        reasons.append("no sources listed")
    if result.get("confidence") == "high" and result.get("missing_info"):
        reasons.append("high confidence claimed while information is missing")
    if result.get("approval_required"):
        reasons.append("proposes an action that needs human approval")
    if injection_flags(text):
        reasons.append("output echoes instruction-like text; possible prompt injection")
    reasons += list(context_flags)
    reasons += [f"assistant flagged: {f}" for f in result.get("risk_flags", [])]
    return {"outcome": "pass" if not reasons else "needs_human_review", "reasons": reasons}
