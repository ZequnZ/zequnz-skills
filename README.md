# zequnz-skills

A growing collection of agent skills — reusable, self-evolving procedural knowledge distilled from real work.

Each skill encodes a workflow the agent follows end-to-end: when to trigger, what to do, what to watch out for, and how to verify the result. They sharpen over time through a built-in lessons mechanism.

## What's in here

```
skills/
  <skill-name>/
    SKILL.md              # the workflow: triggers, steps, pitfalls
    LESSONS.md            # (optional) self-evolving log of generalized lessons
    references/           # deep-dive docs loaded only when relevant
    templates/            # starting-point skeletons for generated artifacts
```

### Available skills

| Skill | What it does |
|---|---|
| 🌶️ [`spicy-alignment`](skills/spicy-alignment/) | Structured, whiteboard-first alignment before action. Drives a dependency-ordered design tree through iterations of inline human answers until every decision node is resolved or explicitly deferred. Domain-general core with a software add-on. |
| ⚔️ [`battle-plan`](skills/battle-plan/) | Turns resolved design into a self-contained execution spec for an AI orchestrator: compact Phase → Wave → Task graphs with disjoint subagent ownership, compatibility verdicts, and exact verification gates. Picks up right where spicy-alignment leaves off. |
| 📝 [`daily-achievement-note`](skills/daily-achievement-note/) | Draft: turns complete daily thread evidence into delivery achievements and reusable learnings, cross-checks prior Notion notes, and replaces a nested-toggle summary only after review. |

More skills will land here as they're extracted and anonymized from real work.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) — covers the anonymization bar for anything derived from real work, the expected `SKILL.md` shape, and how to propose a new skill or a `LESSONS.md` addition.

## License

MIT — see [`LICENSE`](LICENSE).
