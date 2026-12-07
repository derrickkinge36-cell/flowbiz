from django.core.management.base import BaseCommand

from clients.models import Client
from receivables.services import ageing_report


class Command(BaseCommand):
    help = "Ageing and exception report draft for one client's receivables."

    def add_arguments(self, p):
        p.add_argument("--client", required=True)
        p.add_argument("--out")

    def handle(self, *a, **o):
        body = ageing_report(Client.objects.get(organisation__name=o["client"]))
        if o.get("out"):
            open(o["out"], "w", encoding="utf-8").write(body)
            self.stdout.write(self.style.SUCCESS(f"Written to {o['out']}"))
        else:
            self.stdout.write(body)
