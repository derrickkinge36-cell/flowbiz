"""Read-only status: which database, its size, integrity, unapplied migrations, record counts. Prints no secrets."""
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


class Command(BaseCommand):
    help = "Show database path, integrity, pending migrations and record counts (read-only)."

    def handle(self, *a, **o):
        db = Path(settings.DATABASES["default"]["NAME"])
        self.stdout.write(f"Database: {db}  exists={db.exists()}  size={db.stat().st_size if db.exists() else 0} bytes")
        self.stdout.write(f"Secret key configured: {bool(settings.SECRET_KEY) and not settings.SECRET_KEY.startswith('dev-only')}  DEBUG={settings.DEBUG}")
        demo = getattr(settings, "FLOWBIZ_DEMO_MODE", False)
        self.stdout.write(f"Demo mode: {demo}")
        if not db.exists():
            return
        with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as c:
            self.stdout.write(f"Integrity: {c.execute('PRAGMA quick_check').fetchone()[0]}")
        ex = MigrationExecutor(connection)
        plan = ex.migration_plan(ex.loader.graph.leaf_nodes())
        self.stdout.write(f"Unapplied migrations: {len(plan)}")
        for m, _ in plan:
            self.stdout.write(f"  {m.app_label}.{m.name}")
        backups = sorted((db.parent / "backups").glob("*.sqlite3"))
        self.stdout.write(f"Backups found: {len(backups)}{'  latest=' + backups[-1].name if backups else ''}")
        tables = connection.introspection.table_names()
        with connection.cursor() as cur:
            for t in ["auth_user", "crm_organisation", "crm_lead", "clients_client", "delivery_task", "receivables_receivableitem", "agents_agenttask", "core_auditevent"]:
                if t in tables:
                    cur.execute(f"SELECT COUNT(*) FROM {t}")
                    total = cur.fetchone()[0]
                    syn = ""
                    if t not in ("auth_user", "core_auditevent"):
                        cur.execute(f"SELECT COUNT(*) FROM {t} WHERE is_synthetic = 1")
                        syn = f" (synthetic {cur.fetchone()[0]})"
                    self.stdout.write(f"  {t}: {total}{syn}")
