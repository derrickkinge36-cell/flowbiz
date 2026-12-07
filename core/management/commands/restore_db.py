"""Restore a backup to a COPY and check it. Replacing the active database needs typed confirmation."""
import shutil
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

CHECK_TABLES = ["auth_user", "crm_organisation", "crm_lead", "clients_client", "delivery_task", "core_auditevent",
                "core_approvalrequest", "receivables_receivableitem", "agents_agenttask"]


def inspect(path: Path):
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as c:
        integrity = c.execute("PRAGMA integrity_check").fetchone()[0]
        tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        counts = {t: c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in CHECK_TABLES if t in tables}
        migrations = c.execute("SELECT COUNT(*) FROM django_migrations").fetchone()[0] if "django_migrations" in tables else 0
    return integrity, counts, migrations


class Command(BaseCommand):
    help = "Restore a backup into a separate copy (default) and verify it. Never touches the active DB unless --replace-active and you type RESTORE."

    def add_arguments(self, p):
        p.add_argument("--backup", required=True, help="Backup .sqlite3 file")
        p.add_argument("--dest", help="Where to write the restored copy (default data/restore-test/...)")
        p.add_argument("--replace-active", action="store_true", help="Replace the active database (asks for confirmation)")

    def handle(self, *a, **o):
        src = Path(o["backup"]).resolve()
        active = Path(settings.DATABASES["default"]["NAME"]).resolve()
        if not src.exists():
            raise CommandError("Backup file not found.")
        if src == active:
            raise CommandError("That is the active database, not a backup.")
        integrity, counts, migs = inspect(src)
        self.stdout.write(f"Backup: {src.name}  integrity={integrity}  applied migrations={migs}")
        for t, n in counts.items():
            self.stdout.write(f"  {t}: {n}")
        if integrity != "ok":
            raise CommandError("Backup failed the integrity check. Not restoring.")
        if not o["replace_active"]:
            dest = Path(o.get("dest") or settings.DATA_DIR / "restore-test" / f"restored-{timezone.localtime():%Y%m%d-%H%M%S}.sqlite3").resolve()
            if dest == active:
                raise CommandError("Destination is the active database. Use --replace-active instead.")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(src) as s, sqlite3.connect(dest) as d:
                s.backup(d)
            i2, c2, _ = inspect(dest)
            same = c2 == counts
            self.stdout.write(self.style.SUCCESS(f"Restored copy: {dest}  integrity={i2}  counts match backup={same}"))
            self.stdout.write("Active database untouched. To use the copy, point FLOWBIZ_DATA_DIR at a folder holding it as flowbiz.sqlite3.")
            return
        self.stdout.write(self.style.WARNING(f"This will REPLACE the active database:\n  {active}\nA safety backup of it is taken first."))
        if input("Stop the server first. Type RESTORE to continue: ").strip() != "RESTORE":
            raise CommandError("Cancelled. Nothing changed.")
        safety = active.parent / "backups" / f"pre-restore-{timezone.localtime():%Y%m%d-%H%M%S}.sqlite3"
        safety.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(active) as s, sqlite3.connect(safety) as d:
            s.backup(d)
        with sqlite3.connect(src) as s, sqlite3.connect(active) as d:
            s.backup(d)
        self.stdout.write(self.style.SUCCESS(f"Active database replaced. Previous version saved at {safety}"))
