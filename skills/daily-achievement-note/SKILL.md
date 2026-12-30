---
name: daily-achievement-note
description: Use when drafting daily achievements or learning notes.
---

# Daily achievement note

Turn a full day's conversation evidence into a compact personal Notion note that is useful for the next team daily.
Trigger for requests to summarize today's work, record daily achievements or learnings, prepare a daily update from threads, or update a daily Notion work note.
A request for a summary alone authorizes drafting, not publishing.

## Scope and dependencies

- Use the active Hermes profile's SQLite session store, not a capped recent-session picker.
- Use Python 3.9+ with standard-library SQLite and zoneinfo for collection.
- Use an authenticated Notion integration or the installed `ntn` CLI after inspecting its current help.
- Keep installation-specific page IDs, ticket hosts and profile paths in a private local configuration, not this shareable skill.
- Read `references/lessons.md` and `references/selection-criteria.md` before drafting.

## Workflow

1. **Establish the day and collect evidence.**
   Resolve the requested local date and timezone; use Europe/Helsinki unless the user requests another.
   For today/yesterday, use the current local clock; if interface dates conflict, ask rather than choosing silently.
   Resolve the active profile home from the runtime or HERMES_HOME; do not silently fall back to another profile.
   Run `python3 scripts/collect_threads.py --db <active-profile>/state.db --date YYYY-MM-DD --timezone Europe/Helsinki --exclude-session <current-id>` from this skill directory.
   Use `--output` only for private scratch artifacts, never for transcripts in this repository.
   Inspect the complete returned inventory, counts, message timestamps and ticket hints.
   Read `references/thread-collection.md` when a thread spans days, compressions, or schema versions.
   Exclude subagents from user-thread counts, but consult relevant worker/tool receipts to corroborate parent claims.
   If the current ID is unavailable, identify the summary thread manually before reporting counts.
   Record an evidence cutoff so activity after the collection is not implicitly covered.

2. **Find the destination and prior context.**
   Follow `references/notion-workflow.md` to discover the user's work-note page and the exact date section.
   Read existing Daily AI summary content and preceding dated notes, including manual notes outside that toggle.
   Start with three preceding dated entries, expanding when a candidate continues older work.
   Traverse all required paginated children; a missing first-page result does not mean absent.
   Ask only if destination or date interpretation remains ambiguous.
   Read Notion before drafting so already-recorded achievements are not repeated.
   If Notion is inaccessible, provide a provisional draft and explicitly state duplicate checking is incomplete; do not publish.

3. **Select and group outcomes.**
   Apply the selection criteria; synthesize related threads into outcomes rather than one bullet per thread.
   A branch or working directory containing a ticket key is a relevance hint, not proof of achievement or ownership.
   Prefer changes with delivery value and a concrete team handoff.
   Exclude learning, information checks, environment setup and pure test reruns from What I have done.
   Testing belongs only as supporting evidence or when it creates a reusable delivery artifact or removes a concrete blocker.
   Capture reusable knowledge separately under What I learn.
   Distinguish implemented, partially completed, deployed and unverified outcomes; do not upgrade one into another.
   Cross-check prior notes semantically: keep new progress on a repeated ticket, omit the unchanged achievement.
   Keep evidence IDs and the reason for every material exclusion privately outside the final note.

4. **Preview and revise.**
   Use `templates/daily-summary.md` and `references/notion-workflow.md` for real toggle and bullet blocks.
   Show the full proposed note, verified ticket hyperlinks, and material additions/removals relative to an existing summary.
   Aim for at most five top-level bullets in each section; use nested bullets to retain meaningful details.
   Include blockers under the relevant achievement rather than as disconnected activity.
   Do not pad empty sections with invented achievements or learnings.
   Wait for explicit approval of this draft; requested changes invalidate prior approval.

5. **Replace, verify and improve.**
   Re-read the destination immediately before writing; if it changed, reconcile and re-preview material changes.
   Replace only Daily AI summary under the approved date, preserving the date section and all surrounding notes.
   Prefer editing the existing toggle in place where supported.
   If replacement requires creating a new tree, create and read back the complete replacement before archiving the old summary.
   An uncertain write requires read reconciliation, not blind retry.
   Verify the exact title, nested toggles, all bullet text, ticket URLs and absence of duplicate summaries.
   Report the page link and verified outcome briefly; if incomplete, state precisely what remains.
   Capture reusable corrections using `references/self-evolution.md`.

## Pitfalls

- A latest-ten session browse can show mostly empty sessions and hide the morning's work.
- A session's last activity is discovery context, not proof that all its work happened on that day.
- The same achievement can appear in a parent, subagent, compression continuation and previous note.
- A ticket-prefixed branch can contain only research or an interrupted attempt.
- Fixture preparation may reuse existing items; do not describe all prepared items as newly created.
- Local implementation is not deployment, and mocked checks are not a live end-to-end journey.
- Markdown indentation or a triangle glyph is not a native Notion toggle.
- An existing summary must be considered before replacement; do not erase manual edits without previewing the change.

## Draft verification

Run `python3 -m unittest discover -s tests -v` for the collector's deterministic checks.
The three review scenarios in `references/review-cases.md` exercise editorial and Notion safety decisions without live writes.
A collector test does not validate Notion publication or editorial quality; review the actual draft with the user.
