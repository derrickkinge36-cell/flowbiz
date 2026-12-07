from django.core.management.base import BaseCommand

from delivery.models import Service
from services.models import ServicePack
from services.packs import OPEN, PACKS


class Command(BaseCommand):
    help = "Create DRAFT v1 service packs for the four offers (missing ones only; never approves)."

    def handle(self, *a, **o):
        n = 0
        for code, fields in PACKS.items():
            svc = Service.objects.get(code=code)
            if not ServicePack.objects.filter(service=svc).exists():
                ServicePack.objects.create(service=svc, open_decisions=OPEN, **fields)
                n += 1
        self.stdout.write(self.style.SUCCESS(f"Created {n} draft service packs. None approved."))
