# Models: scouting, fit, roster, ledger

## Task categories (route by these)

`architecture` · `backend-logic` · `frontend-ui` · `visual-design` · `debugging` · `tests-qa` ·
`security` · `code-review` · `docs-writing` · `research-recon` · `data-migration` · `devops-ci` ·
`mechanical` (renames, formatting, boilerplate from an exact spec)

## Baseline profiles (web research 2026-12-12; refresh after 30 days or when a model ships)

These are starting points. Real track record in `~/.astra-6-3-fleet/roster.md` overrides them. Numbers
come from search summaries of vendor and third-party pages (openai.com, artificialanalysis.ai,
designarena.ai, the-decoder.com, and others). Treat them as directional.

### GPT-6.3 Astra (`codex` / `codex_hub`, key `reasoningEffort`): the default for every tier
- Released 2026-12-11. OpenAI flagship. 1.05M context. Native audio/video input.
- **Pricing (API, ≤272k input):** $8/M input, $0.40/M cached input, $10/M cache write, $40/M output
  (reasoning tokens bill as output). If a request goes over 272k input, the **whole request** bills at
  2× input and 1.5× output. Fast/priority processing costs **2×**.
- **Effort ladder.** Cost grows mostly through reasoning (output) tokens:

| Effort | Evidence | Use for |
|---|---|---|
| `low` | AA Intelligence Index ≈ 43 (a big drop from the top) | Read-only, mechanical, exactly specified edits only |
| `medium` | OpenAI's recommended day-to-day setting; best cost per task | T1 work, most tests, docs, routine reviews of T1 work |
| `high` | Deeper multi-step logic. Some sources call it the default | T2 features, refactors, hard bugs, T2 reviews |
| `xhigh` | Close to peak capability at well under max cost | Leader; T3 work and reviews |
| `max` | Peak ≈ 64 AA index, ≈ $6.13 per AA task | A stuck T3 problem, or a release audit the user approves |
| `ultra` | Shown in T3 capabilities. Only community sources describe it (maximum depth, edge-case search) | Treat like `max`: only with the user's OK |
| `persistent` | Works autonomously up to ~24h. ≈ 63 AA (between xhigh and max) at about **3× max cost**. `codex` instance only | Never a default. Only a long, self-verifying goal on its own branch with a strict test command, approved by the user |

- **Strengths:** agentic coding (Terminal-Bench 4.1 67.3%, ≈ $4.40/task), science/research,
  full-stack apps, UI with heavy logic or state, steerability. Very token-efficient: about 4-8× cheaper
  per finished task than Claude Fable 5.2 at similar scores.
- **Weaker:** pure visual polish, where Fable 5.2 edges it on human-preference design arenas.

### Claude Fable 5.2 (`claudeAgent`, key `effort`)
- Matches or edges Astra on raw scores (AA 64.8). Top of DesignArena-style UI leaderboards for
  aesthetics, typography, spacing, and micro-interactions.
- About 4-8× the cost per task (AA ≈ $26.54). Use it **selectively** for `visual-design`/`frontend-ui`
  T2 tasks, and as a cross-family design reviewer.

### Claude Opus 5.5 / Sonnet 5.5 (`claudeAgent` key `effort`; `antigravity` key `thought_level`)
- Opus: architecture, audits, multi-step refactors, backend. A strong **cross-family reviewer** for
  Astra-authored code. Below Fable on UI polish.
- Sonnet: a cheaper Mid option for code and writing in the Claude family.

### Gemini 4 Neon (`antigravity`, key `thought_level`)
- AA ≈ 61.5 at ≈ $6.44/task. Very large context, fast, good for prototyping and whole-repo sweeps.
  Multimodal (screenshots, mockups). A good third family for diverse reviews and big read-only scans.

### Others in this T3 install (unprofiled; scout before trusting)
- `claude-haiku-5-5`, `gpt-6-luna`, `glm-5.3-flash`, `kimi-k3.1-pro`, `step-5-preview`, and similar:
  candidates for Light-tier bulk reading. Before giving one real work, run one small checked task and
  record the result.

## Default routing by category (balanced budget)

| Category | First choice | Reviewer (different family preferred) |
|---|---|---|
| architecture, security, data-migration | Astra `xhigh` (or the leader) | Opus 5.5 high + Astra `xhigh` adversarial |
| backend-logic, debugging, devops-ci | Astra `high` (T2) / `medium` (T1) | Opus 5.5, or Astra one tier up |
| frontend-ui with logic/state | Astra `high` | Fable 5.2 for UX, Astra for logic |
| visual-design, UI polish, design system | Fable 5.2 `high` (if enabled), else Astra `high` | Astra `high` (logic, a11y, perf) |
| tests-qa | Astra `medium` | Astra `high` checks the coverage of risky paths |
| docs-writing | Astra `medium` (Sonnet if enabled) | Leader skim |
| research-recon, mechanical | Astra `low` (or a scouted Light model) | Leader spot-check |
| huge read-only sweeps (>272k) | Gemini 4 Neon, or split the sweep across Astra children | Leader |

Cost rules from the pricing:
- Keep every child's context **under 272k input tokens**. Split big sweeps instead of crossing the
  long-context price cliff.
- `codex_hub` defaults `serviceTier` to `priority` (2× cost/quota). **Always pass
  `serviceTier:"default"`** unless the user asks for speed.
- Reuse stable prompt prefixes (same brief header) so cached input ($0.40/M) applies.

## Scouting procedure (for new or unprofiled models)

Send one Light research child (Astra `low`, `role:"research"`) with this brief. The child has web
access:
> For each model in [list], search current (≤ 60 days) sources: vendor announcements, Artificial
> Analysis, LMArena/WebDev/DesignArena, SWE-bench/Terminal-Bench, and serious user reports. For each
> model, return: release date, context window, price per M tokens (input/cached/output), effort levels,
> and a 1-5 strength score per category [the category list above] with one cited source per score.
> Also return its known weaknesses. Mark claims that appear in only one source as "unverified". ≤ 40
> lines per model. No marketing adjectives.

Merge the result into the roster with today's date. When sources disagree, keep both and trust track
record.

## Roster template: `~/.astra-6-3-fleet/roster.md` (global, reused across projects)

```markdown
# Astra 6.3 Fleet roster. Updated YYYY-MM-DD
Leader: codex/gpt-6.3-astra @ xhigh
Heavy: codex/gpt-6.3-astra @ high|xhigh ; claudeAgent/claude-fable-5-2 @ high (design)
Mid:   codex/gpt-6.3-astra @ medium ; <open-weight model> @ MAX (probation passed)
Light: codex/gpt-6.3-astra @ low ; <free model> @ MAX
Failover: codex_hub (serviceTier=default)
Non-Codex team (user-approved): <provider/model : cost class : tier : tags>
Data policy for free/third-party endpoints: any | non-sensitive only | never
Budget: balanced | PR policy: pr-per-task, user merges | Off-limits: ...

## <provider>/<model>
- Cost class: free | open-weight | subscription | paid   Probation: pending | passed | demoted
- Key/efforts: reasoningEffort = low..max  (max effort to send if free/open-weight: <value>)
- Autonomy options: <e.g. mode=yolo / allow_all=on>   Context window: <n>   Tool-use reliability: ok | weak
- Profile (date, sources): category scores 1-5 ...
- Track record: tasks N | first-pass review X% | escalations N | notes
```

## Ledger template: `<repo>/.fleet/ledger.md` (per project; add `.fleet/` to `.git/info/exclude`)

```markdown
# Fleet ledger: <project>
Goal: ...
Acceptance: 1) ... → `cmd`   2) ...
Policy: leader <model@effort> | budget <mode> | PRs <policy> | concurrency <n> | access full
Commands: build `...` | lint `...` | test `...`

## Tasks
| ID | Title | Cat | Tier | Model@effort | Cost class | Deps | Files | Status | taskId | Branch/PR | Review | Notes |

## Decisions
## Rejected or deferred findings (reason)
## Lessons → copy to roster track record at the end
```
