---
name: agent-ready-implementation-plan
description: Write a self-contained, dispatch-ready software implementation plan after design alignment is complete. Use when an AI orchestrator and implementation subagents will execute the plan.
---

# Agent-Ready Implementation Plan

An implementation plan is a **self-contained execution specification for an AI orchestrator**. It lets the orchestrator and delegated agents implement without rediscovering design, scope, order, ownership, or verification.

This workflow starts after design alignment is complete. If an implementation decision remains unresolved, continue research or return to alignment. A finished plan contains implementation work, not open questions or experiments whose verdict could change the design.

Use this inclusion test:

> Include content only when it helps an implementation agent choose the correct change, helps the orchestrator schedule or verify work, or preserves a constraint that prevents a wrong implementation.

## Workflow

### 1. Establish the verified baseline

Read the project's instructions and relevant implementation paths before drafting.

Verify:

- current branch, working-tree state, and baseline commit;
- the resolved alignment/design record;
- definitions and every relevant caller or consumer of changed symbols;
- neighboring code that establishes project conventions;
- tests and fixtures that encode current behavior;
- exact test, lint, typecheck, build, migration, and generation commands;
- cross-repo or external consumers of changed contracts.

Use current official documentation for version-sensitive libraries and APIs. Run a baseline verification command when the environment permits it. Record the exact command and observed result; never present an expected result as observed.

**Done when:** every path, symbol, command, and compatibility surface named in the plan is grounded in inspected code, project instructions, or verified documentation.

### 2. Retire uncertainty before authoring

Run both design-changing spikes and implementation-confirming probes during alignment or planning research, before writing the plan. Fold their verified verdicts and evidence into the plan as locked facts.

If an unknown would change the design, return to alignment. If it can only be observed at runtime but does not reopen design, specify one deterministic guard and expected behavior in the implementation and tests.

**Done when:** the plan contains no “spike decides,” unresolved branch, default-unless-overridden question, or agent-owned design choice.

### 3. Make the plan self-contained

The executor must not need to open the alignment record. Link it for provenance, then copy every locked decision, rationale, contract, example, and invariant whose omission could cause guessing or the wrong mechanism.

Do not copy exhaustive option history merely for review. Prefer compact locked contracts with stable IDs (`C1`, `C2`, …) that tasks can cite. Include normative code or payload examples only when an exact schema, signature, boundary, or unfamiliar pattern is clearer than prose.

For every shared surface, state the compatibility/breaking-change verdict and required handling or proof. Check wire schemas, persistence and reload, generated clients, rollout order, configuration, migrations, documentation, and separate consumers as applicable.

**Done when:** an implementation agent can execute correctly from the plan alone; references are provenance, not prerequisites.

### 4. Build the code map and execution graph

Use `templates/plan-template.md` as the output skeleton. Centralize exact paths and symbols in the code map so tasks stay terse.

Organize work as **Phase → Wave → Task**:

- **Phase** — a coherent delivery objective or risk boundary.
- **Wave** — work safe to run concurrently after the previous wave's gate passes.
- **Task** — one bounded implementation assignment with one writer for every owned file.

Use progressive detail:

- the phase heading states the objective;
- the wave heading states dependencies, parallel or serial execution, file-ownership boundaries, and one wave gate;
- each task checkbox states its ID, owner (`subagent` or `parent`), exact paths and symbols, change, applicable contract IDs, tests, and exact targeted verification in one compact unit.

Do not repeat separate `Owner`, `Depends on`, `Owns`, `Implement`, and `Done when` blocks when the hierarchy already carries that information. Add task-specific prose only for a genuinely non-obvious constraint. A task should fit one bounded agent run; split independent deliverables or work whose verification depends on unrelated changes.

#### Decide whether to delegate

Delegate when all are true:

1. at least two implementation tasks have disjoint write ownership;
2. each task has a bounded objective and local verification command;
3. neither task requires a new design decision;
4. coordination costs less than the parent context saved.

For a qualifying plan, delegation is required rather than advisory. Keep work parent-owned when it is one small task, proposed workers overlap on files or symbols, correctness needs a tight cross-boundary edit-test-debug loop, or the work is shared-file wiring, final integration, or full-suite verification.

Put independent tasks in the same wave. Put overlapping writers and consumers of unverified outputs in later waves. Assign shared integration files to one later task or the parent. The parent inspects artifacts and diffs, then runs the wave gate before dispatching dependents.

State the delegation decision even for a parent-only plan.

**Done when:** every in-scope change belongs to exactly one task; concurrent tasks have disjoint write ownership; every dependency is represented by wave order; each task and wave has an exact verification gate.

### 5. Use visualization only for execution value

Start with the most precise compact representation: code map, contract or field table, dependency list, or checklist. Add Mermaid only when the executor would otherwise need to mentally simulate a relationship that affects implementation or order.

A diagram earns its place when, for example:

- control crosses services or processes and event order matters;
- a state machine has retries, interrupts, replay, rollback, or invalid transitions;
- dependency topology is not clear from the wave list;
- entity relationships determine migration, ownership, or deletion order;
- current and target flows differ in a way likely to cause edits on the wrong path.

Prefer a table or list for paths and symbols, field mappings, compatibility verdicts, linear steps, ownership, tests, and commands. Every diagram must be cited by a contract, invariant, or task. If removing it would not change implementation behavior, omit it. Current-state and target-state diagrams are never mandatory as a pair.

#### Replay- and resume-sensitive flows

When execution can resume by re-entering an operation, make the temporal contract explicit rather than leaving it implicit in a general invariant. Lock, as applicable:

- where resumed execution starts and which work repeats;
- that current state is read before branching or writing;
- what drift triggers reconfirmation and that this branch performs no write;
- that stable approval performs exactly one write;
- that reject, cancel, and follow-up paths perform no write;
- how duplicate or replayed resume requests avoid duplicate writes;
- any event or call ordering visible to consumers.

Use one combined sequence or state diagram when it communicates this ordering more precisely than prose or a table; do not add separate current/target diagrams. Name the tests for stable approval, drift, rejection, follow-up, duplicate resume, fresh-state reads, and contractual ordering. Run that replay-focused test group as a wave gate before dependent work.

### 6. Write exact gates

Specify:

- targeted verification in every task;
- one parent-run gate per wave before dependent dispatch, including artifact and diff inspection;
- final full-suite, lint, typecheck, build, generation, and migration checks that apply;
- manual or external verification that cannot be automated, or explicitly state that none is required;
- plausible implementation or operational risks with prevention, detection, and rollback.

Use the project's real commands and required environment variables, not generic template commands.

The plan file is the durable progress record. During execution, the orchestrator mirrors task IDs into its live todo mechanism. Workers report evidence; the parent verifies it and alone marks task checkboxes complete with concise result notes. Workers do not edit the shared plan file.

### 7. Run the authoring gate

Before returning the plan, verify all of the following:

- [ ] No unresolved implementation decision, proposed choice, or research task remains.
- [ ] The plan is self-contained; source records are not execution prerequisites.
- [ ] Every named file and symbol exists, or is explicitly marked new.
- [ ] Every in-scope change maps to exactly one task.
- [ ] Concurrent tasks have disjoint write ownership.
- [ ] The delegation decision follows the rubric and is explained.
- [ ] Every task has an exact targeted verification command.
- [ ] Every dependent wave has a parent-run artifact/diff and verification gate.
- [ ] Compatibility, breaking changes, migrations, configuration, docs, and consumers are accounted for.
- [ ] Final verification and done conditions are objective.
- [ ] Every diagram passes the execution-value test.
- [ ] Replay/resume plans lock the temporal contract and include the replay-focused test matrix and wave gate.
- [ ] No empty boilerplate section or fabricated alternative remains.

Save to the project's existing implementation-plan directory. If none exists, use `development_docs/implementation-plan/<topic>-impl-plan.md`. Keep the filename about the capability, not the planning activity.

## Pitfalls

- **Planning before alignment.** An implementation plan is not where implementation agents decide architecture.
- **Making references prerequisites.** Provenance links do not excuse omitting a contract or invariant the executor needs.
- **Verbose task forms.** Put shared context in contracts and the code map; put dependency and ownership information at wave level; keep task lines compact.
- **Artificial decomposition.** Delete unused template tasks, waves, and phases instead of forcing a small change into them.
- **Parallelizing by logic while ignoring file overlap.** One file has one writer per wave.
- **Forcing delegation.** A tiny or tightly coupled change is cheaper and safer parent-owned.
- **Leaving delegation optional when the rubric passes.** Safe independent work should be delegated to protect parent context and cost.
- **Decorative Mermaid.** A diagram that no task or invariant relies on is output-token waste.
- **Vague verification.** “Run tests” is not a gate; use the exact command and scope.
- **Unverified safety language.** Prove claims such as “low risk,” “compatible,” and “the API supports this” before publication.
- **Stale locked decisions.** When alignment changes, sweep contracts, examples, compatibility, tasks, tests, risks, and references for the rejected mechanism.
