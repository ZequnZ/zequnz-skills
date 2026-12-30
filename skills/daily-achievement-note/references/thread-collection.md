# Complete daily thread collection

## Source and boundary

The canonical store is state.db inside the active Hermes profile home.
Inspect SQLite table columns at runtime; versions differ.
Open it with mode=ro and use a consistent read transaction.
Do not mutate the store or read config credentials.

Use a half-open local calendar-day interval: start <= message timestamp < next local midnight.
Build each midnight in the named timezone so daylight-saving days can be 23 or 25 hours.
Discover sessions by messages in that interval and by overlapping start/last-update metadata.
Metadata-only candidates are visible for reconciliation, not counted as user threads with evidence.
The real column may be last_activity_at; `last_active` is a session-search presentation field, not a guaranteed SQLite column.
The collector caps a current day's upper boundary at its collection timestamp.

## Cross-day and repeated evidence

Keep the day's message IDs and timestamps separate from surrounding context.
Use earlier messages only to understand incremental progress; do not assign the entire thread to its last day.
Group known parent_session_id compression lineage conservatively and inspect it before merging distinct work streams.
A parent link does not alone prove duplicate achievement; compare actual content.
Exclude inactive or rewound messages when the schema exposes active=0.
Compressed handoffs and copied prior summaries are context, not new completion evidence.
Treat tool outputs as corroboration only; protect credentials and unrelated business data when inspecting them.

The collector returns discovery metadata and bounded user/assistant text, not an editorial summary.
Its text truncation is explicit; retrieve the exact message or tool receipt for any claim whose evidence was cut off.
Count with code; report user threads separately from workers, current-summary exclusions and metadata-only candidates.
Never claim that a sample of recent threads exhausts the day.
