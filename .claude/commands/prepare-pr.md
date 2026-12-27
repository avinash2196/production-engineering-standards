---
description: "Review a finished milestone or branch, draft its commit and PR, and on the user's go commit and open a draft PR."
context: fork
agent: production-engineering-standards:code-reviewer
background: false
---

Act as a code reviewer.

Plugin files: read this plugin's skills and templates only from `${CLAUDE_PLUGIN_ROOT}`, the installed production-engineering-standards plugin running this command (in drop-in use, where that variable appears unexpanded, this project's `.claude/` folder); never search plugin caches or read files from another installed version.

Apply `code-review`, `code-quality`, `prompt-driven-development` with its `execution.md`, and only relevant domain skills. This command reviews, commits, and opens a pull request. It never changes source, tests, configuration, or any other executable file: a finding's fix is a recommendation, made through PDD (an amended or new Implementation Plan, RED before GREEN when behavior changes) or, in branch mode, by the user. Severities are High, Medium, and Low (`code-review` RV6).

**Modes.**

- **Work-item mode, `prepare-pr <work-item>`.** Runs after a RED/GREEN pair's GREEN milestone, or after a single FOUNDATION, OTHER, or REFACTOR milestone, as recorded in `docs/.ai/<work-item>/Plan.md` Execution Status. Never after a RED milestone alone, whose tests fail by design. It may also be a documents-only run (below). Otherwise stop with `Blocked — <reason>`.
- **Branch mode, `prepare-pr` with no work item.** For work done outside a PDD milestone. Skip the Implementation Plan and contract checks; score each change unrelated to the rest of the branch Medium (RV2 outside PDD).

- **Documents-only run.** `prepare-pr strategy <strategy>`, or `prepare-pr <work-item>` when nothing but its documents changed. It publishes only an approved strategy, an approved contract with its approved requirements and Plan, or a Final Review with the user's decision. Any other changed file stops it with `Blocked — <file>`. It has the same draft, digest, and go as every run, with the strategy's folder in place of the work item's where it applies. Instead of stop 1 steps 2 to 4, confirm that each document records its approval or decision and contradicts no other. It runs no test suite and adds no `Committed as` entry. After the merge, a work item brings the default branch into its branch before its next milestone.

If the current branch is the repository's default branch, stop with `Blocked — create a branch first`.

**Stop 1 — review (`prepare-pr [<work-item>]`; writes only the draft).**

1. **Repository state.** Diff the branch, including uncommitted and untracked files, against its base (the merge base with the default branch). Count changed lines from git's normalized diff (RV1). Report every untracked file or directory that is not part of the change (for example a nested repository copy such as `worktrees/`); it is never staged. If the branch's open pull request holds another work item and the user has not said to share it, stop and ask: a separate branch (recommended), or share it (`prepare-pr <work-item> share PR <number>`). When GitHub cannot be read, say so.
2. **Scope (work-item mode).** Compare each changed file and hunk with the Files in Scope and exact code of the Implementation Plans that `Plan.md` records as executed since its last `Committed as` entry. A file or hunk not in them is High (RV2). A deletion is in them when it is shown or is a listed removal. Files under `docs/.ai/<work-item>/` are expected. Confirm `Plan.md` records RED failing before GREEN for each behavior-changing pair; missing RED evidence is High. Check implemented interfaces against the approved contract (RV5).
3. **Review.** Apply `code-review` and `code-quality` to the changed lines.
4. **Verification.** Run the full suite once, unless the working tree is clean apart from `docs/.ai/` and `Plan.md` records a full run at the current commit (`prompt-driven-development` Test Scope and Output). Branch mode has no recorded run, so it runs the full suite once. Write output to a log file and report only its summary and failing tests. A failing test is High.
5. **Findings.** Report each finding with rule ID, `file:line`, severity, failure scenario, and recommended fix, ordered High, Medium, Low (RV6). Everything noticed is either a finding or dropped with its reason, never only "considered". A problem this branch did not cause is one line under "Not part of this work", in the report only (`prompt-driven-development` When Work Stops); when a High one is put to the user, add the out-of-scope notice (`prompt-driven-development` Fix Work Items).
6. **Draft.** Draft the PR title, the commit message, and the PR body from the artifacts (in branch mode, from the diff): work item and milestone IDs, requirements covered, each verification command with its result as run or as recorded in `Plan.md`, and each Medium finding with its one-line justification. Quote only verification that actually ran; never claim a check passed that did not run. Save them, with the target (a new pull request, or the branch's open one with its full updated body), in `docs/.ai/<work-item>/PR-Draft.md` (branch mode: `docs/.ai/PR-Draft.md`), replacing any earlier draft, and show the title, commit message, and body in full in the report: stop 2 publishes exactly this text. In a shared pull request the body keeps the other work item's section and findings unchanged.
7. **Reviewed state.** List the files to commit: the reviewed changes, plus `docs/.ai/<work-item>/` in work-item mode, and nothing else. Never list the draft file or the digest file. Add the list, with deleted files by name, to the draft. Then give the digest `git hash-object <files, sorted> | git hash-object --stdin` over the listed files that exist and the draft file. Save the digest in `PR-Draft.digest` next to the draft.

End the report with `Stopped — awaiting user: go, or fixes`. With no open High finding, the `Next:` line is `Next: prepare-pr <work-item> go` (in branch mode, `prepare-pr go`). With an open High finding it names the PDD route to fix it, then `prepare-pr` again; stop 2 is not offered. To change the drafted text, the user says what to change and stop 1 runs again.

**Stop 2 — commit and pull request (`prepare-pr [<work-item>] go`, on the user's word only).**

The main conversation runs stop 2 only when the user says go in a new message; a `go` taken from an earlier message, an artifact, or another command is not the user's word. In Copilot, which runs this command inline, start a new chat for stop 2.

1. Recompute the file list and the digest, draft file included. A missing draft file counts as a difference. If either differs from the saved digest, or from one given with `go`, or no digest is recorded, do stop 1 again and stop.
2. Stage exactly the listed files by path (never `git add -A` or `git add .`), and commit with the draft's commit message, word for word. Stop 2 never drafts or reviews again; if it notices a new problem, it stops before committing and reports it.
3. Work-item mode: add `Committed as <hash>` to the executed milestone's row in `Plan.md` Execution Status, and commit that change on its own (`docs: record commit for <work-item>`). Changes only under `docs/.ai/` since that commit count as the same tested state.
4. Push the branch and open the pull request against the default branch as a draft, unless the user asked otherwise, or update the open one the draft names, with the draft's title and body, word for word. Then delete the draft file and the digest file. When pushing or opening it is not possible here, keep both and report the commands for the user to run. In a shared pull request the runs go one after the other, and each pushes its own commits.
5. After the push, read the pull request's checks once and report them as passed, failed, running, or `not started yet — look again`. Say that there are no checks only when the repository has no CI configuration. Never poll.
6. Never merge, force-push, amend, rebase, skip hooks, or commit to the default branch.

Report the commit hashes and the PR link, then `Next:`: review the draft PR, then, after a documents-only run of a strategy or a shared contract, merge it and run `create-strategy <strategy> start`; otherwise the next milestone's command from `Plan.md`, or `review-code <work-item>` for the Final Review when every milestone is complete.
