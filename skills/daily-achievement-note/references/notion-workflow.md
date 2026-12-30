# Notion discovery and safe replacement

## Resolve the target

1. Inspect available Notion tools or run `ntn --help`, `ntn pages --help` and `ntn api --help` before assuming flags.
2. Check authentication through the integration's supported identity/read operation; never print saved credentials.
3. Search for the user's work-note page, then inspect titles, parent context, date sections and actual children.
4. Reuse a verified private destination record when available, but re-read the page and date section every run.
5. Ask the user to choose only when multiple plausible pages remain or a date section is missing and creation is not authorized.

Keep discovered page IDs, date-format conventions and ticket URL templates in private local configuration outside the shareable repo.
Do not copy actual work notes, business data or tracker hosts into this skill's references.
Read preceding dated entries and manual notes on the target date for semantic duplicate checks.
Revisit older entries when a continuing item needs more context.

## Native block shape

- The date section uses the page's existing convention; preserve it.
- Beneath that section create a native `toggle` named `Daily AI summary`.
- Its children are native `toggle` blocks named `What I have done` and `What I learn`.
- Each section contains `bulleted_list_item` blocks; those may have nested `bulleted_list_item` children.
- Ticket text is a rich-text text object whose `text.link.url` contains the verified ticket URL.
- Other note content remains bullets; do not substitute numbered lists or tables.

Example ticket fragment, using a fictional tracker host only for illustration:
`{"type":"text","text":{"content":"TASK-123","link":{"url":"https://tracker.example.com/browse/TASK-123"}}}`
The real URL must be verified before writing.
Markdown preview notation describes this shape; it does not create native Notion toggles.

## Replacement protocol

Find the existing summary by exact title within the correct date boundary, not anywhere on the page.
Traverse the date's actual child tree, or its sibling range if dates are headings without children.
Take a private snapshot of its complete blocks and record the page/date/summary IDs for the approved draft.
If several summaries exist, include consolidation in the preview rather than silently archiving them.
Merge useful existing content into the full-day draft; explain intentional removals, especially manual edits.
Require approval of the complete replacement, not only newly added bullets.

Re-read the exact target immediately before publication.
If the snapshot differs, reconcile and obtain approval again for material changes.
Follow the installed integration's verified API for block edits; do not guess CLI invocation or nesting limits.
When native API nesting limits require several calls, create the root and section toggles first, then attach bullet trees by returned IDs.
Honor API pagination, rate and payload limits without dropping blocks.
If creating a replacement, verify it before archiving the old tree and retain the private snapshot until the operation is complete.
On uncertain responses, read the destination to reconcile whether creation occurred.
On partial failure, state the resulting state; do not claim atomic replacement or repeatedly create duplicate toggles.

Read back all children after writing.
Check one Daily AI summary, both section titles, nested bullets, all approved content, links and unchanged surrounding notes.
If the approved content already matches, report no change rather than performing unnecessary writes.
