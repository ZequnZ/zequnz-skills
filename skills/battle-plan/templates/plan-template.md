# Plan: <Feature>

**Execution contract:** Implement this plan as written; all implementation decisions are resolved.
**Source alignment:** `<path>` (provenance only; this plan is self-contained)
**Baseline:** `<branch> @ <commit>`
**Baseline verification:** `<command> → <observed result>`
<!-- If blocked: `<command>` not run — <specific reason and resulting limitation>. -->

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

<!-- Conditional: include only exact wire/schema/signature examples whose omission could cause a wrong implementation. Delete this block when unnecessary. -->

## 4. Code map

| Area | Paths / symbols | Change |
|---|---|---|
| | | |

## 5. Compatibility and breaking changes

| Surface | Breaking? | Required handling / proof |
|---|---|---|
| | Yes / No | |

<!-- If no external/shared compatibility surface is touched, replace the table with: "No external/shared compatibility surface." -->

## 6. Execution graph

<!-- Every modified or new file has one task owner; read-only context may be shared. -->

### Delegation decision

<!-- Delegated because the rubric passes / parent-only because it does not. -->

<!-- Conditional: add Mermaid only when a contract, invariant, or task depends on a non-obvious flow, state machine, or topology. Delete this block when unnecessary. -->

<!-- Branch A — small, parent-only, or tightly coupled work. Use direct tasks, no phase/wave headings. Delete Branch B if you use this. -->

- [ ] **T1 [parent]** `<paths/symbols>` — <change, applicable contract IDs, and tests>. Verify: `<exact targeted command>`.

<!-- Branch B — non-trivial, dependency-rich, or delegated work. Use Phase → Wave → Task, keeping only levels that encode a real boundary. Delete Branch A if you use this. -->

### Phase 1 — <delivery objective>

#### Wave 1.1 — <parallel or serial; ownership boundary>

**Parent gate:** inspect task artifacts/diffs, then run `<commands/evidence required before the next wave>`.

- [ ] **T1 [subagent|parent]** `<paths/symbols>` — <change, applicable contract IDs, and tests>. Verify: `<exact targeted command>`.
- [ ] **T2 [subagent|parent]** `<paths/symbols>` — <change, applicable contract IDs, and tests>. Verify: `<exact targeted command>`.

#### Wave 1.2 — <depends on Wave 1.1 gate>

**Parent gate:** inspect task artifacts/diffs, then run `<commands/evidence required before the next phase>`.

- [ ] **T3 [parent]** `<paths/symbols>` — <integration or shared-file change and tests>. Verify: `<exact targeted command>`.

## 7. Risks and rollback

| Risk | Prevention / detection | Rollback / recovery |
|---|---|---|
| | | |

<!-- If there is no material rollback beyond reverting this change, replace the table with: "No material rollback beyond reverting this additive code change." -->

## 8. Final verification / done when

- [ ] All targeted task and parent-run wave gates recorded above are green.
- [ ] `<exact full test command>`
- [ ] `<exact lint/typecheck/build/generation commands that apply>`
- [ ] <manual/external verification, or explicitly state none>
- [ ] Every task is checked with a parent-verified result note.
- [ ] Final diff matches scope and every locked contract.
- [ ] Compatibility, documentation, migration, and configuration obligations are complete.

## References

<!-- Provenance and verified evidence; execution must not depend on opening these. -->
-
