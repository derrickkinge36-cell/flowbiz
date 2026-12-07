"""Load the decision and risk registers from docs/registers/*.md into the app. Adds missing refs only; never overwrites."""
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from governance.models import Risk
from knowledge.models import Decision


def rows(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > 3 and re.match(r"^[DR]-\d{3}$", cells[0]):
            yield cells


class Command(BaseCommand):
    help = "Import decision and risk registers from docs (missing refs only)."

    def handle(self, *a, **o):
        base = Path(settings.BASE_DIR) / "docs" / "registers"
        d = r = 0
        for c in rows(base / "decisions.md"):
            status_text = c[2].upper()
            status = ("decided" if status_text.startswith("DECIDED") else "assumed" if status_text.startswith("ASSUMED")
                      else "proposed" if status_text.startswith("PROPOSED") else "open")
            _, made = Decision.objects.get_or_create(ref=c[0], defaults={"title": c[1], "decision": c[2], "status": status,
                                                                           "owner": c[3] or "Derrick", "rationale": c[5] if len(c) > 5 else "",
                                                                           "affects": c[6] if len(c) > 6 else ""})
            d += made
        for c in rows(base / "risks.md"):
            _, made = Risk.objects.get_or_create(ref=c[0], defaults={"title": c[1], "likelihood": c[2][:1] or "M", "impact": c[3][:1] or "M",
                                                                       "mitigation": c[4], "status": "designed" if "Designed" in c[5] else "open"})
            r += made
        self.stdout.write(self.style.SUCCESS(f"Added {d} decisions and {r} risks (existing ones untouched)."))
