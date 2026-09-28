# GSD Project Setup & Operating Runbook

The standard GSD configuration and the commands to run it. Copy the setup sequence into any new project, then work the per-phase cheatsheet. Stack-agnostic, with a TypeScript/Node conventions example to adapt.

**Validated against:** GSD Core 1.15.0 (2026-09-28) · **Operating model:** user as product manager, model writes all code and infrastructure · **Granularity:** fine · **Model:** quality

> `RUNBOOK.md` is the source. `index.html` is generated from it by `python3 build.py`; do not edit the HTML by hand.

## 0. Operating model

The user acts as product manager; Claude writes all code and builds all infrastructure. GSD is the contract between the two: it turns intent into numbered requirements, a roadmap, and per-phase decisions, and it verifies delivered work against those requirements.

| Who | Owns |
|---|---|
| User (PM) | Answers in `/gsd-new-project` questioning; PROJECT.md and REQUIREMENTS.md; the calls in `/gsd-discuss-phase`; accept or reject in `/gsd-verify-work` |
| Claude | Research, planning, execution, code review, security verification, infrastructure, and every implementation-level choice with a sensible default |

Claude should not ask the PM to write code, run commands, or make implementation choices that have a sensible default. It surfaces those as recommendations with rationale, and escalates only product decisions, spend, security trade-offs, and anything irreversible.

Native Claude Code primitives run inside GSD phases, not instead of GSD: auto permission mode for unattended execution, `/goal` for "keep going until this verifiable condition holds", dynamic workflows (`ultracode`) for fan-out audits and migrations, and `/code-review` or cloud ultrareview before merge. None of them provides the requirements-to-verification spine, which is why GSD stays the backbone.

## 1. Standard configuration

GSD 1.15 defaults already cover most of what earlier versions of this runbook had to set by hand. Only the deltas below need setting; the defaults that matter are listed after them so nobody turns them off by accident.

### Deltas from GSD defaults

| Key | Value | Default | Why |
|---|---|---|---|
| `model_profile` | `quality` | `balanced` | The model writes everything; plan and execution quality dominate cost |
| `context_window` | `1000000` | `200000` | Session model has 1M context; unlocks context enrichment |
| `granularity` | `fine` | per-project | Many focused phases, high parallelism (see below) |
| `workflow.auto_advance` | `true` | `false` | Chain discuss, plan, and execute within a phase |
| `workflow.max_discuss_passes` | `10` | `3` | Headroom for a deep discuss |
| `git.branching_strategy` | `phase` | `none` | Each phase on its own branch: reviewable, revertable |
| `git.create_tag` | `true` | | Tag `v[X.Y]` on milestone completion |
| `features.thinking_partner` | `true` | | Analysis at workflow decision points |
| `workflow.security_asvs_level` | `2` | `1` | Set early on anything with auth or user data rather than retrofitting |
| `workflow.windows_enforce` | `true` | `false` | Broken-windows ledger: `/gsd-ship` blocks while stubs, TODOs, skipped tests, or unmet truths are open |
| `refactor.trigger_enabled` | `true` | `false` | Advisory refactor proposals when touched code crosses the complexity threshold |
| `workflow.ui_interaction_capture` | `true` | `false` | UI auditor drives a real browser via the `chrome-devtools` CLI (needs local Chrome or Chromium) |
| `workflow.live_dom_uat` | `true` | `false` | `gsd-dom-verifier` checks live-DOM acceptance criteria after each wave (needs step 7) |
| `intel.enabled` | `true` (capability) | off | Queryable codebase index from the start |
| `plan_review.source_grounding_authority` | `intel` | `grep` | Plan drift guard resolves symbols against the index |
| `code_quality.fallow.enabled` | `true` (step) | off | Static-analysis pre-pass ahead of code review |
| `agent_skills.gsd-executor`, `gsd-planner` | conventions skill (step) | none | Inject house style (section 5) |

### Defaults to leave on

`workflow.research`, `plan_check`, `verifier`, `nyquist_validation`, `pattern_mapper`, `code_review`, `security_enforcement`, `ui_phase`, `ui_safety_gate`, `ui_review`, `post_planning_gaps`, `assumption_delta`, `schema_push_detection`, `schema_drift_gate`, `plan_drift_precheck`, and `parallelization` all default to `true` in 1.15. `mempalace.enabled` defaults to `false` and stays off: mcp-memory-service is the memory center.

### Never set

- **`phase_id_convention`**: leave it at GSD's default. `milestone-prefixed` (recommended by earlier versions of this runbook) needed nine local patches to GSD-owned files, and every upstream release conflicted with them. Upstream's answer is bracket phase ids (epic #612); adopt them only when GSD makes them the default.

### Choosing granularity per project

| Value | Phases | Plans / phase | Use when |
|---|---|---|---|
| `coarse` | 3-5 | 1-3 | Small scope; few broad phases |
| `standard` | 5-8 | 3-5 | Balanced |
| `fine` | 8-12 | 5-10 | Large scope; many focused phases, high parallelism |

## 2. New-project setup sequence

Run in order in the new repo. `/gsd-new-project` asks some of these interactively; the blocks below are the deterministic equivalents. `config-set` rejects unknown keys and prints the valid list, so an error here means a key was renamed upstream: fix this runbook rather than guessing.

```bash
# One-time: make gsd-tools callable if it is not already on PATH
alias gsd-tools='node "$HOME/.claude/gsd-core/bin/gsd-tools.cjs"'
```

**1. Initialize the project** _(new project)_

Deep questioning, research, PROJECT.md, REQUIREMENTS.md, ROADMAP.md. Pick `fine` granularity when asked. In a Repo-Template project, `/repo-setup` runs this for you.

```
/gsd-new-project
```

**2. Model, planning shape & autonomy** _(new project)_

```bash
gsd-tools query config-set model_profile quality
gsd-tools query config-set context_window 1000000
gsd-tools query config-set granularity fine
gsd-tools query config-set workflow.auto_advance true
gsd-tools query config-set workflow.max_discuss_passes 10
gsd-tools query config-set features.thinking_partner true
```

**3. Git: phase branches and milestone tags** _(new project)_

```bash
gsd-tools query config-set git.branching_strategy phase
gsd-tools query config-set git.create_tag true
```

**4. Quality ledger, refactor pressure, security level** _(new project)_

```bash
gsd-tools query config-set workflow.windows_enforce true
gsd-tools query config-set refactor.trigger_enabled true
gsd-tools query config-set workflow.security_asvs_level 2
```

**5. Autoadvance safety gate: build + test** _(once the stack is scaffolded)_

The deterministic check that runs against the merged tree after each wave. This is what makes hands-off chaining safe. Set it as soon as the first phase scaffolds the repo; adjust per stack.

```bash
gsd-tools query config-set workflow.build_command "npm run build"
gsd-tools query config-set workflow.test_command "npm test"
```

**6. Intel from the start** _(new project, capability gate)_

Capability-gated, so it uses `capability set`, not `config-set`. The index is built once code exists.

```bash
gsd-tools capability set intel --gate intel.enabled=true
gsd-tools query config-set plan_review.source_grounding_authority intel

# after the codebase has real files:
# /gsd-map-codebase --query
```

**7. Browser verification for UI projects** _(needs a step)_

Register the chrome-devtools MCP server once per machine (user scope). `--isolated` gives each session its own browser profile, which avoids the profile-lock collision between concurrent waves that the live-DOM capability warns about.

```bash
claude mcp add --scope user chrome-devtools -- npx -y chrome-devtools-mcp@latest --isolated --headless
gsd-tools query config-set workflow.ui_interaction_capture true
gsd-tools query config-set workflow.live_dom_uat true
```

**8. Fallow static-analysis pre-pass** _(needs a step)_

Install the binary before enabling the gate: it is fail-closed, so enabling without the binary breaks `/gsd-code-review`. `profile` maps to a complexity ceiling: `minimal`=50, `standard`=30, `strict`=15.

```bash
npm install -D fallow          # or: cargo install fallow
gsd-tools query config-set code_quality.fallow.enabled true
gsd-tools query config-set code_quality.fallow.profile standard   # minimal|standard|strict
gsd-tools query config-set code_quality.fallow.scope phase        # phase|repo
```

**9. Coding conventions to planner & executor** _(author skill first)_

Once the stack is decided, author or pick the global conventions skill (section 5) and inject it.

```bash
gsd-tools query config-set agent_skills.gsd-executor "global:ts-node-conventions"
gsd-tools query config-set agent_skills.gsd-planner  "global:ts-node-conventions"
```

**10. Milestones & versioning** _(lifecycle)_

Milestones are the release units. Keep `branching_strategy: phase`; `milestone` branching bundles all phases into one long branch and kills per-phase reviewability.

```
/gsd-new-milestone        # open v1.1 / v2.0, refresh PROJECT.md + roadmap
/gsd-complete-milestone   # archive + tag v[X.Y]
```

## 3. Per-phase command cheatsheet

### The core loop

```
# 1. Deep discuss: all gray-area questions dumped to QUESTIONS.html/JSON,
#    answer at your pace, then 'refresh' / 'finalize' to synthesize CONTEXT.md.
#    This is where the PM makes the calls.
/gsd-discuss-phase <N> --power

# 2. auto_advance chains plan then execute once discuss finalizes.
#    plan_check validates the plan (max 3 iterations), gap analysis cross-checks
#    every REQ-ID, and the build/test gate runs after each merged wave.

# 3. The PM accepts or rejects against the phase goal.
/gsd-verify-work <N>

# 4. Ship: PR, review, merge. Blocks on open security threats and open windows.
/gsd-ship
```

`/gsd-next` detects state and routes to the right command when unsure what comes next.

### Optional per-phase flags

| When | Command |
|---|---|
| Deeper review on a security-sensitive phase (auth, exec, sockets) | `/gsd-code-review <N> --depth=deep` |
| TDD only where it pays (logic-heavy phase, not UI/glue) | `/gsd-plan-phase <N> --tdd` |
| Plan a phase as a thin vertical MVP slice | `/gsd-mvp-phase <N>` |
| Research-only pass before committing to an approach | `/gsd-plan-phase <N> --research-phase <N>` |
| Several small independent tasks in one planned run | `/gsd-quick-batch` |

### Native Claude Code inside a phase

| Need | Use |
|---|---|
| Run a long execution without per-tool prompts | Auto permission mode |
| Keep working until a checkable end state (e.g. "all tests in `packages/api` pass") | `/goal <condition>` |
| Audit or migrate across many files in parallel | `ultracode: <task>` (dynamic workflow) |
| Independent multi-agent review of the branch before merge | `/code-review ultra` |

### Retroactive quality gates

```
/gsd-code-review <N>   # bugs + quality on the diff (+ fallow pre-pass if enabled)
/gsd-secure-phase <N>  # threat-model mitigations from PLAN.md exist in code
/gsd-verify-work <N>   # goal achieved: conversational UAT
/gsd-ui-review <N>     # 6-pillar visual audit for frontend phases
```

## 4. Autonomy: how hands-off it runs

| Lever | Effect | Use |
|---|---|---|
| `mode: interactive` | Confirms at each gate (default) | Default: the PM sees discuss and verify |
| `workflow.auto_advance: true` | Chains discuss, plan, execute within a phase | On by default here |
| Auto permission mode | No per-tool prompts during execution | Always, for execution |
| `mode: yolo` | Auto-approves gates | Fully unattended runs; only after a strong discuss |
| `/gsd-autonomous` | Runs all remaining phases unattended | Multi-phase burndown; keep discuss on |

Practical recipe: `mode: interactive`, a `--power` discuss per phase, `auto_advance` carries plan and execute, verify-work by the PM. Blocking-human checkpoints (package legitimacy under `security_enforcement`) wait for the human even under auto-advance.

## 5. Coding-conventions skill (cross-project)

A single global skill, injected into planner + executor via `agent_skills`, so every similar-stack project inherits house style. `ts-node-conventions` (NestJS API, Next.js web, Postgres/Drizzle, BullMQ, LangGraph.js, Vitest, Terraform) is installed at `~/.claude/skills/ts-node-conventions/` and mirrored in Repo-Template `environment/skills/`. For a different stack, author a sibling skill with the same shape: frontmatter `name` and `description`, then sections for language and modules, server, web, data, tests, errors and logging.

Wire it after the stack is decided (section 2, step 9). This pairs with `pattern_mapper`: the skill sets the rules, pattern_mapper enforces local consistency against existing files. Consider `features.global_learnings: true` once several projects can feed cross-project lessons.

## 6. Upgrades & versions

**Run GSD pristine.** Never edit files under `~/.claude/gsd-core/` or `~/.claude/agents/gsd-*`. If an upstream defect bites, file it upstream and work around it in project config or a project-local skill.

- Upgrade with `/gsd-update` or `npx -y @opengsd/gsd-core@latest --claude --global --portable-hooks --profile=full`. Check `npm view @opengsd/gsd-core dist-tags` first: `latest` and `next` have overtaken each other before (on 2026-09-28 `latest` was 1.15.0 and `next` a stale 1.7.0-rc.6).
- Upgrade at project start or between phases, never mid-phase.
- Restart Claude Code after an upgrade: new agent types (1.15 added `gsd-dom-verifier`) load only at session start.

Keys renamed or removed since the previous runbook (validated against 1.15.0):

| Old | Now |
|---|---|
| `security_asvs_level` | `workflow.security_asvs_level` |
| `phase_id_convention: milestone-prefixed` | Leave unset (section 1) |
| `parallelization.max_concurrent_agents` | Removed; concurrency is managed by GSD's dispatch layer |
| `context_profile` | Removed |
| `model_profile: adaptive` | Still valid; replaced here by `quality` for the PM operating model |

## 7. Rationale & exclusions

### Build/test gate: minimal redundancy

`build_command`/`test_command` is a deterministic mechanical check on the merged tree after a wave; `verifier` is a semantic goal-backward check; `nyquist` is coverage planning and never runs code. Only the post-merge run exercises the full suite against integrated code, which is exactly the failure autoadvance would otherwise miss. Keep all three.

### Five gates, five jobs

| Gate | Answers |
|---|---|
| `/gsd-code-review` | Line-level bugs and quality on the diff |
| `/gsd-secure-phase` | Do the threat-model mitigations named in PLAN.md exist in code? |
| `/gsd-verify-work` | Did the phase achieve its stated goal? (semantic) |
| nyquist | Is there test coverage planned for the requirements? (plan time) |
| broken-windows | Is anything left stubbed, skipped, or unverified? (blocks ship) |

### TDD is a different axis

TDD changes how code is designed at 2-3 execution cycles per task. It does not subsume coverage or goal checks. Leave it off globally; apply `--tdd` on logic-heavy phases only.

### Deliberately excluded

- **`claude_orchestration`** (Workflow backend for execute-phase): BETA and default-off in 1.15. It restores wave parallelism on Claude Code by running executors through the native Workflow runtime. Revisit once it leaves beta.
- **`phase_id_convention: milestone-prefixed`**: see section 1.
- **mempalace**: mcp-memory-service is the memory center.
- **graphify** (knowledge graph): heavy and niche.
- **context** injected-string: costs tokens on every agent call; use the conventions skill instead.
- **premium web-search API keys**: built-in search is enough for well-documented stacks.
- **plan_bounce**: needs a custom external validator script.
- **discuss_mode: assumptions**: trades depth for speed; the opposite of a deep discuss.
- **external-job**: SLURM-style async compute; not relevant to web products.
