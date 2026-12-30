# Lessons Learned

Read this file before drafting a daily note. It stores generalized, reusable
corrections from real runs so future runs avoid repeating the same mistakes.

## How to maintain this file

- After a reviewed run, add or consolidate an entry only when a proven pitfall
  or correction should change future behavior.
- Keep one compact entry per lesson: **trigger/context + rule + why**.
- Generalize and anonymize before saving: strip employer, product, ticket IDs,
  tracker hosts, credentials, timestamps, transcript dumps, and completed-work logs.
- Route domain-specific learnings to the relevant domain skill rather than
  turning this file into an API handbook.
- Update `SKILL.md` when a lesson changes the actual procedure, and add a
  regression test in `tests/test_collect_threads.py` for deterministic collector defects.
- Do not modify another profile's installed skill or publish this repo unless asked.

---

## Coverage

- **Full-day DB scan vs. recent picker:** Query the complete local day in the active profile's SQLite DB rather than trusting a capped recent-session view, because empty sessions can hide substantive earlier work.
- **Message timestamps vs. session recency:** Attribute work using day-bounded message timestamps rather than a thread's latest activity, because threads can cross midnight or carry copied earlier outcomes.

## Selection

- **Outcomes vs. thread inventory:** Write delivery outcomes rather than a recap of threads, because pure learning, checks, and test reruns do not automatically constitute a daily achievement.
- **Created vs. reused artifacts:** Distinguish newly created preparation artifacts from reused ones, because a useful fixture set often mixes both.
- **Ticket hints vs. proof:** Use ticket hints from branches, directories, and titles to locate relevant work, not to admit it automatically, because ticket branches also hold research and interrupted attempts.

## Publication

- **Prior notes & existing summary first:** Read preceding dated notes and the current day's existing summary before drafting, because unchanged achievements and manual edits must not be silently duplicated or lost.
- **Approval & read-back verification:** Require approval of each complete material replacement and read back native Notion blocks after writing, because a Markdown preview is not proof of a successful write.
- **CLI subprocess stdin:** Run non-interactive `ntn api` subprocesses with stdin set to `subprocess.DEVNULL` unless deliberately supplying JSON, because inherited stdin can make a read request wait indefinitely for input.
- **Nested toggle publication:** Create the summary and its section toggles first, then append each section's bullets and nested bullets separately, because the complete tree can exceed a single append request's supported nesting depth. Read back every level and compare surrounding blocks before reporting success.
