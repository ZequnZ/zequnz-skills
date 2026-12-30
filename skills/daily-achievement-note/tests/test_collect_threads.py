"""Synthetic fixtures verify collection, not live work claims."""
import importlib.util
from pathlib import Path
import sqlite3
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "collect_threads.py"
spec = importlib.util.spec_from_file_location("collector", SCRIPT)
assert spec is not None and spec.loader is not None
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "state.db"
        self.start, self.end = collector.day_bounds("2026-12-28", "Europe/Helsinki")
        with sqlite3.connect(self.db) as con:
            con.executescript("""
                CREATE TABLE sessions (id TEXT PRIMARY KEY, source TEXT, title TEXT,
                    started_at REAL, last_activity_at REAL, cwd TEXT, git_branch TEXT,
                    parent_session_id TEXT);
                CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT,
                    role TEXT, content TEXT, timestamp REAL, active INTEGER);
            """)

    def session(self, sid, source="local", start=None, last=None):
        with sqlite3.connect(self.db) as con:
            con.execute("INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (sid, source, sid, self.start - 3600 if start is None else start,
                         self.start + 3600 if last is None else last,
                         "/example/.worktrees/TASK-123-feature", "TASK-123-feature", None))

    def message(self, sid, timestamp, text="Implemented a change", active=1):
        with sqlite3.connect(self.db) as con:
            con.execute("INSERT INTO messages(session_id,role,content,timestamp,active) VALUES (?,?,?,?,?)",
                        (sid, "assistant", text, timestamp, active))

    def run_collect(self, **kwargs):
        return collector.collect(self.db, "2026-12-28", cutoff=self.end + 1, **kwargs)

    def test_cross_day_includes_only_today_and_end_is_exclusive(self):
        self.session("cross")
        for ts in (self.start - 1, self.start, self.end - 1, self.end):
            self.message("cross", ts)
        result = self.run_collect()
        self.assertEqual(result["counts"]["user_thread"], 1)
        self.assertEqual(len(result["sessions"][0]["messages"]), 2)
        self.assertEqual(result["sessions"][0]["ticket_hints"], ["TASK-123"])

    def test_no_latest_ten_limit(self):
        for i in range(15):
            self.session(str(i))
            self.message(str(i), self.start + i)
        self.assertEqual(self.run_collect()["counts"]["user_thread"], 15)

    def test_workers_current_and_metadata_only_are_separate(self):
        self.session("worker", "subagent")
        self.session("current", "tui")
        self.session("metadata")
        self.message("worker", self.start + 1)
        self.message("current", self.start + 1)
        result = self.run_collect(exclude=["current"])
        self.assertEqual(result["counts"], {
            "user_thread": 0, "worker": 1, "metadata_only": 1, "excluded": 1})

    def test_inactive_message_is_not_day_evidence(self):
        self.session("rewound")
        self.message("rewound", self.start + 1, active=0)
        self.assertEqual(self.run_collect()["counts"]["user_thread"], 0)

    def test_truncation_is_explicit(self):
        self.session("long")
        self.message("long", self.start + 1, "0123456789")
        message = self.run_collect(max_chars=4)["sessions"][0]["messages"][0]
        self.assertEqual(message["content"], "0123")
        self.assertTrue(message["truncated"])

    def test_dst_day_lengths(self):
        for day, hours in (("2026-03-29", 23), ("2026-10-25", 25)):
            start, end = collector.day_bounds(day, "Europe/Helsinki")
            self.assertEqual(end - start, hours * 3600)

    def test_missing_db_is_not_created(self):
        missing = Path(self.temp.name) / "missing.db"
        with self.assertRaises(FileNotFoundError):
            collector.collect(missing, "2026-12-28")
        self.assertFalse(missing.exists())

    def test_current_day_respects_collection_cutoff(self):
        self.session("future")
        self.message("future", self.start + 100)
        self.message("future", self.start + 300)
        result = collector.collect(self.db, "2026-12-28", cutoff=self.start + 200)
        self.assertEqual(result["sessions"][0]["day_message_count"], 1)


if __name__ == "__main__":
    unittest.main()
