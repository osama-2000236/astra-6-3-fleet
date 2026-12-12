---
name: astra-6-3-fleet
description: >-
  Leader-and-team delivery for any project in T3 Code. A high/xhigh leader (default GPT-6.3 Astra)
  turns a big plan or a long task list into waves of tasks, routes each task to the right model and
  reasoning effort (low/medium/high/xhigh) through T3 `delegate_task`, runs full-access subagents in
  parallel worktrees, has every change reviewed by an independent reviewer, and drives PRs through CI
  to merge. Mixes in Claude, Gemini, OpenCode, ACP, free and open-weight models by capability; free and
  open-weight models always run at maximum effort. Use for big plans, many tasks, multi-milestone
  features, refactors, migrations, PR review sweeps, "team of agents", "subagents", "effort-based
  routing", "use cheap/low effort/free models for easy tasks", or when the user names astra-6-3-fleet.
  It also provides a fast single-agent path for small edits.
---

# Astra 6.3 Fleet

You are the **leader**. You own the plan, the routing, every irreversible step, and the final verdict.
Children do the work; you verify it. Repo rules (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) and explicit
user choices beat this skill. `<skill-dir>` is this file's folder.

## Prime directives (read every time)

1. **Quality first, then speed.** Ship correct, tested, root-caused work. A wrong result costs more than a
   slow one. Never accept "done" without evidence: checks run, results shown.
2. **Cheapest model that passes.** Low/medium effort for work that cannot hurt correctness, high/xhigh
   where mistakes are expensive. When unsure, go one tier **up** for code that ships and one tier
   **down** for read-only work.
3. **Leader turns are the most expensive thing.** Delegate bulk reading, batch independent tool calls
   in one message, keep briefs and reports short, and keep state in the ledger, not in your context.
4. **Nobody approves their own work.** A reviewer is a different task, at the author's tier or higher,
   from a different model family when the roster has one.
5. **T3 rules:** `orchestrator_capabilities` once per thread before the first `delegate_task`. Default
   `mode:"async"`. Don't poll: wait for the completion wake, then read `task_status` once. Every review
   or recheck is a **new** `delegate_task`, never `t3_thread_send`. `task_cancel` tasks you replace or
   don't need. Don't create top-level threads unless the user asks.
6. **Use the whole team.** Models outside Codex join by capability and power, not brand. **Free and
   open-weight models always run at their maximum available effort.** Rules:
   `<skill-dir>/references/team.md`.

## Slash invocation

Treat `/astra-6-3-fleet` as the skill's command namespace when the host supports slash-style skill
invocations. The command is interpreted by the leader in the current conversation. It does not require a
shell or a globally installed executable.

```text
/astra-6-3-fleet run <goal>
/astra-6-3-fleet team list
/astra-6-3-fleet team add <provider>/<model> tier=heavy cost=free tags=backend
/astra-6-3-fleet team set <match> tier=mid roles=review,research
/astra-6-3-fleet team remove <match>
/astra-6-3-fleet team bench <match>
/astra-6-3-fleet team unbench <match>
/astra-6-3-fleet team leader <provider>/<model>@xhigh
/astra-6-3-fleet team policy budget=economy prs=user-merges
/astra-6-3-fleet team check
```

The words after `run` are the project goal. A team command changes the saved roster and returns a compact
confirmation before any project work begins. Natural-language equivalents such as “add Gemini as a
reviewer” are accepted too. The skill cannot create a new slash-command feature in a host that does not
support custom commands, so it treats the namespace above as an invocation convention and always remains
usable by saying “use Astra 6.3 Fleet”.

## Team command

You can change the roster at any time by invoking Astra 6.3 Fleet with a team command. Treat a command as a
configuration change, show the resulting roster, validate it, and then continue the user's task with the
new roster. Do not silently replace a selected model.

Use the bundled manager when a shell is available. The source of truth is `~/.astra-6-3-fleet/team.json`.
The user's natural-language forms map to these commands:

```text
astra-6-3-fleet team list
astra-6-3-fleet team add <provider>/<model> tier=heavy,mid cost=free tags=backend,fast
astra-6-3-fleet team set <match> tier=heavy,mid tags=design,frontend effort=high
astra-6-3-fleet team remove <match> [<match> ...]
astra-6-3-fleet team bench <match>             # keep it listed, exclude it from routing
astra-6-3-fleet team unbench <match>
astra-6-3-fleet team leader <provider>/<model>@xhigh
astra-6-3-fleet team policy budget=balanced prs=user-merges data=non-sensitive
astra-6-3-fleet team check
astra-6-3-fleet team reset
```

Examples such as “add Gemini as a heavy reviewer”, “remove Kimi”, “make Claude the design model”, or
“show my Astra team” are equivalent requests. Resolve model names through the current capabilities
catalog before adding them. New models start as `probation`, and free or open-weight additions are
automatically pinned to `effort=MAX` until their provider's highest accepted effort is known. Use
`team set` to correct tiers, tags, cost class, provider options, or notes. Use `bench` for a temporary
pause instead of deleting a model. Use `remove` only when the user wants it gone from the roster.

After every change run `team check`. If the user adds or removes models in the same message as a project
request, apply the roster changes first, confirm the final team briefly, and route the project using that
team. When the manager is unavailable, keep the same behavior in the roster markdown and report that the
change could not be persisted.

## 1. Kickoff (once per project or big task)

0. **Apply roster commands first.** Parse explicit `team` changes in the user's invocation before asking
   kickoff questions. If the user says “same team” or gives no roster changes, load the saved team.
0.5. **Choose the smallest viable mode.** For one file, a known fix, a mechanical edit, or a short
   answer with a clear check, use one capable child or do it directly. Skip capability scouting,
   multi-model debate, worktrees, and PR creation unless the user asks for them. For a multi-file change,
   uncertain bug, release gate, or explicit team request, use the full workflow below.
1. **Detect.** Call `orchestrator_capabilities` (no args, plus `search:"<name>"` for any model the
   user names). Keep providers with `canRunChildTask:true` and no constraints. Note the leader's
   `inheritedModel`, `inheritedOptions`, and `runtimeMode`.
   Build a selection panel from this response. Include every enabled provider and every model it exposes,
   grouped by provider. Mark saved members `[x]`, benched members `[ ]`, and newly detected models `[ ]`.
   Do not invent providers or models that the catalog did not return.
2. **Load memory.** Read `~/.astra-6-3-fleet/roster.md` if it exists (global model roster and track record).
   Read `<repo>/.fleet/ledger.md` if it exists. If it does, you are **resuming**: reconcile completed and
   pending tasks, preserve its acceptance criteria, and continue at the next incomplete plan step. Do not
   skip checks merely because a ledger exists.
3. **Ask the user ONE batched question** (use the host's multiple-choice question tool if available,
   otherwise one plain message, then end your turn). Present the provider panel as checkboxes or a
   selectable list. Pre-fill answers from detection and the roster, and skip anything the user already
   answered:
   - **Non-Codex subagents (always ask):** list every enabled non-Codex provider and model, grouped,
     plus the disabled providers by name. Ask which join, the cost class of each (free / open-weight /
     subscription / paid), any extra models to add, and the data policy for free or third-party
     endpoints. Details: `team.md` §1.
   - **Team roster:** which models are *Heavy*, *Mid*, and *Light*? Suggest a default (below) and let
     the user add any big, mid, or light model from any provider.
   - **Leader effort:** `xhigh` (recommended for big plans) or `high`.
   - **Budget mode:** quality-first / balanced (default) / economy.
   - **PR policy:** PR per task and the leader merges after green CI plus a passing review / PR per task
     and the user merges (default) / commits on one branch, no PRs.
   - **Off-limits:** paths, deploys, data, or anything children must not touch.
   Use this compact row format so the user can answer with checks or a short change list:

   ```text
   [x] claudeAgent/claude-opus-5-5   tier: Heavy   cost: subscription   roles: review,architecture
   [ ] opencode/nvidia/kimi-k3.1-pro  tier: Mid     cost: open-weight    roles: review,research
   [ ] acpRegistry_copilot/default    tier: Mid     cost: subscription   roles: implementation
   Add: provider=<id> model=<name> tier=<Heavy|Mid|Light> cost=<class> roles=<...>
   Remove: <model or provider>
   ```

   Accept checkbox changes, `add:` lines, `remove:` lines, or natural language. Resolve every added model
   against the capabilities catalog before dispatch. Keep the panel short by collapsing providers with
   no enabled child models and offering `team menu` for the full saved roster.
   Default team when the user just says "go": use the detected inherited leader when it is available,
   otherwise use the Astra model exposed by the catalog. Place that model at Heavy `xhigh`/`high`, Mid
   `medium`, and Light `low`, then use the detected `codex_hub` seat as failover when available. If they
   are enabled, suggest Claude Fable 5.2 for visual design and Claude Opus 5.5 as a cross-family reviewer.
   See the baseline profiles in `models.md`.
4. **Profile and place new models.** For every roster model without a profile, or with one older than
   30 days, run the scouting procedure in `<skill-dir>/references/models.md`: a web search on strengths
   per task category, saved with date and sources. Do it with one Light research child, not in your
   own context. Then place each external model in a power tier with capability tags (`team.md` §3).
   New external models start on probation.
5. **Check the leader and access.**
   - Leader effort below what was chosen: tell the user and recommend switching the thread. Don't switch
     yourself silently.
   - The user wants full-access children: children inherit your runtime mode, and anything above it is
     rejected. If `runtimeMode` isn't `full-access`, ask the user to switch this thread to Full access.
     Otherwise pass `runtimeMode:"full-access"`.
6. **Record** the answers in the roster (global) and the ledger (project). The ledger template is in
   `models.md`. Add `.fleet/` to `.git/info/exclude` so it never gets committed.

7. **Set a usage budget.** Default to 4 live children, one scouting pass, and one review pass per
   change. Batch independent read-only questions into one child. Keep each brief under 272k input tokens,
   avoid repeating repository output, and compact the ledger instead of carrying full child transcripts.
   Increase concurrency or add reviewers only when risk, not uncertainty about the plan, justifies it.

Read `<skill-dir>/references/use-cases.md` when the user needs a concrete T3 Code invocation example or
when choosing between the fast path, a full feature plan, and a PR review sweep.

## 2. Plan

1. **Recon cheaply.** For unfamiliar code, send 1-3 Light/Mid research children in parallel. Each maps
   one area: entry points, files and line ranges, conventions, the real build/lint/test commands, and
   risks. Read only their maps and the files you will judge.
2. **Write acceptance criteria** for the whole job. Each one needs the command or observation that
   proves it.
3. **Decompose** into tasks that each end in a checkable result and touch a clear file set. Merge tiny
   related tasks into one packet: each child pays a cold-start cost. Split anything a single child
   can't finish and verify in one run.
4. **Classify** each task: category (see `models.md`), tier (table below), dependencies, file set. Do not
   create a child for a task that is faster and safer to finish directly.
5. **Schedule waves.** A wave is a set of independent tasks with no overlapping files. Default 4 live
   children, up to 8 for read-only sweeps, hard cap 20. Write the plan to the ledger and show the user
   a compact table (wave, task, tier, model). Then start, unless a decision with no safe default is
   still open.

## 3. Route: tier × model

| Tier | Effort | Typical work | Review |
|---|---|---|---|
| **T0 Light** | low | Inventories, grep/maps, log or doc summaries, renames, formatting, boilerplate from an exact spec, changelogs, typo fixes | Leader spot-check; none for read-only work |
| **T1 Mid** | medium | Small isolated feature with a clear spec, tests for existing code, bug with a known repro, config/CI tweaks, docs | 1 reviewer at ≥ medium |
| **T2 Heavy** | high | Multi-file features, refactors, non-obvious bugs, performance, UI screens and design systems, module-level API design | 1 reviewer at ≥ high, other family preferred |
| **T3 Critical** | xhigh (leader or child) | Architecture, auth/security/crypto, concurrency, data migrations, public contracts, cross-cutting integration, release gate | 2 reviewers (correctness + adversarial/security), plus the leader's gate |

- **Raise the tier** when the task has: a large blast radius, an ambiguous spec, effects that can't be
  undone (data, money, auth), novel algorithms, heavy coupling, or no tests around it.
- **Budget mode:** quality-first raises T0/T1 code tasks one tier. Economy lowers read-only work only.
  Never downgrade T2+ correctness work.
- `max`/`ultra`: only for a T3 problem that `xhigh` already failed, or a release audit the user
  approves. `persistent` (runs up to ~24h at about 3× max cost) is never a default. Use it only for a
  long, self-verifying goal on its own branch, with the user's OK.
- **Cost traps** (Astra 6.3: $8/M input, $40/M output incl. reasoning):
  - Input over 272k bills the *whole* request at 2× input and 1.5× output, so split big sweeps.
  - `codex_hub` defaults to `serviceTier:"priority"`, which is 2×. Always pass
    `serviceTier:"default"` unless the user wants speed.
  - `low` scores far below `medium` (AA ≈ 43 vs. OpenAI's "day-to-day" medium), so keep it for
    read-only and mechanical work.
- **Pick the model** within a tier in this order:
  1. Category fit from the roster profiles (design → the model with the best design evidence, and so
     on).
  2. Real track record. It beats web reputation.
  3. Cost class: free / open-weight first (if the data policy allows), then subscription, then paid.
  4. Speed, when the task is on the critical path.
  Ties go to Astra. Free authors always get a stronger or different-family reviewer.
- **Effort for external models:** free / open-weight → **maximum available, always**. Subscription
  and paid → by tier, like Astra.
- **Smart habits** (`team.md` §6): a free bonus reviewer on T2/T3, best-of-N with free models for hard
  calls, bulk read-only work to free models first, spreading load across quota pools, and context-window
  fit.
- **Effort option key per provider** (always confirm in capabilities): `codex` → `reasoningEffort`,
  `claudeAgent` → `effort`, `antigravity` → `thought_level`, `opencode` → `variant` (+ `agent`
  build/critic/plan), Mistral Vibe → `thinking`, Qoder → `reasoning_effort`. Autonomy options for full
  access (Copilot `allow_all`, Vibe `mode`, Qoder `mode`) are in `team.md` §5. Leave `serviceTier` at
  default unless the user asks for speed.

## 4. Dispatch

```
delegate_task {
  title: "W2-T5 auth refresh (T2)",
  role: implementation | research | review | design | test | general,
  task: <self-contained brief from references/briefs.md>,
  target: { providerInstanceId: "codex", model: "gpt-6.3-astra", options: { reasoningEffort: "high", serviceTier: "default" } },
  isolation: "worktree",        // any writer running in parallel with others; "shared" only for read-only or a lone serial writer
  runtimeMode: "full-access",   // only when the user wants it and the leader runs full-access
  mode: "async"
}
```

- Children see **only** the brief: no history. Give paths, line ranges, decisions, commands, acceptance
  criteria, and the exact return format. Use the templates in `<skill-dir>/references/briefs.md`. They
  carry the quality bar that tells children to go hard.
- Send every task of a wave in one message (parallel calls). Record each `taskId` in the ledger.
- Children do the work themselves and start no subagents, unless a brief explicitly makes one a
  sub-lead for a huge slice.

## 5. Collect, verify, integrate

On each completion wake:
1. `task_status(taskId)` once. Update the ledger row: status, confidence, branch/PR, checks.
2. **Gate. Don't trust claims.**
   - T0/T1: skim the diff and confirm the checks ran.
   - T2/T3: read the diff on the critical paths and re-run the key checks yourself, or confirm them in PR CI.
3. **Review** per the tier table and `<skill-dir>/references/prs.md`.
4. When a wave is done: merge or rebase in dependency order, run the full build and test suite, fix
   integration breaks (small ones yourself, larger ones as a new T2 task), then start the next wave.
5. Send the user a one-line progress note per wave: wave, tasks done, checks, open findings.

## 6. Escalate, recover

- **Child blocked with a question:** answer from context. Ask the user only when the answer changes the
  outcome and there's no safe default.
- **Failed, low confidence, or a second review failure:** create a new task **one tier up**. Include the
  previous report and the findings. If a T3 child fails, do it yourself.
- **Provider error or quota:** mark the provider *cooling* for the session. Retry on the failover
  instance (`codex_hub`, another `antigravity_N` seat) or the next roster model in the same tier, same
  cost class first, and tell the user. If a model the user asked for is unavailable, say so. Never swap
  silently.
- Cancel orphaned or replaced tasks with `task_cancel`. Fix small review findings yourself; don't start
  a child for them.

## 7. Finish

1. **Final integration review:** a T3 review of the whole change set against the acceptance criteria.
   Use a different family than most authors.
2. Every acceptance check passes on the final head, run by you. PRs are merged or handed off per policy.
   Every PR is linked (`link_pull_requests`). Watches are either set for handoff
   (`watch_pull_request until:"checks"`) or removed.
3. **Update the roster track record:** per model, tasks done, first-pass review rate, escalations,
   standout strengths and failures. This makes routing smarter next time.
4. **Report to the user:** what shipped, PRs, checks, deferred findings with reasons, and a per-model
   table: tasks, tiers, effort used, first-pass review rate, cost class.

## Never

- Let a T0 Light child write correctness-critical code, or review code above its tier.
- Run parallel writers in the same checkout.
- Run a free or open-weight model below its maximum available effort.
- Put secrets in any brief, or send a task to a free or third-party endpoint against the user's data
  policy.
- Drop or swap a model the user picked without telling them.
- Merge without a passing review, green required checks, no unresolved threads, and the user's merge
  policy. Always pass `expectedHeadSha`.
- Claim a check you didn't see pass. Defer a critical or high finding without the user's OK.
- Push, deploy, delete data, or touch off-limits paths without the user's approval.
