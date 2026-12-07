"""CSV export helpers that neutralise spreadsheet formula injection."""
import csv
import io

DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value):
    if value is None:
        return ""
    text = str(value)
    if text.startswith(DANGEROUS_PREFIXES):
        # Numbers like -12.5 stay numeric; anything else gets a leading quote.
        try:
            float(text)
            return text
        except ValueError:
            return "'" + text
    return text


def queryset_to_csv(queryset, fields=None):
    model = queryset.model
    fields = fields or [f.name for f in model._meta.concrete_fields]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(fields)
    for obj in queryset:
        row = []
        for name in fields:
            val = getattr(obj, name)
            if hasattr(val, "pk"):
                val = val.pk
            row.append(safe_cell(val))
        writer.writerow(row)
    return buf.getvalue()
