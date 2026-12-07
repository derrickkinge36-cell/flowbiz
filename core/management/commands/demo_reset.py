"""Rebuild the prospect showcase database. Only runs in demo mode, on the separate demo DB file."""
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

DEMO_USER = "demo_system"


def assert_demo_database():
    db = Path(settings.DATABASES["default"]["NAME"])
    if not getattr(settings, "FLOWBIZ_DEMO_MODE", False):
        raise CommandError("Refused: FLOWBIZ_DEMO_MODE is not true. This command never touches the operational database.")
    if not db.name.endswith(settings.DEMO_DB_SUFFIX) or db.resolve() == Path(settings.OPERATIONAL_DB_PATH).resolve():
        raise CommandError(f"Refused: {db.name} is not a demo database.")
    return db


class Command(BaseCommand):
    help = "Wipe and reseed the SEPARATE demo database with synthetic records (demo mode only)."

    def handle(self, *a, **o):
        db = assert_demo_database()
        quiet = StringIO()
        call_command("migrate", verbosity=0)
        call_command("flush", interactive=False, verbosity=0)
        call_command("setup_roles", stdout=quiet)
        call_command("seed_services", stdout=quiet)
        call_command("seed_service_packs", stdout=quiet)
        User = get_user_model()
        u = User(username=DEMO_USER)  # unusable password, so nobody can log in as it; owns the fictional records
        u.set_unusable_password()
        u.save()
        u.groups.add(*Group.objects.filter(name="Founder"))
        call_command("seed_service_demos", username=DEMO_USER, stdout=quiet)
        self.stdout.write(self.style.SUCCESS(f"Demo database rebuilt at {db.name}: 4 fictional service demos, all SYNTHETIC, all packs DRAFT."))
