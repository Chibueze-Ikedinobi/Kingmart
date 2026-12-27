"""Verify the SQLite recovery utility against disposable databases."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from ops.recover import recover


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "source.db"
        self.dest = Path(tmp.name) / "restored.db"
        with closing(sqlite3.connect(self.source)) as db, db:
            db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, item TEXT)")
            db.execute("INSERT INTO orders VALUES (1, 'Pen')")

    def test_restore(self):
        self.assertEqual(recover(self.source, self.dest), 1)
        with closing(sqlite3.connect(self.dest)) as db:
            self.assertEqual(db.execute("SELECT id,item FROM orders").fetchall(), [(1, "Pen")])

    def test_refuse_overwrite(self):
        self.dest.write_bytes(b"keep")
        with self.assertRaises(ValueError):
            recover(self.source, self.dest)
        self.assertEqual(self.dest.read_bytes(), b"keep")

    def test_missing_source(self):
        with self.assertRaises(ValueError):
            recover(self.source.with_name("missing.db"), self.dest)
        self.assertFalse(self.dest.exists())

    def test_invalid_source(self):
        self.source.write_bytes(b"not a database")
        with self.assertRaises(sqlite3.Error):
            recover(self.source, self.dest)
        self.assertFalse(self.dest.exists())
