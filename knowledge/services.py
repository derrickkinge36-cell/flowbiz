from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from core.models import audit

from .models import KnowledgeItem


@transaction.atomic
def approve_knowledge(item: KnowledgeItem, actor, note=""):
    """Approve one version for live use and retire the previous approved version of the same key."""
    if not actor.has_perm("knowledge.approve_knowledge"):
        raise PermissionDenied("Only an approver can approve SOPs and templates.")
    if item.status not in (KnowledgeItem.Status.DRAFT, KnowledgeItem.Status.REVIEWED):
        raise ValidationError("Only drafts or reviewed items can be approved.")
    item.owner = item.owner or actor
    item.full_clean()
    retired = KnowledgeItem.objects.filter(key=item.key, client=item.client, status=KnowledgeItem.Status.APPROVED).exclude(pk=item.pk)
    for old in retired:
        old.status = KnowledgeItem.Status.RETIRED
        old.save(update_fields=["status", "updated_at"])
        audit(actor, "knowledge_retired", old, reason=f"Superseded by v{item.version}")
    item.status = KnowledgeItem.Status.APPROVED
    item.effective_date = item.effective_date or timezone.localdate()
    item.owner = item.owner or actor
    item.save()
    audit(actor, "knowledge_approved", item, from_state="draft", to_state="approved", reason=note, version=item.version)
    return item


def new_draft_version(item: KnowledgeItem, actor, body=None, change_note=""):
    """Edits to approved content always create a new draft version."""
    latest = KnowledgeItem.objects.filter(key=item.key, client=item.client).order_by("-version").first()
    draft = KnowledgeItem.objects.create(kind=item.kind, client=item.client, service=item.service, key=item.key,
                                         title=item.title, version=latest.version + 1, body=body or item.body,
                                         change_note=change_note, owner=item.owner, is_synthetic=item.is_synthetic,
                                         created_by=actor)
    audit(actor, "knowledge_new_draft", draft, from_version=item.version)
    return draft


def mark_reviewed(item: KnowledgeItem, actor, note=""):
    """Anyone with change permission can mark a draft reviewed. It is still not approved."""
    if item.status != KnowledgeItem.Status.DRAFT:
        raise ValidationError("Only drafts can be marked reviewed.")
    item.status = KnowledgeItem.Status.REVIEWED
    item.reviewed_by = actor
    item.save(update_fields=["status", "reviewed_by", "updated_at"])
    audit(actor, "knowledge_reviewed", item, from_state="draft", to_state="reviewed", reason=note)
    return item
