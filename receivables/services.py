"""Reminder drafting, QA and ageing/exception reporting."""
import re
from collections import defaultdict
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.utils import timezone

from core.models import ApprovalRequest, audit
from core.workflow import TransitionError
from knowledge.models import KnowledgeItem

from .models import ReceivableItem

# Deterministic QA: language a clerical reminder must never contain.
PROHIBITED_PATTERNS = [
    r"\blegal action\b", r"\bcourt\b", r"\bsue\b", r"\blawyer|advocate\b", r"\bCRB\b", r"\bcredit (bureau|reference)\b",
    r"\bblacklist", r"\bpolice\b", r"\barrest", r"\bpenalt", r"\bfinal demand\b", r"\bdebt collector", r"\bauctioneer",
    r"\bseize|repossess", r"\bor else\b", r"\bimmediately or\b", r"\binterest will\b",
]
ALLOWED_FIELDS = {"debtor_name", "invoice_ref", "amount", "currency", "due_date", "business_name"}


def qa_reminder_text(text):
    problems = [p for p in PROHIBITED_PATTERNS if re.search(p, text, flags=re.IGNORECASE)]
    if problems:
        raise ValidationError(f"Reminder fails QA: prohibited language matched {problems}. Use neutral wording.")
    return True


def render_template(template_body, item):
    used = set(re.findall(r"{(\w+)}", template_body))
    unknown = used - ALLOWED_FIELDS
    if unknown:
        raise ValidationError(f"Template uses fields that are not allowed: {sorted(unknown)}")
    values = {
        "debtor_name": item.debtor_name, "invoice_ref": item.invoice_ref,
        "amount": f"{item.amount:,.2f}", "currency": item.currency,
        "due_date": item.due_date.strftime("%d %b %Y") if item.due_date else "",
        "business_name": item.client.organisation.name,
    }
    return template_body.format_map(values)


def draft_reminder(item: ReceivableItem, template: KnowledgeItem, channel: str, actor):
    """Create an approval request with exact text. Nothing is sent."""
    if not actor.has_perm("receivables.draft_reminder"):
        raise TransitionError("Missing permission to draft reminders.")
    if not item.client.can_process_data:
        raise TransitionError("Client is paused or onboarding has not reached 'data and access approved'.")
    if item.status != ReceivableItem.Status.RECONCILED:
        raise TransitionError("Only reconciled items without exceptions can get a reminder draft.")
    if item.has_blocking_flags or item.escalation:
        raise TransitionError("Item has exceptions or an escalation. A human must resolve them first.")
    if "not_yet_due" in (item.flags or []):
        raise TransitionError("Item is not yet due.")
    if template.kind != KnowledgeItem.Kind.TEMPLATE or template.status != KnowledgeItem.Status.APPROVED:
        raise TransitionError("Use an approved message template.")
    if template.client_id and template.client_id != item.client_id:
        raise TransitionError("That template belongs to another client.")
    if template.service and template.service.code != "receivables-admin":
        raise TransitionError("That template is not a receivables template.")
    text = render_template(template.body, item)
    qa_reminder_text(text)
    ap = ApprovalRequest.objects.create(
        action_type="send_receivable_reminder", client=item.client, recipient=f"{item.debtor_name} <{item.debtor_contact}>",
        channel=channel, payload=text, scope_note=f"Invoice {item.invoice_ref}; template {template.key} v{template.version}",
        requested_by=actor, is_synthetic=item.is_synthetic, created_by=actor)
    item.reminder_approval = ap
    item.save(update_fields=["reminder_approval", "updated_at"])
    item.move_to(ReceivableItem.Status.REMINDER_DRAFTED, actor, f"Draft created from {template.key} v{template.version}")
    return ap


def ageing_report(client, as_of=None, actor=None):
    as_of = as_of or timezone.localdate()
    items = list(ReceivableItem.objects.filter(client=client))
    order = ["not yet due", "1-30", "31-60", "61-90", "90+", "no due date"]
    buckets = defaultdict(lambda: defaultdict(lambda: [0, Decimal("0")]))
    statuses = defaultdict(int)
    for it in items:
        statuses[it.get_status_display()] += 1
        if it.status in (ReceivableItem.Status.CLOSED, ReceivableItem.Status.VERIFIED_PAID):
            continue
        b = buckets[it.ageing_bucket(as_of)][it.currency]
        b[0] += 1
        b[1] += it.amount
    verified = [i for i in items if i.status == ReceivableItem.Status.VERIFIED_PAID]
    exceptions = [i for i in items if i.status in (ReceivableItem.Status.EXCEPTION, ReceivableItem.Status.PAUSED)]
    lines = (["> SYNTHETIC EXAMPLE - NOT A CLIENT RESULT.", ""] if client.is_synthetic else []) + [f"# Receivables ageing and exceptions: {client}",
             f"As of {as_of:%d %b %Y} (Africa/Nairobi). DRAFT for human review. Clerical summary of client-provided records, not accounting advice.",
             f"Items recorded: {len(items)}", "", "## Ageing (open items, days past due date)", "| Bucket | Currency | Count | Amount |", "|---|---|---|---|"]
    for name in order:
        for cur, (n, amt) in sorted(buckets.get(name, {}).items()):
            lines.append(f"| {name} | {cur} | {n} | {amt:,.2f} |")
    lines += ["", "## Workflow status"] + [f"- {k}: {v}" for k, v in sorted(statuses.items())]
    lines += ["", f"## Exceptions and escalations ({len(exceptions)})"]
    lines += [f"- {i.invoice_ref} {i.debtor_name}: {', '.join(i.flags) or ''} {('ESCALATED: ' + i.get_escalation_display()) if i.escalation else ''}".rstrip() for i in exceptions] or ["- none"]
    v_total = defaultdict(Decimal)
    for i in verified:
        v_total[i.currency] += i.amount
    lines += ["", "## Payments verified by the client"]
    lines += [f"- {cur} {amt:,.2f} across {sum(1 for i in verified if i.currency == cur)} items" for cur, amt in v_total.items()] or ["- none verified. 'Client says paid' items are not counted."]
    lines += ["", "## Caveats", "- Amounts are as provided by the client and were not altered.",
              "- No causal claim is made that reminders caused any payment."]
    audit(actor, "receivables_report_generated", client, items=len(items))
    return "\n".join(lines)
