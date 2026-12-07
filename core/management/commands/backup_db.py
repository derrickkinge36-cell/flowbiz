"""Consistent SQLite backup using the online backup API."""
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Copy the database to data/backups/ (or --dest)."

    def add_arguments(self, parser):
        parser.add_argument("--dest", help="Backup folder")

    def handle(self, *args, **o):
        src = Path(settings.DATABASES["default"]["NAME"])
        dest_dir = Path(o.get("dest") or settings.DATA_DIR / "backups")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"flowbiz-{timezone.localtime():%Y%m%d-%H%M%S}.sqlite3"
        with sqlite3.connect(src) as s, sqlite3.connect(dest) as d:
            s.backup(d)
        with sqlite3.connect(dest) as d:
            ok = d.execute("PRAGMA integrity_check").fetchone()[0]
        self.stdout.write(self.style.SUCCESS(f"Backup written: {dest} (integrity: {ok})"))
