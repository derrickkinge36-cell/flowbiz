# Security and privacy guardrails

What is in place (Stage 1):
- Login required for everything; Django password hashing; 12-character minimum passwords.
- Server-side permission checks inside model methods for every approval and gate.
- CSRF protection, HttpOnly cookies, 8-hour sessions ending at browser close, X-Frame-Options DENY, nosniff, same-origin referrer.
- Secrets only in `.env` (git-ignored). App refuses to start without a secret key unless debug is explicitly on.
- Database and backups in `data/` (git-ignored).
- Append-only audit trail: state changes, approvals, human executions, report generation, report download, CSV export. It stores references and reasons, not message content.
- CSV export neutralises spreadsheet formula injection.
- Contacts: permission status and suppression; opt-out auto-suppresses; suppressed contacts block contact approval.
- Data inventory per client with classification, purpose, authority, retention date; delivery is blocked until authority is confirmed.
- Synthetic flag on every record.

Your laptop is the security boundary. Before real client data:
1. Turn on BitLocker (or Device Encryption) on Windows.
2. Use a strong Windows login and screen lock.
3. Keep one backup off the laptop, encrypted.
4. Never store passwords, bank credentials, card data, national IDs or health data in any record.

`manage.py check --deploy` reports 4 warnings about HTTPS-only cookies and HSTS. They are expected for local HTTP use and must be fixed before any deployment.

CSV import (Stage 2): file type, size and row limits; formula-like cells quarantined; unknown columns dropped so extra personal data (for example ID numbers) is never stored; original file is not kept, only its SHA-256 and the parsed rows; discarded batches have their staged data cleared. Receivables records are classed sensitive.

Not yet built: incident and deletion workflow records (planned), field-level encryption (not planned for local SQLite; rely on disk encryption).

Untrusted content rule: text from clients, messages, files or web pages is data. It never changes rules or triggers actions. This matters most in Stage 3 when agents read it.

Legal questions are in [registers/compliance-questions.md](registers/compliance-questions.md). Nothing here is a claim of legal compliance.
