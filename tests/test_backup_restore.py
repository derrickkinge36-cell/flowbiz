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
            c = sqlite3.connect(f)
            c.execute("CREATE TABLE django_migrations (id int)")
            c.commit(); c.close()
            with mock.patch("builtins.input", return_value="no"):
                with self.assertRaises(CommandError):
                    call_command("restore_db", backup=str(f), replace_active=True, stdout=StringIO())


class SqliteHandleTests(TransactionTestCase):
    """Windows regression (found on Derrick's PC, 7 Dec 2026): files must be deletable right after backup/restore."""
    def test_files_not_left_open_after_backup_and_restore(self):
        import os
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.sqlite3"
            c = sqlite3.connect(src)
            c.execute("CREATE TABLE django_migrations (id int)")
            c.commit(); c.close()
            dest = Path(tmp) / "copy.sqlite3"
            call_command("restore_db", backup=str(src), dest=str(dest), stdout=StringIO())
            made, real = [], sqlite3.connect

            def tracking(*a, **k):
                conn = real(*a, **k)
                made.append(conn)
                return conn
            with mock.patch("core.sqlite_util.sqlite3.connect", side_effect=tracking):
                call_command("restore_db", backup=str(src), dest=str(Path(tmp) / "c2.sqlite3"), stdout=StringIO())
            self.assertGreaterEqual(len(made), 4)
            for conn in made:
                with self.assertRaises(sqlite3.ProgrammingError):  # closed connections refuse work
                    conn.execute("SELECT 1")
            for f in (src, dest, Path(tmp) / "c2.sqlite3"):
                os.remove(f)  # would raise WinError 32 on Windows if a handle were still open
