"""Import schemas. Only listed columns are kept; everything else is dropped (minimisation)."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 5000
FORMULA_PREFIXES = ("=", "+", "@", "\t", "\r")


class FieldSpec:
    def __init__(self, name, kind="text", required=False, max_len=200, aliases=(), choices=None):
        self.name, self.kind, self.required, self.max_len = name, kind, required, max_len
        self.aliases = {self._norm(a) for a in (name, *aliases)}
        self.choices = choices

    @staticmethod
    def _norm(h):
        return re.sub(r"[^a-z0-9]", "", h.lower())

    def parse(self, raw):
        v = (raw or "").strip()
        if not v:
            if self.required:
                raise ValueError(f"{self.name} is required")
            return None
        if v.startswith(FORMULA_PREFIXES) or (v.startswith("-") and self.kind != "decimal"):
            raise ValueError(f"{self.name} looks like a spreadsheet formula")
        if self.kind == "text":
            if len(v) > self.max_len:
                raise ValueError(f"{self.name} longer than {self.max_len} characters")
            return v
        if self.kind == "email":
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v):
                raise ValueError(f"{self.name} is not a valid email")
            return v
        if self.kind == "decimal":
            try:
                return str(Decimal(v.replace(",", "").replace("KES", "").replace("Ksh", "").strip()))
            except InvalidOperation:
                raise ValueError(f"{self.name} is not a number")
        if self.kind == "date":
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y"):
                try:
                    return datetime.strptime(v, fmt).date().isoformat()
                except ValueError:
                    continue
            raise ValueError(f"{self.name} is not a date (use YYYY-MM-DD or DD/MM/YYYY)")
        if self.kind == "choice":
            key = v.lower().replace(" ", "_")
            mapped = self.choices.get(key)
            if not mapped:
                raise ValueError(f"{self.name} '{v}' not one of {sorted(set(self.choices.values()))}")
            return mapped
        raise ValueError("bad spec")


SCHEMAS = {
    "contacts": [
        FieldSpec("organisation", required=True, aliases=("company", "business", "organisation_name", "organization")),
        FieldSpec("sector", max_len=120),
        FieldSpec("location", max_len=120, aliases=("town", "county", "city")),
        FieldSpec("full_name", aliases=("name", "contact", "contact_name")),
        FieldSpec("role", max_len=120, aliases=("title", "position")),
        FieldSpec("email", kind="email"),
        FieldSpec("phone", max_len=40, aliases=("mobile", "tel", "whatsapp")),
        FieldSpec("how_found", max_len=255, aliases=("source", "referral")),
    ],
    "receivables": [
        FieldSpec("invoice_ref", required=True, max_len=80, aliases=("invoice", "invoice_no", "invoice_number", "ref")),
        FieldSpec("debtor_name", required=True, aliases=("customer", "customer_name", "debtor", "client_name")),
        FieldSpec("debtor_contact", aliases=("contact", "phone", "email", "customer_contact")),
        FieldSpec("amount", kind="decimal", required=True, aliases=("balance", "amount_due", "outstanding")),
        FieldSpec("currency", max_len=3),
        FieldSpec("issue_date", kind="date", aliases=("invoice_date", "date")),
        FieldSpec("due_date", kind="date", aliases=("due",)),
        FieldSpec("client_reported_status", kind="choice", aliases=("status",), choices={
            "open": "open", "unpaid": "open", "outstanding": "open", "part_paid": "part_paid", "partial": "part_paid",
            "paid": "paid", "disputed": "disputed", "dispute": "disputed", "unknown": "unknown", "unclear": "unknown"}),
    ],
}
