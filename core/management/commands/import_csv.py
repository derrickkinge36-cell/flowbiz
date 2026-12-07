"""Stage a CSV for preview, and optionally commit valid rows."""
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from clients.models import Client
from imports.services import commit_batch, stage_csv


class Command(BaseCommand):
    help = "Stage a CSV (contacts or receivables). Nothing is written to records unless --commit is given."

    def add_arguments(self, p):
        p.add_argument("--kind", required=True, choices=["contacts", "receivables"])
        p.add_argument("--file", required=True)
        p.add_argument("--username", required=True)
        p.add_argument("--client", help="Client organisation name (receivables)")
        p.add_argument("--source-note", default="")
        p.add_argument("--synthetic", action="store_true")
        p.add_argument("--commit", action="store_true", help="Commit valid rows after staging")

    def handle(self, *a, **o):
        user = get_user_model().objects.get(username=o["username"])
        client = Client.objects.get(organisation__name=o["client"]) if o.get("client") else None
        path = Path(o["file"])
        if not path.exists():
            raise CommandError("File not found.")
        b = stage_csv(raw=path.read_bytes(), filename=path.name, kind=o["kind"], actor=user, client=client,
                      source_note=o["source_note"], is_synthetic=o["synthetic"])
        self.stdout.write(f"Staged batch {b.pk}: {b.total_rows} rows, {b.valid_rows} valid, {b.quarantined_rows} quarantined. Dropped columns: {b.dropped_columns or 'none'}")
        for r in b.rows.filter(status="quarantined"):
            self.stdout.write(f"  row {r.row_number}: {r.errors}")
        if o["commit"]:
            b = commit_batch(b, user)
            self.stdout.write(self.style.SUCCESS(f"Committed {b.committed_rows}, skipped {b.skipped_rows} (existing, not overwritten)."))
        else:
            self.stdout.write("Preview only. Review in admin > Imports, then commit.")
