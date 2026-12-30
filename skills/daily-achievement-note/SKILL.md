---
name: daily-achievement-note
description: >
  Collect a full local day's Hermes session evidence, cross-check prior Notion
  notes, draft compact delivery achievements and reusable learnings, and update
  a native Notion toggle only after approval. Use when asked to summarize
  today's work, record daily achievements or learnings, prepare a daily update
  from threads, or update a daily Notion work note.
---

# Daily Achievement Note

Turn a full day's conversation evidence into a compact personal Notion note useful for the next team daily.
A request for a summary authorizes **drafting only**, never publishing.

## Scope and private config

- Read the active Hermes profile's SQLite `state.db` — never a capped recent-session picker.
- Requires Python 3.9+ with standard-library `sqlite3` and `zoneinfo`.
- Requires an authenticated Notion integration or the installed `ntn` CLI. Inspect `ntn --help`, `ntn pages --help`, and `ntn api --help` before assuming flags; never print saved credentials.
- Store installation-specific values in an optional private local config outside this shareable repo — default path `$HERMES_HOME/daily-achievement-note.json`:
  ```json
  {
    "page_id": "<notion-page-id>",
    "date_format": "YYYY-MM-DD",
    "timezone": "<IANA-timezone>",
    "ticket_url_templates": {"PROJ": "https://tracker.example.com/browse/{key}"}
  }
  ```
  Never commit real page IDs, tracker hosts, work notes, or business data into this skill.
- Read `LESSONS.md` before drafting.

## Workflow

### 1. Collect full-day evidence

- Resolve the requested local date and timezone from the user's request, private config, or the machine's local timezone. For *today*/*yesterday*, use the current local clock; if interface dates conflict, ask rather than guessing.
- Resolve the active profile home from the runtime or `HERMES_HOME`; never silently fall back to another profile.
- From this skill directory, run:
  ```bash
  python3 scripts/collect_threads.py --db <active-profile>/state.db --date YYYY-MM-DD --exclude-session <current-id>
  ```
  Add `--timezone <IANA-zone>` when overriding the local timezone. Use `--output <private-path>` only for private scratch files outside this repo (it writes with `0o600` permissions and refuses to overwrite).
- If the current session ID is unavailable, identify the summary thread manually before reporting counts.
- Record the returned `evidence_cutoff` so activity after collection is not implicitly covered.
- Apply cross-day and corroboration discipline:
  - Attribute work by day-bounded message timestamps, not session last-activity metadata. Keep `metadata_only` sessions for reconciliation, not in user-thread counts.
  - Inspect `parent_session_id` compression lineage conservatively before merging; compressed handoffs and copied prior summaries are context, not new completion evidence.
  - Exclude subagents (`worker`) from user-thread counts. When corroborating parent claims or inspecting truncated messages and tool receipts, re-run the collector with targeted flags (`--session <id> --include-tools`, `--include-workers`, or a higher `--max-chars`) instead of ad-hoc SQLite queries; protect credentials and unrelated business data.

### 2. Inspect Notion destination and prior context

- Verify authentication via a supported read/identity call. Reuse the verified private `page_id` when available, otherwise search Notion and inspect titles, parent context, date sections, and actual children.
- Always re-read the target page, the target date's existing `Daily AI summary`, manual notes outside that toggle, and at least three preceding dated entries (expanding when a candidate continues older work).
- Traverse all paginated children; a missing first-page result does not mean absent.
- Ask the user only when multiple plausible pages remain or date interpretation is ambiguous. If today's date section does not exist yet, continue drafting and flag date-section creation in the preview metadata for explicit approval.
- If Notion is inaccessible, produce a provisional draft that explicitly states duplicate checking is incomplete; do not publish.

### 3. Select and group outcomes

- **`What I have done`** — apply all five criteria as editorial judgment (not an automatic score):
  1. **Delivery contribution:** built or changed an artifact, reached a meaningful implementation milestone, or resolved a delivery blocker.
  2. **Daily-worthy:** the top-level bullet can be spoken in ~15 seconds and tells teammates what changed.
  3. **Concrete outcome:** states the capability or shared artifact now available, not commands run or time spent.
  4. **Honest state:** distinguishes implemented, partially completed, deployed, and unverified work using actual evidence; an unexecuted plan is not "implemented."
  5. **New progress:** cross-checks prior notes semantically; keeps new progress on a repeated ticket and omits unchanged achievements.
- Exclude pure learning, information checks, environment setup, and test reruns from `What I have done`. Include testing only as supporting evidence or when it creates a reusable artifact or removes a concrete blocker.
- Treat ticket hints (`git_branch`, `cwd`, `title`) as discovery clues only — resolve conflicting keys from messages, never assume today's git branch was yesterday's, and leave ticket keys plain when a URL cannot be verified.
- **`What I learn`** — keep reusable domain semantics, API constraints, design mechanisms, and lessons that change future decisions (state what to do differently next time). Qualify empirical observations by scope; exclude transient test totals, worktree paths, request ledgers, and routine commands. Route deep domain lessons to the relevant domain skill.
- **Writing style:**
  - Use action + outcome; group by outcome first and ticket second.
  - Aim for at most 5 top-level bullets per section; use nested bullets for safeguards, shared artifacts, blockers, or handoffs.
  - Keep evidence IDs and reasons for material exclusions privately outside the final note.
  - Do not pad empty sections with invented items.
- **Empty day:** if a day has zero qualifying achievements *and* zero learnings, report that clearly and skip creating an empty `Daily AI summary` toggle unless the user explicitly asks for one.

### 4. Preview and get approval

Show the **complete** proposed replacement (not just diffs or newly added bullets), verified ticket hyperlinks, and material additions/removals relative to any existing summary (explicitly noting manual edits or multiple summaries to consolidate).

In the preview below, triangles represent native Notion toggles, not literal characters to publish:

```markdown
- ▸ Daily AI summary
  - ▸ What I have done
    - [TASK-123](https://tracker.example.com/browse/TASK-123) — Implemented record workflow actions for controlled assistant writes.
      - Added state-drift safeguards and prepared reusable integration fixtures.
      - Remaining handoff: review the user-facing execution path before release.
  - ▸ What I learn
    - A submission request can record history without changing the record's state.
      - Re-read state and events instead of assuming the request completed the next workflow step.
```

Include a compact review-metadata block **outside** the note:
- Date, timezone, and `evidence_cutoff`.
- Full-day user-thread count (separate from workers, excluded, and metadata-only) and known coverage gaps.
- Destination page/date section, and whether this creates or replaces a summary (or creates the date section).
- Material additions, removals, and cross-day duplicates omitted.
- Unverified links or claims requiring resolution before approval.

Wait for explicit approval of this complete draft. Any requested edit invalidates prior approval.

### 5. Replace, verify, and self-evolve

- **Native Notion block shape:** preserve the page's date-section convention. Under that section, create a native `toggle` named `Daily AI summary` containing native `toggle` children named `What I have done` and `What I learn`. Use `bulleted_list_item` blocks (with optional nested `bulleted_list_item` children); never substitute numbered lists or tables. Format verified ticket links as rich-text objects:
  ```json
  {"type":"text","text":{"content":"TASK-123","link":{"url":"https://tracker.example.com/browse/TASK-123"}}}
  ```
- **Safe replacement:**
  - Locate the existing summary by exact title within the date boundary (handling both child-tree and sibling-heading layouts) and capture a private snapshot of its complete blocks and IDs.
  - Re-read the exact target immediately before writing. If it changed since preview, reconcile and obtain renewed approval for material changes. If approved content already matches, report no change without writing.
  - Replace only `Daily AI summary`, preserving the date section and all surrounding notes. Prefer in-place edits where supported.
  - If recreating requires a new tree, build and read back the complete replacement (respecting API nesting, pagination, rate, and payload limits) before archiving the old tree, keeping the snapshot until verified.
  - On uncertain responses, read the destination to reconcile before doing anything else — never blindly retry. On partial failure, report the exact resulting state without claiming atomic replacement.
- **Read-back verification:** read all children back and verify a single `Daily AI summary`, both section toggles, nested bullets, all approved text and ticket URLs, and unchanged surrounding notes. Report the page link and verified outcome briefly.
- **Self-evolve:** if the run surfaced a reusable correction or proven pitfall, update `LESSONS.md` using the format and anonymization rules in its header.

## Pitfalls

- **Capped recent-session views** often surface mostly empty sessions and hide earlier substantive work.
- **Latest-activity metadata** is discovery context only, not proof that a thread's work occurred on that day.
- **Duplicate evidence sources:** the same outcome can appear in a parent, subagent, compression continuation, and prior note.
- **Ticket-prefixed branches** may contain only research, setup, or an interrupted attempt.
- **Reused preparation artifacts:** fixture setup often mixes newly created and reused items; do not claim all of them are new.
- **Overstating verification:** local implementation is not deployment, and mocked checks are not a live end-to-end journey.
- **Fake toggles:** Markdown indentation or a triangle glyph is not a native Notion toggle.
- **Clobbering manual edits:** always inspect and preview the existing summary before replacing it.

## Verification

From `skills/daily-achievement-note/`, run `python3 -m unittest discover -s tests -v` for deterministic collector checks.
Passing collector tests does not validate live Notion publication or editorial quality — review the actual draft with the user.
