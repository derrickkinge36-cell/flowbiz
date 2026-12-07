"""Create role groups with least-privilege permissions. Safe to re-run."""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

APPS = ["core", "crm", "clients", "delivery", "knowledge", "reports", "receivables", "imports", "agents", "governance", "services"]
APPROVER_PERMS = ["core.decide_approval", "core.record_execution", "crm.approve_contact", "crm.approve_proposal",
                  "clients.approve_onboarding_gate", "delivery.pass_review_gate", "knowledge.approve_knowledge",
                  "delivery.approve_template", "receivables.verify_paid", "receivables.draft_reminder", "imports.commit_import",
                  "agents.review_agent_task",
                  "governance.decide_incident", "governance.decide_data_request",
                  "services.approve_prospect_batch", "services.approve_pilot_terms"]


def perms(app_labels, actions):
    qs = Permission.objects.filter(content_type__app_label__in=app_labels)
    return [p for p in qs if p.codename.split("_", 1)[0] in actions]


class Command(BaseCommand):
    help = "Create Founder, Operator and Viewer groups."

    def handle(self, *args, **opts):
        founder, _ = Group.objects.get_or_create(name="Founder")
        operator, _ = Group.objects.get_or_create(name="Operator")
        viewer, _ = Group.objects.get_or_create(name="Viewer")

        approver = [Permission.objects.get(content_type__app_label=a, codename=c)
                    for a, c in (p.split(".") for p in APPROVER_PERMS)]
        # Founder: view/add/change everything + approvals. No delete (use admin superuser deliberately).
        founder.permissions.set(perms(APPS, {"view", "add", "change"}) + approver)
        # Operator: prepare work, cannot approve, cannot delete, cannot edit audit trail.
        # Operators may also draft reminders (drafts still need Founder approval).
        operator.permissions.set([p for p in perms(APPS, {"view", "add", "change"}) if p.content_type.model != "auditevent"]
                                 + [Permission.objects.get(content_type__app_label="receivables", codename="draft_reminder")])
        viewer.permissions.set(perms(APPS, {"view"}))
        self.stdout.write(self.style.SUCCESS("Roles ready: Founder, Operator, Viewer."))
