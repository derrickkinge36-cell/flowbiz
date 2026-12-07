from django.core.management.base import BaseCommand

from delivery.models import Service
from services.models import ServicePack
from services.packs import OPEN, PACKS
from services.playbook_specifics import PROPOSAL_SCOPE


class Command(BaseCommand):
    help = "Create DRAFT v1 service packs for the four offers (missing ones only; never approves)."

    def handle(self, *a, **o):
        n = 0
        for code, fields in PACKS.items():
            svc = Service.objects.get(code=code)
            if not ServicePack.objects.filter(service=svc).exists():
                status = ServicePack.Status.NEEDS_REVIEW if code == "receivables-admin" else ServicePack.Status.DRAFT
                ServicePack.objects.create(service=svc, open_decisions=OPEN, proposal_scope=PROPOSAL_SCOPE[code], status=status, **fields)
                n += 1
        self.stdout.write(self.style.SUCCESS(f"Created {n} service packs (DRAFT; receivables NEEDS PROFESSIONAL REVIEW). None approved."))
