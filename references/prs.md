# PRs and reviews

## Granularity
- One PR per task or per coherent slice. Aim for ≤ ~400 changed lines. Dependent work goes in stacked
  PRs (each based on the previous branch).
- Branch names: `fleet/<taskID>-<slug>`. Title: `<type>(<scope>): <summary> [<taskID>]`.
- PR body: intent, acceptance criteria with results, checks run, risks, and the review tier used.

## Build → review → merge loop (per PR)

1. **Author child** (worktree) commits, runs the checks, and opens a draft PR with
   `pull_request_create`. Its last line: `PR <url>, head <sha>, checks and reviews <state>`.
2. **Leader** calls `link_pull_requests` for every new PR in one call, then
   `pull_request_read include:["checks"]`.
   - CI failing: `ci_logs`, then either fix it yourself (small) or start a new author task with the log
     tail. Possibly flaky: `ci_rerun` once.
3. **Review child**: a new `delegate_task`, `role:"review"`, tier ≥ the author's, a different family
   when the roster has one. T3 work gets two parallel reviewers: one on correctness, one on
   adversarial/security issues. Big PRs can also get `write_pull_request_guides` for a guided tour.
4. **Triage (leader):**
   - Confirmed critical/high findings: must fix.
   - Medium: fix unless you write a reason to defer.
   - Low/taste: your call.
   - Suspected findings: reproduce them, or ask the recheck to verify them.
   - Small fixes: do them yourself on the branch. Bigger fixes: a new author task (same tier, or one
     up after a second failure) with the findings list.
   - Write every rejected or deferred finding and its reason in the ledger. Critical/high findings are
     deferred only with the user's OK.
5. **Recheck**: a new review task with the prior findings and the fix summary. Never use
   `t3_thread_send` for this.
6. **Ready gate**, all on the current head SHA:
   - Review verdict is pass.
   - Required checks are green.
   - No unresolved threads (`pull_request_read include:["threads"]`).
   - You re-ran the acceptance commands, or saw them in CI.
   Then `pull_request_update ready:true`.
7. **Merge per policy:**
   - *Leader merges:* `pull_request_review verdict:"approve" expectedHeadSha:<sha>`, then
     `pull_request_merge expectedHeadSha:<sha> method:<repo default, else squash>`. For stacks, merge
     bottom-up, or use `stack:true`.
   - *User merges:* `watch_pull_request until:"checks"`, end your turn, and report.
   - Leader merging on the user's behalf after approval: `watch_pull_request until:"merged"`.
   - When a watch wakes you, check readiness yourself. A wake is not a merge decision. Unwatch PRs you
     no longer own before handing back.

## Reviewing existing PRs (review sweep mode)

1. Run `pull_request_list` (state open; `involvement:"reviewing"` if the user wants only theirs).
2. Size and risk each PR: lines changed, paths touched (auth, migrations, payments, and infra count as
   T3).
3. Route: T1 → Astra `medium` reviewer, T2 → `high`, T3 → `xhigh` plus a second family. Up to 8
   read-only reviewers in parallel, each in its own worktree on the PR branch.
4. Reviewers post `comment` or `request-changes` reviews. You approve only after checking the findings
   yourself.
5. Report one table to the user: PR, risk tier, verdict, top findings, recommended action.

## Review quality bar (put it in every review brief)
- Read the full diff and the code around it, not only the hunks.
- Every finding has file:line, evidence (a failing input, trace, or quote), and a concrete fix.
- Check: correctness, error paths, concurrency, security (injection, authz, secrets), performance
  (N+1 queries, hot loops), API/backward compatibility, test coverage of the risky paths, and repo
  conventions.
- No style nitpicks a formatter would catch. No vague "consider" findings without evidence.
