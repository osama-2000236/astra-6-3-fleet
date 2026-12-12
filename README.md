# Astra 6.3 Fleet

[![Skill](https://img.shields.io/badge/T3%20Code-skill-6f42c1)](./SKILL.md)
[![License](https://img.shields.io/github/license/osama-2000236/astra-6-3-fleet)](./LICENSE)
[![Issues](https://img.shields.io/github/issues/osama-2000236/astra-6-3-fleet)](https://github.com/osama-2000236/astra-6-3-fleet/issues)

A reusable T3 Code skill for leading mixed-model teams across small fixes, large plans, long task queues, and PR review cycles. Astra 6.3 Fleet routes work by capability, effort, cost class, and track record while keeping a quality gate around every change.

## What it does

- Plans work in dependency-aware waves for small or very large projects.
- Routes research, implementation, design, tests, reviews, and audits to suitable models.
- Supports Codex, Claude, Gemini, OpenCode, ACP agents, free models, and open-weight models.
- Runs free and open-weight models at their highest available effort.
- Keeps an editable roster with add, update, remove, bench, policy, and validation commands.
- Uses isolated worktrees for parallel writers and independent reviews.
- Drives PRs through checks and review before merge according to your policy.
- Learns from review outcomes and improves future routing.

## Install

Copy this repository directory into your skills directory. T3 Code users can install it at `~/.codex/skills/astra-6-3-fleet`. The skill is also compatible with agent skill directories that load `SKILL.md`.

Invoke it with `/astra-6-3-fleet run <goal>` or say `use astra-6-3-fleet`. Slash-style team commands are
available inside the skill:

```text
/astra-6-3-fleet team list
/astra-6-3-fleet team menu
/astra-6-3-fleet team add opencode/kimi-k3.1-pro tier=heavy cost=open-weight
/astra-6-3-fleet team remove kimi
```

Any provider can be added with either an ID or separate fields. This is useful when a provider's model
name contains slashes:

```text
/astra-6-3-fleet team add provider=claudeAgent model=claude-opus-5-5 tier=heavy cost=subscription tags=architecture,review
/astra-6-3-fleet team add provider=antigravity_3 model=gemini-4-neon tier=mid cost=subscription tags=long-context,vision
/astra-6-3-fleet team set kimi id=opencode/nvidia/kimi-k3.1-pro tier=heavy,mid roles=review,research
```

The same fields work for every provider. The manager validates duplicates, preserves the model's track
record when its identity changes, and pins free or open-weight models to maximum effort.

Small tasks use a fast single-agent path. Large plans, risky changes, and explicit team requests use the
full routing and review workflow.

## Manage your team

The bundled manager uses only Python's standard library and stores the roster in `~/.astra-6-3-fleet/team.json`.

```powershell
python scripts/team.py team list
python scripts/team.py team menu
python scripts/team.py team add opencode/kimi-k3.1-pro tier=heavy cost=open-weight tags=backend,reasoning
python scripts/team.py team set kimi tier=mid roles=review,research notes="review-only until probation passes"
python scripts/team.py team remove kimi
python scripts/team.py team bench claude
python scripts/team.py team unbench claude
python scripts/team.py team policy budget=balanced prs=user-merges data=non-sensitive
python scripts/team.py team leader codex/gpt-6.3-astra@xhigh
python scripts/team.py team check
```

The leader must be an existing team member. Add a model first, then promote it with `team leader`.

You can also say “add Gemini as a heavy reviewer”, “remove Kimi”, or “show my team” when invoking the skill. The leader applies those changes before routing the project.

At kickoff, T3 Code capabilities are displayed as a provider-grouped checkbox panel. Check a model to
include it, uncheck it to bench it, or reply with `Add:` and `Remove:` lines. The panel includes only
providers that T3 Code reports as enabled and capable of child tasks.

## Workflow

![Astra 6.3 Fleet workflow](docs/t3-code-workflow.svg)

```mermaid
flowchart LR
    A[User goal] --> B[Detect capabilities]
    B --> C[Editable roster]
    C --> D[Plan waves]
    D --> E[Route by fit and effort]
    E --> F[Parallel worktrees]
    F --> G[Independent review]
    G --> H[CI and integration]
    H --> I[Track outcomes]
    I -.-> C
```

## Contributing

Issues and pull requests are welcome. Please include the use case, the affected workflow, and evidence from a real project when changing routing rules. Keep provider-specific behavior in `references/` and deterministic roster operations in `scripts/`.

1. Fork the repository.
2. Create a focused branch.
3. Run `python -m py_compile scripts/team.py`.
4. Run `python scripts/team.py team check` with a temporary `ASTRA_FLEET_HOME`.
5. Open a pull request with the behavior change and validation results.

Please read [CONTRIBUTING.md](./CONTRIBUTING.md) and the [Code of Conduct](./CODE_OF_CONDUCT.md).

## Sponsorship

If Astra 6.3 Fleet helps your work, sponsorship supports maintenance, provider research, and compatibility updates. GitHub's Sponsor button is enabled through `.github/FUNDING.yml`.

## License

MIT. See [LICENSE](./LICENSE).

