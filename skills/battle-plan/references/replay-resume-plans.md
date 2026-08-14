# Replay- and resume-sensitive plans

When execution can resume by re-entering an operation, make the temporal contract explicit rather than leaving it implicit in a general invariant. Lock, as applicable:

- where resumed execution starts and which work repeats;
- that current state is read before branching or writing;
- what drift triggers reconfirmation and that this branch performs no write;
- that stable approval performs exactly one write;
- that reject, cancel, and follow-up paths perform no write;
- how duplicate or replayed resume requests avoid duplicate writes;
- any event or call ordering visible to consumers.

Use one combined sequence or state diagram when it communicates this ordering more precisely than prose or a table; do not add separate current/target diagrams. Name the tests for stable approval, drift, rejection, follow-up, duplicate resume, fresh-state reads, and contractual ordering. Run that replay-focused test group as a wave gate before dependent work.
