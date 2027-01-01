"""Opening the memory database while another process holds it."""
from __future__ import annotations

import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path

from harness.core.memory_store import MemoryStore


class TestOpenWhileWriting(unittest.TestCase):
    def test_waits_for_a_writer_before_switching_to_wal(self) -> None:
        # SQLite does not run its busy handler for a journal mode change, so a
        # second hook opening a new database used to fail at once.
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "memory.db"
            writer = sqlite3.connect(str(db), check_same_thread=False, isolation_level=None)
            writer.execute("CREATE TABLE t (x)")
            writer.execute("BEGIN IMMEDIATE")
            writer.execute("INSERT INTO t VALUES (1)")
            release = threading.Timer(0.3, writer.execute, args=("COMMIT",))
            release.start()
            try:
                store = MemoryStore(db_path=db, exp_md_path=Path(tmp) / "experience.md")
                self.assertTrue(store.db_path.exists())
            finally:
                release.join()
                writer.close()


if __name__ == "__main__":
    unittest.main()
