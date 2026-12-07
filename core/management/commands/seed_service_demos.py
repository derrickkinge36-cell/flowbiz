from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from services.demo import NAMES, seed_all
from crm.models import Organisation


class Command(BaseCommand):
    help = "Create one synthetic end-to-end demo run per service (fictional). Skips if already present."

    def add_arguments(self, p):
        p.add_argument("--username", required=True)

    def handle(self, *a, **o):
        try:
            me = get_user_model().objects.get(username=o["username"])
        except get_user_model().DoesNotExist:
            raise CommandError("User not found.")
        if Organisation.objects.filter(name__contains="(demo)", is_synthetic=True).exists():
            self.stdout.write("Service demos already present. Nothing done.")
            return
        clients = seed_all(me)
        self.stdout.write(self.style.SUCCESS(f"Created {len(clients)} synthetic service demos: {', '.join(NAMES.values())}. All marked SYNTHETIC."))
