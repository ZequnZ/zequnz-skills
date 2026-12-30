#!/usr/bin/env python3
"""Collect complete local-day evidence without writing to Hermes state."""
import argparse
import contextlib
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import Any, Iterable, Optional, Tuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

TICKET = re.compile(r"(?<![A-Z0-9])([A-Z][A-Z0-9]+-\d+)(?!\d)")
BRANCH_TICKET = re.compile(r"(?<![a-z0-9])([a-z][a-z0-9]{1,9}-\d+)(?!\d)")
IGNORED_TICKET_PREFIXES = frozenset({
    "UTF", "SHA", "MD", "HTTP", "HTTPS", "TLS", "SSL", "AES", "RSA",
    "ISO", "RFC", "NODE", "PYTHON", "GPT", "ES",
})
METADATA_TIME_KEYS = ("started_at", "last_activity_at", "last_update", "updated_at", "ended_at")
LAST_ACTIVITY_KEYS = ("last_activity_at", "last_update", "updated_at", "ended_at")


def resolve_timezone(tz_name: Optional[str] = None) -> Tuple[str, dt.tzinfo]:
    if tz_name is not None:
        return tz_name, ZoneInfo(tz_name)
    env_tz = os.environ.get("TZ", "").lstrip(":").strip()
    if env_tz:
        try:
            return env_tz, ZoneInfo(env_tz)
        except (ZoneInfoNotFoundError, ValueError):
            pass
    try:
        localtime = os.path.realpath("/etc/localtime")
        if "zoneinfo/" in localtime:
            candidate = localtime.split("zoneinfo/", 1)[1]
            if candidate:
                return candidate, ZoneInfo(candidate)
    except (OSError, ZoneInfoNotFoundError, ValueError):
        pass
    local_tz = dt.datetime.now().astimezone().tzinfo
    if local_tz is None:
        return "UTC", dt.timezone.utc
    name = dt.datetime.now(local_tz).tzname() or str(local_tz)
    return name, local_tz


def day_bounds(date: str, timezone: Optional[str] = None) -> Tuple[float, float]:
    day = dt.date.fromisoformat(date)
    _, tz = resolve_timezone(timezone)
    start = dt.datetime.combine(day, dt.time(), tz)
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(), tz)
    return start.timestamp(), end.timestamp()


def columns(connection: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')}


def extract_ticket_hints(session: dict[str, Any]) -> list[str]:
    hints = set(TICKET.findall(" ".join(
        str(session.get(key) or "") for key in ("git_branch", "cwd", "title"))))
    branch = str(session.get("git_branch") or "")
    for match in BRANCH_TICKET.findall(branch):
        normalized = match.upper()
        prefix = normalized.split("-", 1)[0]
        if prefix not in IGNORED_TICKET_PREFIXES:
            hints.add(normalized)
    return sorted(hints)


def collect(db: Any, date: str, timezone: Optional[str] = None,
            exclude: Iterable[str] = (), cutoff: Optional[float] = None,
            max_chars: int = 4000, sessions: Optional[Iterable[str]] = None,
            include_workers: bool = False, include_tools: bool = False) -> dict[str, Any]:
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    path = Path(db).expanduser().resolve(strict=True)
    tz_label, tz = resolve_timezone(timezone)
    day = dt.date.fromisoformat(date)
    start = dt.datetime.combine(day, dt.time(), tz).timestamp()
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(), tz).timestamp()
    cutoff = dt.datetime.now(dt.timezone.utc).timestamp() if cutoff is None else cutoff
    if cutoff < start:
        raise ValueError(f"Requested date {date} starts after evidence cutoff")
    upper = min(end, cutoff)
    excluded = set(exclude)
    target_sessions = set(sessions) if sessions else None
    roles = ("user", "assistant", "tool") if include_tools else ("user", "assistant")
    role_placeholders = ",".join("?" for _ in roles)
    result: dict[str, Any] = {
        "date": date,
        "timezone": tz_label,
        "evidence_cutoff": dt.datetime.fromtimestamp(upper, tz).isoformat(),
        "counts": {},
        "sessions": [],
    }
    sortable: list[Tuple[Tuple[float, str], dict[str, Any]]] = []
    with contextlib.closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as con:
        con.row_factory = sqlite3.Row
        con.execute("BEGIN")
        sc, mc = columns(con, "sessions"), columns(con, "messages")
        if not {"id", "source"} <= sc or not {
                "id", "session_id", "timestamp", "role", "content"} <= mc:
            raise ValueError("Unsupported session store schema; inspect columns")
        active = "AND (active IS NULL OR active != 0)" if "active" in mc else ""
        con.create_function(
            "is_nonblank", 1,
            lambda value: 1 if value is not None and str(value).strip() else 0,
            deterministic=True,
        )
        conv_expr = "role IN ('user', 'assistant') AND is_nonblank(content)"
        rows = con.execute(f"""
            SELECT
                session_id,
                COUNT(*) AS total_n,
                SUM(CASE WHEN {conv_expr} THEN 1 ELSE 0 END) AS conv_n,
                SUM(CASE WHEN role = 'tool' THEN 1 ELSE 0 END) AS tool_n,
                MIN(timestamp) AS first_any,
                MAX(timestamp) AS last_any,
                MIN(CASE WHEN {conv_expr} THEN timestamp END) AS first_conv,
                MAX(CASE WHEN {conv_expr} THEN timestamp END) AS last_conv
            FROM messages
            WHERE timestamp >= ? AND timestamp < ? {active}
            GROUP BY session_id
        """, (start, upper)).fetchall()
        evidence = {row["session_id"]: dict(row) for row in rows}
        for session in con.execute("SELECT * FROM sessions ORDER BY id"):
            s = dict(session)
            sid = s["id"]
            if target_sessions is not None and sid not in target_sessions:
                continue
            metadata = [s.get(key) for key in METADATA_TIME_KEYS]
            metadata = [v for v in metadata if isinstance(v, (int, float))]
            overlaps = bool(metadata and min(metadata) < upper and max(metadata) >= start)
            ev = evidence.get(sid)
            has_any = bool(ev and ev["total_n"] > 0)
            has_conv = bool(ev and ev["conv_n"] > 0)
            if target_sessions is None and not has_any and not overlaps:
                continue
            source = s.get("source") or "unknown"
            kind = ("excluded" if sid in excluded
                    else "worker" if source == "subagent"
                    else "user_thread" if has_conv
                    else "metadata_only")
            first_ts = (ev["first_conv"] if ev and ev["first_conv"] is not None
                        else ev["first_any"] if ev else None)
            last_ts = (ev["last_conv"] if ev and ev["last_conv"] is not None
                       else ev["last_any"] if ev else None)
            last_activity = next(
                (s.get(key) for key in LAST_ACTIVITY_KEYS if s.get(key) is not None), None)
            item: dict[str, Any] = {
                key: s.get(key) for key in (
                    "id", "title", "source", "parent_session_id", "cwd", "git_branch",
                    "started_at")
            }
            item.update(
                last_activity_at=last_activity,
                kind=kind,
                day_message_count=ev["conv_n"] if ev else 0,
                day_total_message_count=ev["total_n"] if ev else 0,
                day_tool_message_count=ev["tool_n"] if ev else 0,
                first_day_message_at=(
                    dt.datetime.fromtimestamp(first_ts, tz).isoformat()
                    if first_ts is not None else None),
                last_day_message_at=(
                    dt.datetime.fromtimestamp(last_ts, tz).isoformat()
                    if last_ts is not None else None),
                ticket_hints=extract_ticket_hints(s),
                messages=[],
            )
            should_fetch = (
                kind == "user_thread"
                or (include_workers and kind == "worker")
                or (target_sessions is not None and sid in target_sessions)
            )
            if should_fetch:
                for row in con.execute(f"""
                    SELECT id, role, content, timestamp FROM messages
                    WHERE session_id = ? AND timestamp >= ? AND timestamp < ?
                    AND role IN ({role_placeholders}) {active}
                    ORDER BY timestamp, id
                """, (sid, start, upper, *roles)):
                    text = row["content"] or ""
                    if not text.strip():
                        continue
                    message = dict(row)
                    message["content"] = text[:max_chars]
                    message["truncated"] = len(text) > max_chars
                    message["local_time"] = dt.datetime.fromtimestamp(
                        row["timestamp"], tz).isoformat()
                    item["messages"].append(message)
            sort_ts = first_ts if first_ts is not None else (s.get("started_at") or 0)
            sortable.append(((sort_ts, sid), item))
    sortable.sort(key=lambda pair: pair[0])
    result["sessions"] = [item for _, item in sortable]
    result["counts"] = {
        kind: sum(s["kind"] == kind for s in result["sessions"])
        for kind in ("user_thread", "worker", "metadata_only", "excluded")
    }
    return result


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", help="Explicit active-profile state.db; otherwise HERMES_HOME/state.db")
    parser.add_argument("--date", required=True, help="Local YYYY-MM-DD")
    parser.add_argument("--timezone", default=None, help="IANA timezone; defaults to local system timezone")
    parser.add_argument("--exclude-session", action="append", default=[])
    parser.add_argument("--session", action="append", default=[],
                        help="Inspect only the specified session ID(s) for targeted corroboration")
    parser.add_argument("--include-workers", action="store_true",
                        help="Populate messages for worker (subagent) sessions")
    parser.add_argument("--include-tools", action="store_true",
                        help="Include tool messages alongside user/assistant messages")
    parser.add_argument("--max-chars", type=int, default=4000)
    parser.add_argument("--output", help="Private scratch JSON output; refuses overwrite")
    args = parser.parse_args(argv)
    db = args.db
    if not db:
        home = os.environ.get("HERMES_HOME")
        if not home:
            parser.error("Pass --db or set active-profile HERMES_HOME; no default-profile fallback")
        db = str(Path(home) / "state.db")
    try:
        data = collect(
            db,
            args.date,
            args.timezone,
            args.exclude_session,
            max_chars=args.max_chars,
            sessions=args.session or None,
            include_workers=args.include_workers,
            include_tools=args.include_tools,
        )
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
    except (ValueError, KeyError, ZoneInfoNotFoundError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"Collection failed: {exc}\n")


if __name__ == "__main__":
    main()
