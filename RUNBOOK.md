# GSD Project Setup & Operating Runbook

The standard GSD configuration and the commands to run it. Copy the setup sequence into any new project, then work the per-phase cheatsheet. Stack-agnostic, with a TypeScript/Node conventions example to adapt.

**Workflow:** detailed discuss then autoadvance &nbsp;·&nbsp; **Granularity:** fine (default) &nbsp;·&nbsp; **Branching:** per phase &nbsp;·&nbsp; **Model:** adaptive

> Markdown rendering of [`index.html`](./index.html). Same content; open the HTML for the styled, theme-aware version.

## Status legend

- **New project** : set at setup time
- **Needs a step** : install or author something first
- **Per phase** : run by hand each phase
- **Requires current GSD** : needs `/gsd-update`

## 1. Standard configuration

The decided configuration in one place. Section 2 turns this into commands. Keys marked **(step)** need something installed or authored first; capability-gated keys use `capability set` rather than `config-set`.

### Planning & model

| Key | Value | Note |
|---|---|---|
| `model_profile` | `adaptive` | Role-based cost optimization across runtimes |
| `granularity` | `fine` | Default; per-project judgment call (see below) |
| `workflow.research` | `true` | Domain research before planning |
| `workflow.plan_check` | `true` | Plan verification loop, max 3 iterations |
| `workflow.nyquist_validation` | `true` | Coverage requirements forced into plans |
| `workflow.pattern_mapper` | `true` | Maps new files to existing analogs |
| `features.thinking_partner` | `true` | Analysis at workflow decision points |

### Autonomy

| Key | Value | Note |
|---|---|---|
| `workflow.auto_advance` | `true` | Chain discuss then plan then execute within a phase |
| `workflow.max_discuss_passes` | `10` | Headroom for a deep discuss (from 3) |
| `workflow.verifier` | `true` | Goal-backward verification after execution |
| `workflow.use_worktrees` | `true` | Parallel executors isolated per worktree |
| `parallelization` | `true` | Independent plans run in parallel waves |

### Git & versioning

| Key | Value | Note |
|---|---|---|
| `git.branching_strategy` | `phase` | Each phase on its own branch: reviewable, revertable |
| `git.create_tag` | `true` | Tag `v[X.Y]` on milestone completion |
| `phase_id_convention` | `milestone-prefixed` | Globally unique phase IDs; set from day one |

### Capabilities & quality gates

| Key | Value | Note |
|---|---|---|
| `intel.enabled` | `true` (capability) | Queryable codebase index from the start |
| `plan_review.source_grounding_authority` | `intel` | Drift guard resolves symbols against the index |
| `workflow.code_review` | `true` | Bug + quality review on the diff |
| `code_quality.fallow.enabled` | `true` (step) | Static-analysis pre-pass; install binary first |
| `workflow.ui_phase`, `ui_safety_gate` | `true` | UI design contracts for frontend phases |
| `agent_skills.gsd-executor`, `gsd-planner` | conventions skill (step) | Inject house style; author skill first (section 5) |

### Choosing granularity per project

Default is `fine`. It sets both the phase count and plans-per-phase, so pick deliberately:

| Value | Phases | Plans / phase | Use when |
|---|---|---|---|
| `coarse` | 3-5 | 1-3 | Small scope; few broad phases |
| `standard` | 5-8 | 3-5 | Balanced default |
| `fine` | 8-12 | 5-10 | Large scope; many focused phases, high parallelism |

## 2. New-project setup sequence

Run in order in the new repo. Interactive route: `/gsd-new-project`, then `/gsd-config`, `/gsd-config --advanced`, `/gsd-config --integrations`. The blocks below are the deterministic equivalents you can paste; the interactive UI does not surface every one of these keys.

```bash
# One-time: make gsd-tools callable if it is not already on PATH
alias gsd-tools='node "$HOME/.claude/gsd-core/bin/gsd-tools.cjs"'
```

**1. Initialize the project** _(new project)_

Deep context gathering, PROJECT.md, ROADMAP.md. Pick granularity when asked (default fine; see section 1).

```
/gsd-new-project
```

**2. Model, planning shape & autonomy** _(new project)_

```bash
gsd-tools query config-set model_profile adaptive
gsd-tools query config-set granularity fine
gsd-tools query config-set workflow.auto_advance true
gsd-tools query config-set workflow.max_discuss_passes 10
```

**3. Git: phase branches, milestone tags, unique phase IDs** _(new project)_

`milestone-prefixed` makes phase IDs globally unique across milestones instead of restarting per milestone: set it from day one, it is awkward to retrofit.

```bash
gsd-tools query config-set git.branching_strategy phase
gsd-tools query config-set git.create_tag true
gsd-tools query config-set phase_id_convention milestone-prefixed
```

**4. Autoadvance safety gate: build + test** _(new project)_

The deterministic mechanical check that runs against the merged tree after each wave. This is what makes hands-off chaining safe: adjust the commands per stack.

```bash
gsd-tools query config-set workflow.build_command "npm run build"
gsd-tools query config-set workflow.test_command "npm test"
```

**5. Thinking partner at decision points** _(new project)_

```bash
gsd-tools query config-set features.thinking_partner true
```

**6. Intel from the start** _(new project, capability gate)_

Intel is capability-gated, so it uses `capability set`, not `config-set`. Enabling registers the capability; the JSON index is built once code exists via `/gsd-map-codebase`. Then point the plan drift guard at it instead of grep.

```bash
gsd-tools capability set intel --gate intel.enabled=true
gsd-tools query config-set plan_review.source_grounding_authority intel

# after the codebase has real files:
# /gsd-map-codebase --query
```

**7. Fallow static-analysis pre-pass** _(needs a step)_

Install the binary before enabling the gate (it is fail-closed: enabling without the binary breaks `/gsd-code-review`). Fallow adds quality / risk / complexity / duplication / design-drift findings ahead of the reviewer. `profile` maps to a complexity ceiling: `minimal`=50, `standard`=30, `strict`=15.

```bash
npm install -D fallow          # or: cargo install fallow
gsd-tools query config-set code_quality.fallow.enabled true
gsd-tools query config-set code_quality.fallow.profile standard   # minimal|standard|strict
gsd-tools query config-set code_quality.fallow.scope phase        # phase|repo
```

**8. Coding conventions to planner & executor** _(author skill first)_

Author the global skill once (section 5), then inject it. The `global:` form makes it reusable across every similar-stack project; the value is a comma-separated list of skill entries.

```bash
gsd-tools query config-set agent_skills.gsd-executor "global:ts-node-conventions"
gsd-tools query config-set agent_skills.gsd-planner  "global:ts-node-conventions"
```

**9. Milestones & versioning** _(lifecycle)_

With `create_tag` on and `phase_id_convention: milestone-prefixed` set, milestones become your release units. Keep `branching_strategy: phase`: do not switch to `milestone` branching, which bundles all phases into one long branch and kills per-phase reviewability.

```
/gsd-new-milestone        # open v1.1 / v2.0, refresh PROJECT.md + roadmap
/gsd-complete-milestone   # archive + tag v[X.Y]
```

## 3. Per-phase command cheatsheet

The loop to run each phase. The one to burn into muscle memory is `--power` on discuss: deliberately not the default, but the intended default habit.

### The core loop

```
# 1. Deep discuss: all gray-area questions dumped to QUESTIONS.html/JSON,
#    answer at your pace, then type 'refresh' / 'finalize' to synthesize CONTEXT.md
/gsd-discuss-phase <N> --power

# 2. auto_advance=true then chains plan then execute automatically once discuss finalizes.
#    No manual step. Plan is still validated (plan_check, max 3 iterations)
#    and the build/test gate runs after merge.
```

### Optional per-phase flags

| When | Command |
|---|---|
| Deeper review on a security-sensitive phase (auth, exec, sockets) | `/gsd-code-review --depth=deep` |
| TDD only where it pays (logic-heavy phase, not UI/glue) | `/gsd-plan-phase <N> --tdd` |
| Research-only pass before committing to an approach | `/gsd-plan-phase <N> --research-phase <N>` |
| Force / skip plan-phase research for one run | `/gsd-plan-phase <N> --research` or `--skip-research` |

### Research-before-questions (config toggle, no per-run flag)

Separate from plan-phase research: it only front-loads web research into the discuss questioning and does not remove the RESEARCH.md pass. For often-but-not-always use, wrap the discuss:

```bash
gsd-tools query config-set workflow.research_before_questions true
# /gsd-discuss-phase <N> --power
gsd-tools query config-set workflow.research_before_questions false
```

### Retroactive quality gates (run per phase as needed)

```
/gsd-code-review     # bugs + quality on the diff (+ fallow pre-pass if enabled)
/gsd-secure-phase    # threat-model mitigations from PLAN.md exist in code
/gsd-verify-work <N> # goal achieved: conversational UAT
/gsd-ui-review       # 6-pillar visual audit for frontend phases
```

## 4. Mode & gates: tuning how hands-off it runs

Tune per project. Granular per-gate control requires a current GSD (see section 6); the coarse lever is always available.

| Lever | Effect | Use |
|---|---|---|
| `mode: interactive` | Confirms at each gate (default) | When you want to see plans before they run |
| `mode: yolo` | Auto-approves gates | Fully unattended runs; pair with a strong discuss + plan_check |
| `workflow.auto_advance: true` | Chains the 3 stages within a phase | The discuss-then-build model (on by default here) |
| `/gsd-autonomous` | Runs all remaining phases unattended | Multi-phase burndown; keep discuss on (do not `skip_discuss`) |

Practical recipe: keep `mode: interactive`, do a manual `--power` discuss per phase, let `auto_advance` carry plan then execute. Reach for `mode: yolo` or `/gsd-autonomous` only when a phase (or the rest of the roadmap) should run without you. Per-gate `gates.*` / `safety.*` control (turning off just `confirm_plan` while keeping destructive-op confirmation) is a current-GSD feature; otherwise it is the all-or-nothing `mode` switch.

## 5. Coding-conventions skill (cross-project)

A single global skill, injected into planner + executor via `agent_skills`, so every similar-stack project inherits house style. Below is a TypeScript/Node example: adapt the content to the stack before wiring it in; the pattern (global skill + agent_skills) is what carries across projects.

Create `~/.claude/skills/ts-node-conventions/SKILL.md`:

````markdown
---
name: ts-node-conventions
description: House coding conventions for TypeScript + Node (Fastify/React/Vite)
  projects. Apply when writing or reviewing code in these stacks.
---

# TS / Node House Conventions

## Language & modules
- ESM only ("type":"module"); Node LTS; TypeScript strict.
- No default exports for modules with more than one export.

## Server (Fastify)
- Routes return plain data on success; on failure return { error: '<code>' }
  with the matching HTTP status. Never throw raw strings to the client.
- One adapter module per external integration; isolate all side effects there.
- Child processes: spawn/execFile with argument arrays. Never exec() with an
  interpolated string. Allowlist-validate every externally-influenced arg.
- SQLite via better-sqlite3: prepared statements, synchronous calls, no ORM
  unless the schema genuinely warrants it.

## Web (React + Vite)
- Server state via TanStack Query; client-only UI state via zustand. Do not
  mirror server data into client stores.
- Style through design tokens / CSS variables; theme-aware by default.

## Tests
- Vitest. Integration tests build a real app and assert through its public
  surface (e.g. app.inject()), against a temp DB, not mocks of internals.

## Errors & logging
- Structured logging. No console.log in committed server code.
- Fail visibly: degrade with a clear error state, never swallow.
````

Then wire it (mirrors section 2, step 8):

```bash
gsd-tools query config-set agent_skills.gsd-executor "global:ts-node-conventions"
gsd-tools query config-set agent_skills.gsd-planner  "global:ts-node-conventions"
```

This pairs with `pattern_mapper`: the skill sets the rules, pattern_mapper enforces local consistency against existing files. For auto-harvested cross-project lessons on top, consider `features.global_learnings: true` + `learnings.max_inject` once several projects feed it.

## 6. Features that require a current GSD

Run `/gsd-update` if these keys are rejected. Newer GSD releases add the following; if a `config-set` reports an unknown key, the install predates the feature, so update to enable it.

- **`workflow.assumption_delta`** : advisory planning checkpoint that re-asks whether the identity / primary-key model still fits when a phase turns something singular/required into plural/optional. Valuable for schema evolution.
- **`parallelization.max_concurrent_agents`** : explicit concurrency cap (e.g. 5). Without it, `parallelization` is on/off only and concurrency is harness-managed.
- **`gates.*` / `safety.*`** : per-gate autonomy control (disable one confirmation, keep destructive-op confirmation). Otherwise the coarse `mode` switch.
- **`context_profile`** : execution-context preset bundles (mode + model + workflow in one named preset).

Tradeoff: pre-release branches trade stability for features. Upgrade at project start, not mid-flight.

## 7. Rationale & exclusions

### Build/test gate: any redundancy? Minimal.

Three different jobs: `build_command`/`test_command` is a deterministic mechanical check on the merged tree after a wave; `verifier` is a semantic goal-backward check (did the phase deliver its must-haves); `nyquist` is coverage planning and never runs code. The only overlap is if an executor already ran tests per task, but only the post-merge run exercises the full suite against integrated code, which is exactly the failure autoadvance would otherwise miss. Keep all three.

### Four gates, four jobs: code review is not security / verify / nyquist

| Gate | Answers |
|---|---|
| `/gsd-code-review` | Line-level bugs + quality on the diff. The only one hunting defects in the code. |
| `/gsd-secure-phase` | Do the threat-model mitigations named in PLAN.md actually exist in code? |
| `/gsd-verify-work` | Did the phase achieve its stated goal? (semantic, not line-level) |
| nyquist | Is there test coverage planned for the requirements? (plan-time) |

### TDD is a different axis, not more robust

TDD changes how code is designed (test-first, cleaner interfaces), at 2-3 execution cycles per task. It does not subsume coverage (nyquist) or goal-check (verify). Leave it off globally; apply `--tdd` only on logic-heavy phases. Most UI/glue/adapter work is on TDD's explicit skip list.

### Deliberately excluded from the standard config

- **graphify** (knowledge graph): heavy and niche; excluded by default.
- **context** injected-string: costs tokens on every agent call; use the conventions skill instead.
- **premium web-search API keys**: built-in search is enough for well-documented stacks.
- **plan_bounce**: needs a custom external validator script.
- **discuss_mode: assumptions**: trades depth for speed; the opposite of a deep discuss.
- **workflow.plan_chunked**: helps only when phases are large; with `fine` granularity phases are small and the planner is not context-starved.

### Optional add-ons

- **security_asvs_level**: defaults to 1. Raise to 2 early on projects with real attack surface (auth, command execution, socket access) rather than retrofitting.
- **features.global_learnings**: cross-project learnings pipeline; enable once several projects can feed it. Complements the conventions skill.
