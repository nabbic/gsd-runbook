# gsd-runbook

A generic **GSD project setup runbook and operating cheatsheet**. It captures a decided-on GSD configuration and the commands to run it, so a new project can be stood up the same way every time.

Two formats, same content: read [`RUNBOOK.md`](./RUNBOOK.md) on GitHub, or open [`index.html`](./index.html) in a browser for the styled version (self-contained, light/dark aware). `RUNBOOK.md` is the only source: edit it, then run `python3 build.py` to regenerate `index.html` (no dependencies; the page design lives in `style.css`).

## What it covers

0. **Operating model** : the user as product manager, Claude writing all code and infrastructure, and where native Claude Code primitives fit.
1. **Standard configuration** : only the deltas from GSD's defaults, the defaults to leave on, and the one key never to set.
2. **New-project setup sequence** : ordered, copy-pasteable `gsd-tools` / `/gsd-*` commands, including browser verification setup.
3. **Per-phase command cheatsheet** : the operating loop, headlined by `/gsd-discuss-phase <N> --power`, plus native `/goal`, workflows, and ultrareview.
4. **Autonomy** : tuning how hands-off runs are.
5. **Coding-conventions skill** : a global, cross-project `agent_skills` pattern.
6. **Upgrades & versions** : run GSD pristine; keys renamed or removed upstream.
7. **Rationale & exclusions** : why each gate exists and what was deliberately left out.

## Notes

- Not tied to any single project. Validated against a specific GSD version (stated at the top of the runbook); section 6 records keys renamed or removed upstream.
- The conventions skill in section 5 is an example for a TypeScript/Node stack; adapt the content, keep the pattern.
