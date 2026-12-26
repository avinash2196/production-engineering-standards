# PDD Gap Fixes — December 2026 (batch I): what the user approves is what gets published

Status: applied for 0.16.4; trial pending. The user answered the request to approve this plan on 2026-12-26 with "make sure we fix copilot as well", taken as approval with that condition; the merge of the PR confirms it. One PR into `main`, then tag `v0.16.4`. Brief F S1–S6 and S8 stay in 0.17.0.

## Evidence

All from the Voice-Narration run of 2026-12-25 and 26 (`public-readiness-fixes`, `library-and-history-fixes`; plugin 0.16.2, then 0.16.3). "Step" is the step in the run record.

| ID | Step | What happened | Class |
| --- | --- | --- | --- |
| I1 | 5b | The user approved one PR title, PR body and commit message; `prepare-pr` stop 2 published rewritten ones. When the main chat saved the drafts to files itself (steps 19–20 and 27), the published text was identical to the approved text. | Plugin: stop 1 saves the draft nowhere, and stop 2 says "commit with the message drafted again". |
| I2 | 5b | Stop 1 reported no findings and only "considered" some outdated README lines. Stop 2 published the same lines as a Medium finding. | Plugin: stop 2 drafts the findings again, in a separate context. |
| I3 | 30 | The cleanup of a planning dry run deleted a `logs` folder without checking whose it was. Nothing of value was lost. | Plugin: the rule says to delete the disposable copy, not to delete only what the run created. |
| I4 | 27 | `prepare-pr` reported that the PR had no automated checks. They started seconds later. | Plugin: nothing says how to report checks after a push. |
| I5 | 16 | A RED test still passed when the condition it protects was removed from the fix. The dry run showed only "fails before, passes after". | Plugin: the dry run asks for no such check and rules out further probes. |
| I6 | 10 | The generated instruction file says "never RED and GREEN together", but the skill allows a paired plan. | Plugin: the paired-plan exception is missing from both instruction templates, `README.md` and `docs/getting-started.md`. The templates also say a fix work item has "one milestone", while the skill gives a behavior fix a RED and GREEN pair. |
| I7 | 18, 25 | After a manual browser check, the main chat edited the status lines by hand. | Plugin: no command records the result of a check that a `Waiting` milestone waits for. |
| I8 | 32, 33 | Two work items shared one PR. The findings of one were missing from the PR text, and nothing said which run pushes. | Plugin: `code-review` RV1 expects one work item per PR; `prepare-pr` does not say what to do otherwise. |
| I9 | User feedback | The user asked why a second work item existed. Nothing had said that it was outside the first one's scope, or how many approvals it would add. | Plugin: Fix Work Items does not ask for this. |

## Decisions

| ID | Decision | Why |
| --- | --- | --- |
| D1 | Stop 1 saves the exact draft in `docs/.ai/<work-item>/PR-Draft.md` (branch mode: `docs/.ai/PR-Draft.md`). The `go` digest covers it. It is never committed, and stop 2 deletes it after publishing. | The two stops share no memory. A temporary folder does not survive a new chat, which Copilot needs for stop 2. |
| D2 | One PR per work item stays the default. When the branch already has another work item's open PR, stop 1 asks: a separate branch (recommended), or share the PR. | A shared PR is larger to review, but the user may want it, as in this run. |
| D3 | The result of a manual check is recorded by running `implement-approved-plan` again with the result. No new command. | The milestone resumes on the same approved plan, as `Waiting` already says. |
| D4 | The out-of-scope notice (I9) informs only. It adds no approval step. | `capture-requirements` already stops for the user. |

## Change plan

No other rule changes, and no approval is removed. Every rule goes into both the Copilot files (`.github/`) and the Claude Code files (`.claude/`), and the tests check both.

| # | Fixes | File | Change |
| --- | --- | --- | --- |
| 1 | I1, I2 | `prepare-pr`, stop 1 | The heading "writes nothing" becomes "writes only the draft". Step 6 saves the PR title, PR body (with its findings), commit message, list of files to commit, and target (new PR, or the branch's open PR) in the draft file, and the report shows that text in full. Something noticed is either a finding or dropped with its reason, never only "considered". |
| 2 | I1 | `prepare-pr`, stop 1 step 7 | The digest covers the files to commit and the draft file. The draft file is never in the list of files to commit. |
| 3 | I1, I2 | `prepare-pr`, stop 2 | Uses the title, body and commit message from the draft file word for word. It never drafts or reviews again. If it notices a new problem, it stops without committing and reports it. A changed or missing draft fails the digest check, which returns to stop 1. To change the text, the user says what to change and stop 1 runs again. After the PR is opened or updated, it deletes the draft file. |
| 4 | I4 | `prepare-pr`, stop 2 | After the push, read the checks once and report them as passed, failed, running, or "not started yet — look again". Say "no checks" only when the repository has no CI configuration. Never poll. |
| 5 | I8 | `prepare-pr`, stop 1 and stop 2 | D2. When the PR is shared: each work item keeps its own review, digest, `go` and commits; the runs go one after the other, and each pushes its own commits; the draft keeps the other work item's section and its findings unchanged. |
| 6 | I3 | `implementation-planning` Planning-Time Dry Run | Create one new, uniquely named folder for the run and put everything in it. Delete only that folder. Never delete a file or folder the run did not create, even in a temporary location; list it instead. |
| 7 | I3 | `prompt-driven-development/execution.md` Plan Progress | The same limit for every command: cleanup removes only what that run created. |
| 8 | I5 | `implementation-planning` Planning-Time Dry Run | For each new test of a condition that must block, hide, limit or reject something, remove only that condition from the scratch copy and confirm that the test fails. Run only that test, once per condition. A test that still passes is corrected before the plan is presented. A check that does not fit the 10-minute budget is listed as not done. The "no probes beyond" sentence names this as its one addition. |
| 9 | I6 | Both instruction templates, `README.md`, `docs/getting-started.md` | Name the paired plan as the one exception: one Implementation Plan and one approval, with RED still executed and recorded before GREEN. The fix row in Command Routing says "the fewest milestones: a RED and GREEN pair in one plan when behavior changes, otherwise one OTHER milestone". "One-milestone work item" in the same section changes to match. |
| 10 | I7 | `implement-approved-plan`, `execution.md` Plan Progress | D3. `Waiting` applies to every milestone type the command runs, not only OTHER, and covers a manual check the approved plan names. The `Next:` line then gives the command: `implement-approved-plan <work-item> <milestone> result: "…"`. That run applies no code. It confirms the files still equal the approved plan, records the result with who ran it and when, updates the milestone and plan status, and completes the milestone only when every criterion is met. A failed check is recorded and stops as any failed verification does. |
| 11 | I9 | `milestone-types.md` Fix Work Items | When work comes from a finding, or was noticed during another work item, the report that proposes it says: "Outside the scope of `<work item>`", whether that work item can finish without it, and which approvals it adds. The minimum is requirements, Plan, one Implementation Plan, the `prepare-pr` go, and the Final Review decision. |
| 12 | I9 | `capture-requirements`, `prepare-pr`, `review-code` | One line each: apply item 11. `capture-requirements` says it before its first question. |
| 13 | — | `docs/getting-started.md` | The `prepare-pr` paragraph says that it writes only the draft, and that this text is published unchanged. |
| 14 | — | `tooling/scripts/validate_repository.py` | Required wording for items 1–8 and 10–11, in both trees. |
| 15 | — | `tooling/tests/` | New `test_run_defects.py`, covering items 1–13 in both trees, and mutation tests for the validator checks. Two existing assertions change because their wording does: the "writes nothing" heading (`test_prepare_pr.py`) and "A fix work item with one milestone" (`test_command_routing.py`). None is deleted. |
| 16 | — | Manifests, history | Version 0.16.4 in all four manifest places. This brief is marked applied, with word counts, and gets a row in the History README. |

Added while applying, for the Copilot condition:

| # | Fixes | File | Change |
| --- | --- | --- | --- |
| 17 | I1 | `code-reviewer` agent, both tools | The edit boundary allows `prepare-pr` to write and delete its draft file. |
| 18 | I7 | Both instruction templates, Command Routing | "Continuing work" names the command that records a manual check. A new Copilot chat loads only this file. |

Copilot runs `prepare-pr` stop 2 in a new chat, so it depends on the saved draft (D1). Its commands are used without the plugin prefix.

## Verification

- **Tests first:** the new tests are written first and shown to fail on 0.16.3, then pass.
- **Automated:** the validator and the full test suite (220 tests pass on `main` at `b2d3df1`), and word counts per command before and after.
- **Not covered by tests:** how the model behaves in a real run. Check it in the next project run after release: the published PR text equals the approved draft, and a manual check is recorded by the command.

| Words | 0.16.3 | 0.16.4 |
| --- | --- | --- |
| `prepare-pr` | 871 | 1,156 |
| `implement-approved-plan` | 1,251 | 1,364 |
| `capture-requirements` | 522 | 548 |
| `review-code` | 254 | 273 |
| `implementation-planning` | 3,424 | 3,524 |
| `execution.md` | 1,424 | 1,480 |
| `milestone-types.md` | 2,105 | 2,172 |
| Claude Code template | 1,618 | 1,689 |
| Copilot template | 1,568 | 1,639 |

Existing applications get the template changes only after they rerun `setup-claude-instructions` or `setup-copilot-instructions`.

## Not in this batch

- Lighter documents and reports for small fixes: S8 in brief F, 0.17.0.
- Smaller points from the same run: the user has to pass on a 40-character digest, a report did not check its own `Next:` command, and no PDD command says that the project instruction file is missing. Candidates for 0.17.0.
