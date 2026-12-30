#!/usr/bin/env python3
"""Collect complete local-day evidence without writing to Hermes state."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import Any
from zoneinfo import ZoneInfo

TICKET = re.compile(r"(?<![A-Z0-9])([A-Z][A-Z0-9]+-\d+)(?!\d)")


def day_bounds(date, timezone):
    day = dt.date.fromisoformat(date)
    tz = ZoneInfo(timezone)
    start = dt.datetime.combine(day, dt.time(), tz)
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(), tz)
    return start.timestamp(), end.timestamp()


def columns(connection, table):
    return {row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')}


def collect(db, date, timezone="Europe/Helsinki", exclude=(), cutoff=None,
            max_chars=4000):
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    path = Path(db).expanduser().resolve(strict=True)
    start, end = day_bounds(date, timezone)
    cutoff = dt.datetime.now(dt.timezone.utc).timestamp() if cutoff is None else cutoff
    upper = min(end, cutoff)
    tz = ZoneInfo(timezone)
    excluded = set(exclude)
    result = {"date": date, "timezone": timezone,
              "evidence_cutoff": dt.datetime.fromtimestamp(upper, tz).isoformat(),
              "counts": {}, "sessions": []}
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as con:
        con.row_factory = sqlite3.Row
        con.execute("BEGIN")
        sc, mc = columns(con, "sessions"), columns(con, "messages")
        if not {"id", "source"} <= sc or not {
                "id", "session_id", "timestamp", "role", "content"} <= mc:
            raise ValueError("Unsupported session store schema; inspect columns")
        active = "AND (active IS NULL OR active != 0)" if "active" in mc else ""
        rows = con.execute(f"""
            SELECT session_id, COUNT(*) AS n, MIN(timestamp) AS first,
                   MAX(timestamp) AS last
            FROM messages WHERE timestamp >= ? AND timestamp < ? {active}
            GROUP BY session_id
        """, (start, upper)).fetchall()
        evidence = {row["session_id"]: dict(row) for row in rows}
        for session in con.execute("SELECT * FROM sessions ORDER BY id"):
            s = dict(session)
            sid = s["id"]
            metadata = [s.get(key) for key in
                        ("started_at", "last_activity_at", "last_update", "updated_at", "ended_at")]
            metadata = [v for v in metadata if isinstance(v, (int, float))]
            overlaps = bool(metadata and min(metadata) < upper and max(metadata) >= start)
            if sid not in evidence and not overlaps:
                continue
            source = s.get("source") or "unknown"
            kind = ("excluded" if sid in excluded else "worker" if source == "subagent"
                    else "user_thread" if sid in evidence else "metadata_only")
            item: dict[str, Any] = {key: s.get(key) for key in
                    ("id", "title", "source", "parent_session_id", "cwd", "git_branch",
                     "started_at", "last_activity_at")}
            item.update(kind=kind, day_message_count=evidence.get(sid, {}).get("n", 0),
                        ticket_hints=sorted(set(TICKET.findall(
                            " ".join(str(s.get(k) or "") for k in ("git_branch", "cwd"))))),
                        messages=[])
            if kind == "user_thread":
                for row in con.execute(f"""
                    SELECT id, role, content, timestamp FROM messages
                    WHERE session_id = ? AND timestamp >= ? AND timestamp < ?
                    AND role IN ('user', 'assistant') {active} ORDER BY timestamp, id
                """, (sid, start, upper)):
                    text = row["content"] or ""
                    if not text.strip():
                        continue
                    message = dict(row)
                    message["content"] = text[:max_chars]
                    message["truncated"] = len(text) > max_chars
                    message["local_time"] = dt.datetime.fromtimestamp(row["timestamp"], tz).isoformat()
                    item["messages"].append(message)
            result["sessions"].append(item)
    result["sessions"].sort(key=lambda s: (s.get("started_at") or 0, s["id"]))
    result["counts"] = {kind: sum(s["kind"] == kind for s in result["sessions"])
                        for kind in ("user_thread", "worker", "metadata_only", "excluded")}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", help="Explicit active-profile state.db; otherwise HERMES_HOME/state.db")
    parser.add_argument("--date", required=True, help="Local YYYY-MM-DD")
    parser.add_argument("--timezone", default="Europe/Helsinki")
    parser.add_argument("--exclude-session", action="append", default=[])
    parser.add_argument("--max-chars", type=int, default=4000)
    parser.add_argument("--output", help="Private scratch JSON output; refuses overwrite")
    args = parser.parse_args()
    db = args.db
    if not db:
        home = os.environ.get("HERMES_HOME")
        if not home:
            parser.error("Pass --db or set active-profile HERMES_HOME; no default-profile fallback")
        db = str(Path(home) / "state.db")
    try:
        data = collect(db, args.date, args.timezone, args.exclude_session,
                       max_chars=args.max_chars)
        text = json.dumps(data, ensure_ascii=False, indent=2)
        if args.output:
            path = Path(args.output).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(text + "\n")
            print(json.dumps({"output": str(path.resolve()), "counts": data["counts"]}))
        else:
            print(text)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"Collection failed: {exc}\n")


if __name__ == "__main__":
    main()
