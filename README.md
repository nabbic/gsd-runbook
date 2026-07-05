# gsd-runbook

A generic **GSD project setup runbook and operating cheatsheet**. It captures a decided-on GSD configuration and the commands to run it, so a new project can be stood up the same way every time.

Two formats, same content: read [`RUNBOOK.md`](./RUNBOOK.md) on GitHub, or open [`index.html`](./index.html) in a browser for the styled version (self-contained, light/dark aware, no build step).

## What it covers

1. **Standard configuration** : the decided config in one reference table (planning, autonomy, git, capabilities, quality gates), plus how to choose `granularity` per project.
2. **New-project setup sequence** : ordered, copy-pasteable `gsd-tools` / `/gsd-*` commands.
3. **Per-phase command cheatsheet** : the operating loop, headlined by `/gsd-discuss-phase <N> --power`.
4. **Mode & gates** : tuning how hands-off runs are.
5. **Coding-conventions skill** : a global, cross-project `agent_skills` pattern (TS/Node example to adapt).
6. **Requires current GSD** : keys that need `/gsd-update`.
7. **Rationale & exclusions** : why each gate exists and what was deliberately left out.

## Notes

- Not tied to any single project or GSD version. Where a key needs a newer GSD, it is flagged in section 6.
- The conventions skill in section 5 is an example for a TypeScript/Node stack; adapt the content, keep the pattern.
