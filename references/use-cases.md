# T3 Code use cases

These examples show how the skill behaves in common T3 Code workflows.

## Small bug with a known test

```text
/astra-6-3-fleet run Fix the null handling in src/api/users.ts. Add the smallest regression test and run the existing test command.
```

The fast path uses one capable model, keeps the brief small, and skips a fleet when the change is isolated.

## Large feature across independent modules

```text
/astra-6-3-fleet run Build organization-level billing limits across the API, database migration, dashboard, and tests. Plan dependencies first and use isolated worktrees for parallel tasks.
```

The leader scouts the repository, writes acceptance checks, schedules waves with `delegate_task`, routes each
slice by capability, and runs independent review before integration.

## Existing PR review sweep

```text
/astra-6-3-fleet run Review every open PR for this repository. Prioritize security, data migrations, regressions, and missing tests. Return findings with file and line references.
```

Read-only review tasks go to the cheapest capable models. High-risk findings receive a stronger cross-family
reviewer. The leader does not merge until checks and review evidence pass.

## Add a provider during the task

```text
/astra-6-3-fleet team add provider=claudeAgent model=claude-opus-5-5 tier=heavy cost=subscription tags=architecture,review
/astra-6-3-fleet team set opus id=claudeAgent/claude-opus-5-5 tier=heavy roles=review
```

The roster change is applied first, shown to the user, and used for the next dispatch wave.
