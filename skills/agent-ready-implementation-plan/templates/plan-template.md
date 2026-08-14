# Plan: <Feature>

**Execution contract:** Implement this plan as written; all implementation decisions are resolved.
**Source alignment:** `<path>` (provenance only; this plan is self-contained)
**Baseline:** `<branch> @ <commit>; <exact command> → <observed result>`

> Adapt this skeleton to the work. Delete unused tasks, waves, phases, and conditional sections; never create work to fill the template.

## 1. Outcome

<!-- 3–6 observable statements describing what will be true when complete. -->

-

## 2. Scope

**In:**
-

**Out:**
-

## 3. Locked contracts and invariants

| ID | Contract / invariant | Implementation consequence |
|---|---|---|
| C1 | | |

## 4. Code map

| Area | Paths / symbols | Change |
|---|---|---|
| | | |

## 5. Compatibility and breaking changes

| Surface | Breaking? | Required handling / proof |
|---|---|---|
| | Yes / No | |

## 6. Execution graph

### Delegation decision

<!-- Delegated because the rubric passes / parent-only because it does not. -->

### Phase 1 — <delivery objective>

#### Wave 1.1 — <parallel or serial; ownership boundary>

**Parent gate:** inspect task artifacts/diffs, then run `<commands/evidence required before the next wave>`.

- [ ] **T1 [subagent|parent]** `<paths/symbols>` — <change, applicable contract IDs, and tests>. Verify: `<exact targeted command>`.
- [ ] **T2 [subagent|parent]** `<paths/symbols>` — <change, applicable contract IDs, and tests>. Verify: `<exact targeted command>`.

#### Wave 1.2 — <depends on Wave 1.1 gate>

**Parent gate:** inspect task artifacts/diffs, then run `<commands/evidence required before the next phase>`.

- [ ] **T3 [parent]** `<paths/symbols>` — <integration or shared-file change and tests>. Verify: `<exact targeted command>`.

## 7. Final verification

- [ ] All targeted task and parent-run wave gates recorded above are green.
- [ ] `<exact full test command>`
- [ ] `<exact lint/typecheck/build/generation commands that apply>`
- [ ] <manual/external verification, or explicitly state none>
- [ ] Final diff matches scope and every locked contract.

## 8. Risks and rollback

| Risk | Prevention / detection | Rollback / recovery |
|---|---|---|
| | | |

## 9. Done when

- [ ] Every task is checked with a parent-verified result note.
- [ ] Final verification is green with no unexplained regression.
- [ ] Compatibility, documentation, migration, and configuration obligations are complete.

## Conditional: Normative contract examples

<!-- Include only exact wire/schema/signature examples whose omission could cause a wrong implementation. Delete this section when unnecessary. -->

## Conditional: Execution-relevant visualization

<!-- Add Mermaid only when a contract, invariant, or task depends on a non-obvious flow, state machine, or topology. Delete this section when unnecessary. -->

## References

<!-- Provenance and verified evidence; execution must not depend on opening these. -->
-
