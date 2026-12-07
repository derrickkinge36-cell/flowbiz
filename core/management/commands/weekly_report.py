"""Generate a weekly report draft from recorded data and write it to a file."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from clients.models import Client
from reports.services import build_weekly_report


class Command(BaseCommand):
    help = "Create a weekly report draft (internal, or for one client)."

    def add_arguments(self, parser):
        parser.add_argument("--client", help="Organisation name of the client (omit for internal report)")
        parser.add_argument("--end", help="Period end date YYYY-MM-DD (default today)")
        parser.add_argument("--out", help="Write markdown to this file")

    def handle(self, *args, **o):
        end = timezone.datetime.fromisoformat(o["end"]).date() if o.get("end") else timezone.localdate()
        start = end - timedelta(days=6)
        client = Client.objects.get(organisation__name=o["client"]) if o.get("client") else None
        report = build_weekly_report(period_start=start, period_end=end, client=client)
        if o.get("out"):
            with open(o["out"], "w", encoding="utf-8") as fh:
                fh.write(report.body)
            self.stdout.write(self.style.SUCCESS(f"Report {report.pk} written to {o['out']}"))
        else:
            self.stdout.write(report.body)
