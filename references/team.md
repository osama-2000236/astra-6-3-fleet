# The team beyond Codex: other providers, free and open-weight models

Astra leads, but the team is every capable model the user approves. This file covers the mandatory
kickoff question, power placement, the effort rules, provider options, and the routing habits that
make a mixed team cheap and strong.

## 1. Mandatory kickoff question: non-Codex subagents

Always ask this, unless the user's current request says "Codex only". Build the list from
`orchestrator_capabilities`: every provider with `canRunChildTask:true` and no constraints, other than
`codex`/`codex_hub`. Group the models:

- **Claude** (`claudeAgent`): e.g. Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5
- **Antigravity** (`antigravity`, `antigravity_2..6`): Gemini 4 Neon/Hydrogen/Carbon, Claude via
  Antigravity
- **OpenCode** (`opencode`): open-weight and free models (Kimi, GLM, Step, Hunyuan, `*-free`, …)
- **ACP agents**: Copilot, Mistral Vibe, Qoder CLI, …
- **Disabled providers** (list them by name): "enable in T3 Settings and reply if you want them"

Ask in the same batched kickoff question:
1. **Which join the team?** Multi-select, "none" allowed, plus "add any other model or provider".
   Resolve each extra name with `orchestrator_capabilities search:"<name>"`. If it isn't in the catalog,
   say so.
2. **Cost class of each pick.** Pre-fill, then let the user correct:
   - `free`: the id or label contains `free` or `:free`, or the user says it's free
   - `open-weight`: a known open family (see §2), on any host
   - `subscription`: covered by a plan the user pays for anyway (Claude, Antigravity, Copilot seats)
   - `paid`: metered API
3. **Data policy for free or third-party endpoints:** send any code / only non-sensitive tasks (public
   docs, generic code, tests) / never.

Render the answer as a selectable provider panel when the host offers checkboxes. Each row contains the
provider/model, tier, cost class, and roles. Existing members are checked, benched members are unchecked,
and newly detected catalog entries are unchecked. The user can reply with checked rows, `Add:` lines, or
`Remove:` lines. This avoids making the user remember provider IDs while still allowing any provider in the
T3 catalog. The local equivalent is `python scripts/team.py team menu`.

Save the answers in the roster. On later runs, show the saved team plus any **newly detected**
models, and ask "same team, or changes?". Never silently drop a model the user picked. If one is
unavailable, say so.

## 2. Recognize open-weight models

Families that are usually open-weight: Kimi/Moonshot, GLM/Z.ai, Qwen, DeepSeek, Llama, Gemma, Mistral
open releases (Devstral, Codestral, Mixtral), Step/StepFun, Hunyuan (`hy*`), MiniMax, gpt-oss,
Nemotron, Phi, OLMo. Confirm the license during scouting. If you're unsure, ask the user, or treat it
as `paid` until confirmed.

## 3. Place each model by power and fit

Scout each new model with the procedure in `models.md`, then decide:
- **Power tier.** Use Astra as the anchor.
  - *Heavy*: within ~5 points of Astra `high` on general indexes, **and** strong on agentic coding
    benchmarks.
  - *Mid*: about Astra `medium`.
  - *Light*: everything else.
- **Capability tags:** design, frontend, backend, reasoning, long-context (window size), vision, fast,
  writing, security, tool-use reliability.
- A model with weak or unknown **tool use / edit reliability** does research and review only. It
  doesn't implement until probation (§6) proves otherwise.

## 4. Effort rule (non-negotiable)

| Cost class | Effort to send |
|---|---|
| `free` | **Maximum available, always** |
| `open-weight` (any host) | **Maximum available, always** |
| `subscription` | By tier, like Astra. Maximum if the user says the quota is plentiful |
| `paid` | By tier, cost-aware (Fable 5.2 is ~4-8× Astra per task, so use it selectively) |

- **"Maximum available"** means the highest effort value that `orchestrator_capabilities` lists for
  that exact model, ignoring non-effort values (`t3:default`, `none`, `minimal`). Order:
  `ultrathink` > `ultra` > `max` > `xhigh` > `high` > `medium` > `low`. Examples:
  - `opencode/subq-savant-1.4-free` → `variant:"max"`
  - `zai-glm-5-3-flash-vibe-free` → `thinking:"max"`
  - `nvidia-kimi/kimi-k3.1-pro` → `variant:"max"`
  - `tencent/hy3` → `variant:"high"`
- Why: the marginal cost is zero or near zero, so you buy quality with reasoning tokens. Max effort
  also narrows the gap to frontier models.
- The model has no effort option: add to its brief "Think deeply. Verify every claim and re-run checks
  before reporting."
- The provider rejects the max value: use the next highest **accepted** value and record it.
- A max-effort run hangs or times out twice: bench the model for this session. Don't lower its effort.

## 5. Provider options (confirm the ids in capabilities every session; they change)

| Provider | Effort key | Full-access / autonomy | Role-specific option |
|---|---|---|---|
| `codex`, `codex_hub` | `reasoningEffort` | `runtimeMode:"full-access"` | `serviceTier:"default"` |
| `claudeAgent` | `effort` (… `max`, `ultrathink`) | `runtimeMode:"full-access"` | Leave `fastMode` off unless speed is needed |
| `antigravity`, `antigravity_2..6` | `thought_level` | `runtimeMode:"full-access"` | Instances are usually separate seats: round-robin them |
| `opencode` | `variant` | `runtimeMode:"full-access"` | `agent`: `build` = implement, `critic` = review, `plan` = research |
| `acpRegistry_copilot` | none | `allow_all:"on"` | `mode`: `…#autopilot` = implement, `…#plan` = research |
| `acpRegistry_mistral_vibe` | `thinking` | `mode:"auto-approve"` | — |
| `acpRegistry_qoder_cli` | `reasoning_effort` | `mode:"yolo"` | — |

Children never get more access than the leader. If the user wants full access and the leader isn't
full-access, ask them to switch the thread first.

## 6. Smart routing habits

1. **Free-first inside a tier.** Prefer a free or open-weight model when all of these hold:
   - It is placed at or above the task's tier and fits the category.
   - It passed probation.
   - The data policy allows the task.
   A free author **always** gets a reviewer of a stronger or different family at ≥ the tier (usually
   Astra).
2. **Probation.** A new external model's first 2 tasks are isolated T0/T1 tasks, each reviewed.
   - Both pass: eligible for its placed tier.
   - One fails: demote it one tier.
   - Two fails at Light: research-only for the rest of the session.
3. **Free extra eyes.** On T2/T3 work, add one free or open-weight reviewer at max effort in parallel.
   It is a *bonus* reviewer and never replaces a required one. Diversity costs nothing.
4. **Best-of-N for hard calls.** For a hard bug, a design choice, or an architecture choice, 2-3
   free/open models at max effort propose diagnoses or options in parallel. Astra judges, then
   implements or delegates the winner.
5. **Bulk work goes free first:** recon maps, inventories, first-draft tests, doc drafts, log
   triage, and changelogs.
6. **Spread across quota pools.** Distribute live children over providers and instances. Per-provider
   caps: free endpoints 2 at a time, others 4.
   - On a 429, quota, or auth error: mark that provider *cooling* for the session and re-dispatch the
     same brief to the next model in the same tier, same cost class first. Tell the user in the
     progress note.
7. **Context fit.** Never send a model more input than its window. Long-context models get
   whole-repo sweeps. Otherwise split the work.
8. **Critical path to the fastest capable model.** Slow free models take work that isn't blocking.
9. **Secrets never travel.** No `.env` files, keys, tokens, or credentials in any brief. Free or
   third-party endpoints follow the data policy strictly.
10. **Learn.** After every task, log the model, tier, effort, review outcome, and escalation in the
    ledger. At the end, roll the results into the roster track record, and re-place tiers when the
    evidence says so.
11. **Report honestly.** The final report has a per-model table: tasks, tiers, effort used,
    first-pass review rate, cost class.
