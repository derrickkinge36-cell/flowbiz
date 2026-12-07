import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TransactionTestCase, override_settings


class BackupRestoreTests(TransactionTestCase):
    def test_restore_to_copy_verifies_counts(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "backup.sqlite3"
            c = sqlite3.connect(src)
            c.execute("CREATE TABLE django_migrations (id int)")
            c.execute("CREATE TABLE crm_lead (id int)")
            c.executemany("INSERT INTO crm_lead VALUES (?)", [(i,) for i in range(5)])
            c.commit(); c.close()
            out = StringIO()
            call_command("restore_db", backup=str(src), dest=str(Path(tmp) / "copy.sqlite3"), stdout=out)
            self.assertIn("integrity=ok", out.getvalue())
            self.assertIn("counts match backup=True", out.getvalue())
            self.assertIn("crm_lead: 5", out.getvalue())

    def test_restore_refuses_active_db_as_source(self):
        from django.conf import settings
        with self.assertRaises(CommandError):
            call_command("restore_db", backup=str(settings.DATABASES["default"]["NAME"]), stdout=StringIO())

    def test_replace_active_requires_typed_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "b.sqlite3"
            import sqlite3
            sqlite3.connect(f).execute("CREATE TABLE django_migrations (id int)").connection.commit()
            with mock.patch("builtins.input", return_value="no"):
                with self.assertRaises(CommandError):
                    call_command("restore_db", backup=str(f), replace_active=True, stdout=StringIO())
