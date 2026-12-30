"""Synthetic fixtures verify collection, not live work claims."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sqlite3
import stat
import tempfile
import unittest
from unittest import mock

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
        self.tz = "Europe/Helsinki"
        self.start, self.end = collector.day_bounds("2026-12-28", self.tz)
        with contextlib.closing(sqlite3.connect(self.db)) as con:
            with con:
                con.executescript("""
                    CREATE TABLE sessions (id TEXT PRIMARY KEY, source TEXT, title TEXT,
                        started_at REAL, last_activity_at REAL, cwd TEXT, git_branch TEXT,
                        parent_session_id TEXT);
                    CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT,
                        role TEXT, content TEXT, timestamp REAL, active INTEGER);
                """)

    def session(self, sid, source="local", start=None, last=None, title=None,
                cwd="/example/.worktrees/TASK-123-feature",
                git_branch="TASK-123-feature", parent_session_id=None):
        with contextlib.closing(sqlite3.connect(self.db)) as con:
            with con:
                con.execute(
                    "INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (sid, source, sid if title is None else title,
                     self.start - 3600 if start is None else start,
                     self.start + 3600 if last is None else last,
                     cwd, git_branch, parent_session_id))

    def message(self, sid, timestamp, text="Implemented a change", active=1, role="assistant"):
        with contextlib.closing(sqlite3.connect(self.db)) as con:
            with con:
                con.execute(
                    "INSERT INTO messages(session_id,role,content,timestamp,active) VALUES (?,?,?,?,?)",
                    (sid, role, text, timestamp, active))

    def run_collect(self, **kwargs):
        kwargs.setdefault("timezone", self.tz)
        return collector.collect(self.db, "2026-12-28", cutoff=self.end + 1, **kwargs)

    def test_cross_day_includes_only_today_and_end_is_exclusive(self):
        self.session("cross")
        for ts in (self.start - 1, self.start, self.end - 1, self.end):
            self.message("cross", ts)
        result = self.run_collect()
        self.assertEqual(result["counts"]["user_thread"], 1)
        session = result["sessions"][0]
        self.assertEqual(len(session["messages"]), 2)
        self.assertEqual(session["day_message_count"], 2)
        self.assertEqual(session["ticket_hints"], ["TASK-123"])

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
            start, end = collector.day_bounds(day, self.tz)
            self.assertEqual(end - start, hours * 3600)

    def test_missing_db_is_not_created(self):
        missing = Path(self.temp.name) / "missing.db"
        with self.assertRaises(FileNotFoundError):
            collector.collect(missing, "2026-12-28", timezone=self.tz)
        self.assertFalse(missing.exists())

    def test_current_day_respects_collection_cutoff(self):
        self.session("future")
        self.message("future", self.start + 100)
        self.message("future", self.start + 300)
        result = collector.collect(self.db, "2026-12-28", timezone=self.tz,
                                   cutoff=self.start + 200)
        self.assertEqual(result["sessions"][0]["day_message_count"], 1)

    def test_non_conversational_and_blank_messages_do_not_create_user_thread(self):
        self.session("tool_only")
        self.message("tool_only", self.start + 10, "tool output", role="tool")
        self.message("tool_only", self.start + 20, "system note", role="system")
        self.message("tool_only", self.start + 30, "   \n  ", role="assistant")

        self.session("mixed")
        self.message("mixed", self.start + 40, "real prompt", role="user")
        self.message("mixed", self.start + 50, "tool receipt", role="tool")
        self.message("mixed", self.start + 60, "   ", role="assistant")

        result = self.run_collect()
        self.assertEqual(result["counts"]["user_thread"], 1)
        self.assertEqual(result["counts"]["metadata_only"], 1)

        by_id = {s["id"]: s for s in result["sessions"]}
        self.assertEqual(by_id["tool_only"]["day_message_count"], 0)
        self.assertEqual(by_id["tool_only"]["day_total_message_count"], 3)
        self.assertEqual(by_id["tool_only"]["day_tool_message_count"], 1)
        self.assertEqual(by_id["tool_only"]["messages"], [])

        mixed = by_id["mixed"]
        self.assertEqual(mixed["day_message_count"], len(mixed["messages"]))
        self.assertEqual(mixed["day_message_count"], 1)
        self.assertEqual(mixed["day_total_message_count"], 3)
        self.assertEqual(mixed["day_tool_message_count"], 1)

    def test_include_workers_and_targeted_session_with_tools(self):
        self.session("worker", source="subagent", start=self.start - 7200, last=self.start - 3600)
        self.message("worker", self.start + 10, "worker finding", role="assistant")
        self.message("worker", self.start + 20, "worker tool output", role="tool")

        self.session("excluded_s", source="local", start=self.start - 7200, last=self.start - 3600)
        self.message("excluded_s", self.start + 30, "excluded msg", role="user")
        self.message("excluded_s", self.start + 40, "excluded tool", role="tool")

        self.session("other", source="local")
        self.message("other", self.start + 50, "other msg", role="user")

        default_res = self.run_collect(exclude=["excluded_s"])
        default_by_id = {s["id"]: s for s in default_res["sessions"]}
        self.assertEqual(default_by_id["worker"]["messages"], [])
        self.assertEqual(default_by_id["excluded_s"]["messages"], [])

        workers_res = self.run_collect(include_workers=True)
        workers_by_id = {s["id"]: s for s in workers_res["sessions"]}
        self.assertEqual([m["content"] for m in workers_by_id["worker"]["messages"]], ["worker finding"])

        targeted_res = self.run_collect(
            exclude=["excluded_s"],
            sessions=["worker", "excluded_s"],
            include_tools=True,
        )
        self.assertEqual({s["id"] for s in targeted_res["sessions"]}, {"worker", "excluded_s"})
        targeted_by_id = {s["id"]: s for s in targeted_res["sessions"]}
        self.assertEqual(
            [m["role"] for m in targeted_by_id["worker"]["messages"]],
            ["assistant", "tool"],
        )
        self.assertEqual(
            [m["role"] for m in targeted_by_id["excluded_s"]["messages"]],
            ["user", "tool"],
        )

    def test_timestamps_chronological_sort_and_updated_at_fallback(self):
        alt_db = Path(self.temp.name) / "alt.db"
        with contextlib.closing(sqlite3.connect(alt_db)) as con:
            with con:
                con.executescript("""
                    CREATE TABLE sessions (id TEXT PRIMARY KEY, source TEXT, title TEXT,
                        started_at REAL, updated_at REAL, cwd TEXT, git_branch TEXT);
                    CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT,
                        role TEXT, content TEXT, timestamp REAL);
                """)
                con.execute(
                    "INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?, ?)",
                    ("late_start_early_msg", "local", "Second started",
                     self.start + 50, self.start + 500, "/tmp/work", "main"))
                con.execute(
                    "INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?, ?)",
                    ("early_start_late_msg", "local", "First started",
                     self.start - 5000, self.start + 900, "/tmp/work", "main"))
                con.execute(
                    "INSERT INTO messages(session_id,role,content,timestamp) VALUES (?,?,?,?)",
                    ("late_start_early_msg", "user", "morning note", self.start + 100))
                con.execute(
                    "INSERT INTO messages(session_id,role,content,timestamp) VALUES (?,?,?,?)",
                    ("early_start_late_msg", "user", "afternoon note", self.start + 800))

        result = collector.collect(alt_db, "2026-12-28", timezone=self.tz, cutoff=self.end + 1)
        self.assertEqual(
            [s["id"] for s in result["sessions"]],
            ["late_start_early_msg", "early_start_late_msg"],
        )
        first = result["sessions"][0]
        self.assertEqual(first["last_activity_at"], self.start + 500)
        self.assertIsNotNone(first["first_day_message_at"])
        self.assertIsNotNone(first["last_day_message_at"])
        self.assertEqual(first["first_day_message_at"], first["last_day_message_at"])

    def test_missing_required_schema_columns_raises(self):
        bad_db = Path(self.temp.name) / "bad.db"
        with contextlib.closing(sqlite3.connect(bad_db)) as con:
            with con:
                con.executescript("""
                    CREATE TABLE sessions (id TEXT PRIMARY KEY);
                    CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT);
                """)
        with self.assertRaises(ValueError):
            collector.collect(bad_db, "2026-12-28", timezone=self.tz, cutoff=self.end + 1)

    def test_future_date_raises(self):
        with self.assertRaises(ValueError):
            collector.collect(self.db, "2026-12-28", timezone=self.tz, cutoff=self.start - 1)

    def test_ticket_hints_lowercase_branch_title_and_ignored_prefixes(self):
        self.session(
            "hints",
            title="Investigate PROJ-99 edge case",
            cwd="/example/repo",
            git_branch="feat/task-42-fix-utf-8-and-sha-256",
        )
        self.message("hints", self.start + 10, "Working")
        hints = self.run_collect()["sessions"][0]["ticket_hints"]
        self.assertEqual(hints, ["PROJ-99", "TASK-42"])

    def test_cli_invalid_timezone_exits_cleanly(self):
        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as ctx:
                collector.main(["--db", str(self.db), "--date", "2026-12-28",
                                "--timezone", "Not/A_Real_Zone"])
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("Collection failed:", stderr.getvalue())

    def test_cli_requires_db_or_hermes_home(self):
        stderr = io.StringIO()
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as ctx:
                collector.main(["--date", "2026-12-28"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("HERMES_HOME", stderr.getvalue())

    def test_cli_hermes_home_and_output_permissions_and_no_overwrite(self):
        self.session("cli_s")
        self.message("cli_s", self.start + 10, "Delivered outcome")
        out_path = Path(self.temp.name) / "out.json"
        stdout = io.StringIO()
        with mock.patch.dict(os.environ, {"HERMES_HOME": self.temp.name}, clear=False), \
                mock.patch("sys.stdout", stdout):
            collector.main([
                "--date", "2026-12-28",
                "--timezone", self.tz,
                "--output", str(out_path),
            ])
        summary = json.loads(stdout.getvalue())
        self.assertEqual(summary["counts"]["user_thread"], 1)
        self.assertEqual(stat.S_IMODE(out_path.stat().st_mode), 0o600)
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["counts"]["user_thread"], 1)

        stderr = io.StringIO()
        with mock.patch.dict(os.environ, {"HERMES_HOME": self.temp.name}, clear=False), \
                mock.patch("sys.stderr", stderr):
            with self.assertRaises(SystemExit) as ctx:
                collector.main([
                    "--date", "2026-12-28",
                    "--timezone", self.tz,
                    "--output", str(out_path),
                ])
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("Collection failed:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
