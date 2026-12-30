# What belongs in the note

## What I have done

Use these five criteria as editorial judgment, not a score that automatically admits every ticket thread.

1. Delivery contribution: built or changed an artifact, completed a meaningful implementation milestone, or resolved a delivery blocker.
2. Daily-worthy: the main bullet can be spoken in about fifteen seconds and tells teammates what changed.
3. Concrete outcome: explain the capability or shared artifact now available, not commands run or time spent.
4. Honest state: distinguish completed work, partial progress, risks and remaining handoffs using actual evidence.
5. New progress: the outcome adds to prior daily notes rather than repeating already-recorded work.

Ticket context strengthens relevance only after the work meets these criteria.
Extract ticket hints from the recorded branch and cwd, then inspect messages to resolve conflicting keys.
Do not run today's Git branch lookup and assume it was yesterday's branch.
Use an existing verified ticket link or a verified configured tracker URL template.
Leave the key plain when a URL cannot be verified; do not invent a host.

## What I learn

- Keep reusable domain semantics, API constraints, design mechanisms and lessons that will change future decisions.
- State the implication: what should I do differently next time?
- Qualify empirical observations by scope; one observed state transition is not a universal API guarantee.
- Exclude transient test totals, worktree paths, request ledgers and ordinary command usage.
- Keep detailed domain lessons in the domain skill rather than turning this daily-note skill into an API handbook.

## Writing

Use an action plus outcome: "Implemented record approval actions so the assistant can prepare controlled workflow changes."
Use nested bullets for meaningful safeguards, shared artifacts, blockers or handoffs.
Do not make every implementation detail its own achievement.
A concrete partial milestone is worth noting; an unexecuted plan is not "implemented."
Group by outcome first and ticket second; a repeated ticket may contain several distinct deliverables.
Omit empty sections' bullets, leaving the agreed section toggle intact.
