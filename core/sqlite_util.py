"""SQLite helpers that always CLOSE the connection. `with sqlite3.connect(...)` only commits or rolls back;
on Windows an unclosed connection keeps the file locked (WinError 32)."""
import sqlite3
from contextlib import contextmanager


@contextmanager
def opened(path, readonly=False):
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True) if readonly else sqlite3.connect(path)
    try:
        yield conn
        if not readonly:
            conn.commit()
    finally:
        conn.close()


def copy_db(src, dest):
    """Online backup of src into dest, both connections closed afterwards."""
    with opened(src) as s, opened(dest) as d:
        s.backup(d)
