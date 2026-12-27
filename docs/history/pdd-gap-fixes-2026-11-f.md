# PDD Gap Fixes — November 2026 (batch F): large work, several work items, smaller skills

Status: S7 shipped as 0.16.1. S1–S6 and S8–S11 target 0.17.0; Q1–Q13 are answered. The 0.17.0 change plan below was approved and applied on 2026-12-26; trial pending. S8 and S9 were added on 2026-12-26 at the user's request, and S10 (a point to stop) the same day. S11 (a Copilot scope guard) was reported, approved and applied on 2026-12-27.

## Why this brief

After the 0.16.0 release the user named the biggest remaining problem: large requests are built in one or two passes. One requirements file and one Plan try to hold everything, so each Plan, Implementation Plan and review is too large to review well. The user wants to:

1. plan a large request first as several separate sets of requirements, then run them one at a time;
2. run independent work, for example different services, in parallel, each with its own requirements;
3. re-review requirements capture, milestone decomposition and the phase rules together, so the levels do not overlap;
4. check whether the skill files are still too large.

This brief carries the batch C predictions G1 (no reviewed home for architecture) and G3 (decomposition of multi-part work), which now have run evidence. G4–G6 (several services, mixed stacks, several repositories) are partly covered by item 2.

## Evidence

| ID | Source | What happened |
| --- | --- | --- |
| F1 | User, 2026-11-10 | "biggest problem was doing everything together in one/two builds". |
| F2 | scribe `platform-libs-v1` (brief E, G3 row) | One work item held five libraries and about 39 requirements. The session asked whether to split per library or per layer; the plugin had no rule above the milestone level. |
| F3 | Traffic `initial-build` (brief E, G1 row) | The model wrote its own `Architecture-Proposal.md` (AP-D01–AP-D06) before the Plan, because no PDD artifact holds architecture decisions. |
| F4 | scribe platform run notes (brief C) | Seven services, one repository each. The architecture was settled in conversation and written into the product-level `docs/requirements.md`; a non-PDD `docs/roadmap.md` tracked the order across repositories (G1, G6). |
| F5 | Skill sizes on `main` at `v0.16.0` | `prompt-driven-development` 7,514 words (about 10k tokens), `implementation-planning` 3,287, `requirements-analysis` 1,996. Every PDD command loads the PDD skill in full. P3 removed only 7%, because the rest is distinct rules. |
| F6 | Brief E, rejected list | Parallel milestones inside one Plan were rejected: Plan Content Rule 1 keeps one linear order. Parallel *work items* were left to this brief. |
| F7 | Voice-Narration `public-readiness-fixes` and `library-and-history-fixes` (2026-12) | A batch of small fixes took 12 milestones and 9 Implementation Plans. Two documentation-only milestones (LM-3, PM-9) each had their own plan, review and commit. |
| F8 | Same run, plan sizes | A test-only plan had 1,710 lines and a removal plan 1,049, mostly diffs of removed code already approved by name. A 54-line guide had a 327-line plan. |
| F9 | User, 2026-12-26 | A smaller path must not cut any review: "that will be violation of our pdd idea itself". |
| F10 | User, 2026-12-26 | "it does not stop but keeping on adding more and more work". |
| F11 | Same run | Reviews of `public-readiness-fixes` (9 milestones) led to a second work item with 3 more. The Final Reviews of both then found two more defects older than either. |
| F12 | Plugin text, 0.16.4 | Every finding must carry a recommended fix (`code-review` RV6), also a pre-existing one. A fix is its own work item with its own Final Review. No rule says when to stop. |

## Today's levels

| Level | Artifact | What splits it |
| --- | --- | --- |
| Product | optional `docs/requirements.md` (read-only to commands) | nothing |
| Work item | `docs/.ai/<work-item>/` | nothing: the user names one |
| Milestone | `Plan.md` rows | Adaptive Milestone Decomposition |

Nothing turns one large request into several work items, records their order, or says which can run at the same time.

## Proposals (to decide)

| ID | Proposal | Files when applied |
| --- | --- | --- |
| S1 | **Size check before capture.** `capture-requirements` checks whether the brief holds more than one independently deliverable piece (separate capabilities, services, libraries, or repositories). If so, it stops and proposes a split instead of capturing one work item. | `requirements-analysis`, `capture-requirements` |
| S2 | **A strategy level above work items.** A reviewed artifact lists the work items, what each owns, the order between them, which can run in parallel, and the architecture decisions they share (G1). The user approves it before any work item's requirements. | new template; new command or a `capture-requirements` mode; PDD skill levels |
| S3 | **Shared contracts first.** When parallel work items talk to each other, the contract between them is delivered first, by its own work item (or the strategy's first step), and each consumer plans against the approved contract. | PDD skill, strategy template |
| S4 | **Parallel runs.** Each work item runs in its own branch or worktree and session. A work item starts only when the strategy's predecessors are done. Command Routing lists open strategies as well as open work items. `prepare-pr` and Final Review stay per work item. | PDD skill, instruction templates, Command Routing |
| S5 | **Architecture decisions (G1).** A reviewed home for decisions shared by several work items (service boundaries, data ownership, sync or async, broker, auth). Either part of the strategy artifact or its own file. | `architecture-design`, strategy template |
| S6 | **One review of the three levels.** Requirements capture, Adaptive Milestone Decomposition and the new strategy level, reviewed together: each split reason belongs to exactly one level, and none repeats another. | `requirements-analysis`, PDD skill, `create-plan` |
| S7 | **Split the PDD skill by use.** Keep a small core (lifecycle, authority, approval, fresh context) that every command loads, and move the rest into parts loaded only by the commands that need them (Plan rules for `create-plan`; milestone execution rules for execution; Final Review rules for reviews). Measure tokens per command before and after. | PDD skill split; command `Apply` lines; validator (mirrors, references); tests updated, never deleted |
| S8 | **Lighter documents for small fixes, with every review kept.** (a) Group small changes of the same kind into one milestone, unless its Implementation Plan becomes too long to review properly. (b) Leave out artifact sections that do not apply, instead of writing "nothing changes". (c) List removed code by file and name when `Plan.md` already approves the removal, and show in full only new or changed code. (d) A command's report gives the result and what needs a decision, not checks the artifact already holds; `prepare-pr` still shows the PR title, body and commit message in full, because that is the text the user approves (0.16.4, brief I). **Starting point:** the paired plan, one Implementation Plan for a small RED and GREEN pair, exists since 0.16.0 and is not part of this proposal. **Unchanged:** requirements, Plan, any contract and Implementation Plan are each approved before the next step; RED comes before GREEN; the user approves the commit and decides on the Final Review. | `requirements-analysis`, PDD skill (Adaptive Milestone Decomposition), `implementation-planning`, templates, command reports |
| S9 | **Small points left over from 0.16.4 (brief I).** (a) The user has to pass on a 40-character digest with `go`. (b) A report's `Next:` line names a command it has not checked. (c) No PDD command says that the project instruction file is missing. | `prepare-pr`, PDD skill (Fresh Context), PDD commands |
| S10 | **A point to stop.** Work is finished when its approved criteria are met. Problems that existed before are listed, not turned into new work; only a High one is put to the user. | PDD skill, `code-review`, `prepare-pr`, `review-code`, `review-production-readiness`, Final Review template |

## Open questions

Asked one at a time; each answer is recorded here.

| Q | Question | Answer |
| --- | --- | --- |
| Q1 | Where is the parallel work: several services in one repository, one repository per service, or both? | Both (user, 2026-11-10). The strategy names a repository for each work item. |
| Q2 | Strategy artifact: a new command (`create-strategy`) with its own folder, or a mode of `capture-requirements`? | A new `create-strategy` command with its own folder, approved before any work item's requirements (user, 2026-11-10). |
| Q3 | Architecture decisions (S5): inside the strategy artifact, or a separate `Architecture.md` reviewed with it? | Inside `Strategy.md`: one artifact, one review (user, 2026-11-10). |
| Q4 | Size check (S1): what makes a brief "too large" — a list of split reasons only, or also a number (for example more than about 15 requirements)? | Both: a named reason (separate services, libraries, repositories, or independently deliverable capabilities) or more than about 15 requirements (user, 2026-11-10). |
| Q5 | When may a dependent work item start: after its predecessor's Final Review, or after its predecessor's contract is approved? | When its input is approved: a consumer starts once the contract it depends on is approved; a dependency on another work item's code waits for that work item's Final Review (user, 2026-11-10). |
| Q6 | Skill split (S7): in 0.17.0 together with S1–S6, or first, as its own release? | First, as 0.16.1, with no rule changes, so projects save tokens now; S1–S6 follow in 0.17.0 (user, 2026-11-10). |
| Q7 | Grouping small changes (S8a): when is a grouped Implementation Plan too long to review properly — judgment only, or also a number of lines? | Judgment and a limit: split when the changes are not one kind, or when the plan passes about 500 lines, not counting removed code that is only listed (user, 2026-12-26). |
| Q8 | Sections that do not apply (S8b): which sections may be left out, and which must always stay? | A fixed keep-list: scope, exact code, tests and verification, risks, and approval always stay. Other sections may be left out, and one line names each one (user, 2026-12-26). |
| Q9 | How does the plugin show which work items are waiting, running or done, when branches and repositories cannot see each other? | `Strategy.md` stores no status. It is read from each work item's own artifacts, and the user is asked when one cannot be read (user, 2026-12-26). |
| Q10 | How do an approved strategy and shared contracts reach the parallel sessions? | Through a small documents-only PR that the user merges first (user, 2026-12-26; asked twice at the user's request, same answer). |
| Q11 | Who starts the parallel sessions? | The plugin does the setup: "i feel plugin should do it". It creates the worktrees; agents were compared and not chosen (user, 2026-12-26). |
| Q12 | Who checks that the finished parts work together? | A last integration work item when the parts talk to each other; otherwise the strategy says why none is needed (user, 2026-12-26). |
| Q13 | What happens to problems this work did not cause? | List them and stop. Only a High one is put to the user as a question; new work starts only when the user asks (user, 2026-12-26). |

## 0.16.1 change plan: split the PDD skill (S7)

Status: approved by the user on 2026-11-10; applied for 0.16.1 (measured words loaded: core 2,651; `create-plan` 6,100; `create-api-contract` 4,022; `create-implementation-plan` and `generate-tests` 6,062; execution and `prepare-pr` 3,984; Final Reviews 7,799, against 7,514 for every command before). Answers (user, 2026-11-10): one skill with part files, not separate skills; Final Review commands load every part.

**Goal.** Each command loads only the parts of `prompt-driven-development` it needs. No rule is added, removed or reworded: sections move between files unchanged, apart from the links between them.

**Mechanism.** The skill stays one skill. `SKILL.md` keeps a short core; the other sections move into files in the same skill folder, which the model reads on demand. The skill already works this way for `templates/` (for example `templates/Plan.md`), in both Claude Code and Copilot, so no new loading mechanism is assumed. The core gets a **Parts** table naming each file, its sections, and which commands read it, so a reference such as "`prompt-driven-development` Test Scope and Output" still resolves without editing the 60-odd references across agents and commands.

**Files and sections** (word counts on `v0.16.0`):

| File | Sections (moved unchanged) | Words |
| --- | --- | --- |
| `SKILL.md` (core) | Lifecycle, Milestone Types table, Work-Item Folders, Artifact Authority, Approval Status, Fresh Context, Task Prompt Boundary, Scope Control, plus the new Parts table | about 2,550 |
| `milestone-types.md` | Failing Tests: RED or OTHER, Standalone REFACTOR, OTHER, Only RED Ends Failing, Fix Work Items, Milestone Controls (Adaptive Milestone Decomposition, Conditional SETUP / FOUNDATION) | about 2,050 |
| `plan-rules.md` | Plan Content Rules, Changed Contracts | about 1,350 |
| `execution.md` | Implementation Plan, Test Scope and Output, Plan Integrity, Plan Progress | about 1,300 |
| `final-review.md` | Final Review Authority | about 350 |

**What each command reads** (each command's `Apply` line names its parts):

| Command | Parts | Words loaded (now 7,514) |
| --- | --- | --- |
| `capture-requirements`, setup commands | core | about 2,550 |
| `create-plan` | core, `milestone-types`, `plan-rules` | about 5,950 |
| `create-api-contract` | core, `plan-rules` | about 3,900 |
| `create-implementation-plan`, `generate-tests` | core, `milestone-types`, `execution` | about 5,900 |
| `implement-approved-plan`, `refactor-code`, `prepare-pr` | core, `execution` | about 3,850 |
| `review-code`, `review-production-readiness` | all parts | 7,514 |

Any command may still read another part when a rule it needs points there (for example a Plan Content Rule number); the table lists what it reads up front.

**Changes.**

- `.github/skills/prompt-driven-development/`: the split above, mirrored byte for byte to `.claude/skills/`.
- Each PDD command, in both tools: its `Apply` line names its parts. The four role agents that reference the skill: the same.
- Validator: the PDD required-token check reads the whole skill folder; a new check that every file in the Parts table exists, each section heading appears in exactly one file, and each part a command names exists.
- Tests: the 33 reads of `prompt-driven-development/SKILL.md` read the whole skill folder through one helper; no assertion is deleted or weakened. New tests for the Parts table and the command load table.
- Version 0.16.1 in all four manifest places. History: this section marked applied.

**Verification.** Validator and full test suite. A before-and-after word count per command, reported in the PR. Not covered by tests: whether each tool actually reads the part files in a real run, checked in the first project run after release.

**Release path.** One PR into `main` (a single mechanical change; no release branch), then tag `v0.16.1`.

## 0.17.0 change plan: work items in parallel, lighter documents, a point to stop (S1–S6, S8–S10)

Status: approved by the user on 2026-12-26 ("Approve the plan"); applied for 0.17.0; trial pending.

**Goal.** One large request becomes several work items that can run at the same time. Small fixes need shorter documents. Work ends when its approved criteria are met. No review or approval is removed, and RED still comes before GREEN.

### How a large request runs

| Step | Who | What happens |
| --- | --- | --- |
| 1 | `capture-requirements` | Finds that the request is too large (S1) and names `create-strategy`. |
| 2 | `create-strategy <strategy>` | Asks its questions, then writes `docs/.ai/strategies/<strategy>/Strategy.md`. |
| 3 | User | Approves `Strategy.md`. |
| 4 | `prepare-pr strategy <strategy>` | Drafts a documents-only PR; the user says go and merges it (Q10). |
| 5 | `create-strategy <strategy> start` | Shows each work item as ready, waiting (and for what), running or done. On the user's go it creates one branch and worktree for each ready item the user picks, and gives the command to paste in each (Q11). |
| 6 | Each work item | Runs the normal PDD steps in its own chat and branch, with its own approvals, PRs and Final Review. |
| 7 | Contract owner | Has its shared contract approved, then runs `prepare-pr`. After the user merges it, the consumers become ready in step 5 (Q5). |
| 8 | Integration work item | Runs last, when the parts talk to each other (Q12). |

### Design decisions for review

| ID | Decision | Why |
| --- | --- | --- |
| D1 | `create-strategy` runs in the main conversation, like `capture-requirements`, with the planner role. | It asks the user questions. |
| D2 | The strategy rules go in a new part file, `strategy.md`. Only `create-strategy` always loads it. Other commands read it only when the work item belongs to a strategy. | Other work pays almost nothing for it. |
| D3 | "Ready" is read from the default branch of each repository, after a fetch. Worktrees and work-item branches are read only to show progress. | Only merged documents are the same for every session. |
| D4 | A dependency has a kind. `contract`: the contract is approved and merged. `code`: the other item's Final Review has the user's decision, and its code is merged. | Q5 and Q10. |
| D5 | Two work items run in parallel only when neither needs the other and they do not change the same files, database schema or shared test resource. | Otherwise they meet in merge conflicts or in each other's tests. |
| D6 | Worktrees go next to the repository, in `../<repository>-worktrees/<work-item>`, on branch `<work-item>` from the default branch. | It works for both tools, and nothing untracked appears inside the repository. |
| D7 | `start` never forces, never deletes a branch, and removes a worktree only on the user's word. It uses `git worktree remove` without `--force`, so git refuses when there is unsaved work. | Q11. |
| D8 | With several repositories, `Strategy.md` stays in the one where `create-strategy` ran. It names the others by remote URL, never by a folder on one computer. `start` asks where each clone is. If it cannot read one, it asks the user and never guesses. | Q1 and Q9. Personal paths do not belong in source control. |
| D9 | The documents-only run of `prepare-pr` accepts only an approved strategy, an approved contract with its requirements and Plan, or a Final Review with the user's decision. It runs no test suite, and it stops if any other file changed. | Q10. Today no command commits these three. |
| D10 | A changed strategy or shared contract returns to review and is merged the same way. Work items cite the commit they were built on; a planning command stops when a newer one exists. | A consumer must not build on an old contract. |
| D11 | Several small fixes in one repository are one work item, not a large request. | Otherwise S1 and S8 would work against each other. |

### PR 1: lighter documents and a point to stop (S8, S9, S10)

| # | Item | File | Change |
| --- | --- | --- | --- |
| 1 | S8a | `milestone-types.md` Adaptive Milestone Decomposition | Small changes of one kind go in one milestone, or one RED and GREEN pair. Split when they are not one kind, or when the Implementation Plan would pass about 500 lines; removed code that is only listed does not count (Q7). The Plan records `Grouped: <changes> — <why they are one kind>`. The paired-plan limit of about 3 files does not change. |
| 2 | S8a | `implementation-planning` Plan Size, `create-implementation-plan` | When a grouped plan passes the limit once written, the command stops and asks: review it as it is, or split it. |
| 3 | S8b | `execution.md`, `templates/requirements.md`, `templates/Plan.md`, `templates/Implementation-Plan.md` | One rule and a keep-list per template (table below). The last line before the approval status is `Left out (does not apply): <section> — <reason>`. |
| 4 | S8b | `requirements-analysis` Operational Characteristics, Real-System Verification | A characteristic the work item cannot change gets no row; the "Left out" line covers it. Open deployment and consistency questions still block planning. |
| 5 | S8c | `implementation-planning` Exact Code, `execution.md`, `create-implementation-plan`, planner agent | When `Plan.md` approves a removal by name, the plan lists it by file, name and line range at a named commit, with the number of deleted lines. All new or changed code, including the lines around a removal, is still shown in full. |
| 6 | S8c | `generate-tests`, `implement-approved-plan`, `refactor-code`, `prepare-pr` | Execution removes exactly the listed names and checks that they are gone and that the deleted-line count matches. Any other deletion is a deviation, as today. |
| 7 | S8d | `create-plan`, `create-api-contract`, `create-implementation-plan` | The checks still run. The report gives one line that points to the evidence in the artifact, then only what was fixed, what is open, and what the user must decide. |
| 8 | S9a | `prepare-pr` | Stop 1 saves the digest in `PR-Draft.digest` next to the draft. The user says `go`; stop 2 compares the files with the saved digest. A digest in the command still works. A missing or different digest goes back to stop 1, as today. |
| 9 | S9b | PDD skill core, Fresh Context | Before writing `Next:`, a command reads the next open row in `Plan.md`, names both milestones of a paired plan, and names only commands that this plugin has. |
| 10 | S9c | `capture-requirements` (and `create-strategy` in PR 2) | When `CLAUDE.md` or `.github/copilot-instructions.md` (for the tool in use) is missing or has no Command Routing section, the report says so in one line and names the setup command. It does not block. |
| 11 | S10 | PDD skill core, new section **When Work Stops** | Work is finished when its approved criteria are met. A problem that existed before is one line under "Not part of this work", with no fix and no next command. Only a High one is put to the user as a question. No command proposes a new work item in any other case. |
| 12 | S10 | `code-review`, `prepare-pr`, `review-code`, `review-production-readiness`, `final-review.md`, `templates/Final-Review.md` | Findings are only problems this work caused, or an unmet criterion. Older problems move to the "Not part of this work" list. After the user's decision the `Next:` line is `none — work item closed`. |
| 13 | S10 | `milestone-types.md` Fix Work Items | The review of a fix covers the fix and what it affects. It does not search the rest of the project again. |

Keep-list (Q8). Every other section may be left out when it does not apply.

| Document | Always stays |
| --- | --- |
| `requirements.md` | Goal, Status, Requirements, Explicit Exclusions, Acceptance Criteria, Clarification Log, Provenance Check |
| `Plan.md` | Status, Objective, In Scope, Out of Scope, Milestones, Requirement Traceability, Verification Commands, Verification Environment, Execution Status, Risks, Final Acceptance Criteria |
| Implementation Plan | Milestone and type, Review Summary, Authoritative References, Preconditions / Predecessor Evidence, Files in Scope, Proposed Changes, Proposed Code / Tests, Acceptance / Completion Criteria, Verification, Risks, Explicitly Out of Scope, Human Review |
| API contract, Final Review | Everything; no change |

### PR 2: the strategy (S1, S2, S5, S6)

| # | Item | File | Change |
| --- | --- | --- | --- |
| 14 | S1 | `requirements-analysis`, new section Size Check; `capture-requirements` | Before other questions: separate services, libraries, repositories or independently deliverable capabilities, or more than about 15 requirements (Q4), mean "too large". The command stops, shows the proposed split and names `create-strategy`. The user may keep one work item; that answer is recorded. It skips the check for an item of an approved strategy, and for small fixes (D11). |
| 15 | S2 | New command `create-strategy`, both tools | Creates or revises `Strategy.md`: reads the request and the repository, asks the open questions, writes the file and stops for approval. It writes no requirements, Plan or code. |
| 16 | S2, S5 | New `templates/Strategy.md` | Goal; requirements, each owned by exactly one work item; work items (repository, what it owns, reason for the split, dependencies with their kind); parallel groups; shared contracts (owner, consumers); architecture decisions (choice, alternatives, reason, source); integration work item, or why none (Q12); exclusions; risks; clarification log; approval status. It holds no progress status (Q9). |
| 17 | S2, S5 | New part `strategy.md` in the PDD skill | The rules behind items 15 and 16. The user makes each architecture decision. A new work item needs a revised, approved strategy (S10). |
| 18 | S6 | `strategy.md`, `milestone-types.md`, `create-plan` | One table gives each split reason one level. Delivered and useful alone: a work item. Useful only together with the rest: a milestone. The existing reason "independent capabilities" gets that limit. |
| 19 | S2 | `capture-requirements`, `create-plan`, `create-implementation-plan` | For an item of a strategy: read its row, cite the strategy's decisions instead of asking again, and stop on a conflict, an open dependency (D4) or a newer version (D10). |
| 20 | S5 | `architecture-design`, `review-architecture` | Decisions shared by several work items live in `Strategy.md`; `review-architecture` can review it before approval. |
| 21 | S2 | PDD skill core: Parts, Work-Item Folders, Fresh Context | One table row, one line for the folder, one command name. `strategies` cannot be a work-item name. |

### PR 3: parallel runs (S3, S4)

| # | Item | File | Change |
| --- | --- | --- | --- |
| 22 | S4 | `create-strategy <strategy> start`, both tools; `strategy.md` | Step 5 above, with D3 to D8. It also lists finished worktrees and offers to remove them. It says that local files such as `.env` and installed packages are not in a new worktree. |
| 23 | S3, S4 | `prepare-pr` | The documents-only run (D9), with the same draft, go and digest as every other run. |
| 24 | S3 | `strategy.md`, `create-api-contract` | The owner delivers the shared contract as its normal first milestone. Its report lists the waiting consumers and gives the `prepare-pr` command. |
| 25 | S4 | `planner` and `code-reviewer` agents, both tools | The planner may create and remove worktrees and branches only as `start` defines. The reviewer may commit the approved documents. |
| 26 | S4 | Both instruction templates, Command Routing and Planning Artifacts | A route for a large request. "Continuing work" also lists open strategies. The path of `Strategy.md`. |
| 27 | S1–S10 | `README.md`, `docs/getting-started.md` | A short "Large requests" section, the new command, plain `go`, and when work stops. The README keeps saying that work across several services is not yet proven in a real run. |

### PR 4: release

| # | File | Change |
| --- | --- | --- |
| 28 | Four manifest places, this brief, `docs/history/README.md` | Version 0.17.0, measured word counts, status "applied". `release/0.17.0` goes into `main`. |

**What must land together.** Everything goes to `main` in one step, through `release/0.17.0`. PRs 1 to 3 are reviewed and merged into that branch in order, because they edit some of the same files. PR 2 without PR 3 would name steps that do not exist yet, so neither is released alone.

### The two tools

| Point | Claude Code | GitHub Copilot |
| --- | --- | --- |
| `create-strategy` and `start` | Main chat | Main chat; same text, without the plugin prefix |
| Worktrees | Created by `start` with git | The same |
| Opening a work item | Open the folder, or run `claude` in it | Open the folder in VS Code, or run `copilot` in it |
| Inside one work item | Planning and execution commands get a fresh context on their own; a new chat after requirements and after each finished milestone | A new chat, in that worktree, for every planning, execution and review command |
| Plan scope guard | Works per worktree, because each has its own open plan | No hook; `prepare-pr` checks the diff, as today |
| Built-in option | `claude --worktree <name>` also works, but it chooses its own folder and branch name | `copilot --worktree` also exists |

Sources, read 2026-12-26: [Claude Code worktrees](https://code.claude.com/docs/en/worktrees), [Copilot CLI commands](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference). Neither built-in option is needed.

### Size

Expected words. The documents get shorter; the commands grow a little, because rules are added.

| Loaded by | 0.16.4 | 0.17.0, at most | 0.17.0, measured |
| --- | --- | --- | --- |
| `capture-requirements` | 5,889 | 6,250 | 6,174 |
| `create-plan` | 10,256 | 10,650 | 10,636 |
| `create-implementation-plan` | 11,488 | 11,900 | 11,896 |
| `implement-approved-plan` | 5,745 | 6,000 | 5,926 |
| `prepare-pr` | 5,955 | 6,400 | 6,350 |
| `review-code`, Final Review | 9,166 | 9,650 | 9,559 |
| `create-strategy` (new) | — | 7,200 | 7,198 |
| Instruction template, every chat | 1,689 | 1,790 | 1,742 |

Each figure is the command, the PDD core and parts, and `requirements-analysis`, `implementation-planning` or `code-review` where it applies; other skills and templates are not counted. The PDD core must stay under 3,000 words (an existing test; now 2,901), so repeated wording in Fresh Context is shortened without changing a rule. If a figure is passed, the text is cut before the PR opens.

Expected effect on the Voice-Narration plans, estimated from the run record:

| Plan | Lines then | Lines with S8c |
| --- | --- | --- |
| PM-1, tests only | 1,710 | about 300 to 500 |
| PM-4, RED | 923 | about 520 |
| PM-5, GREEN | 1,049 | about 250 |

### Found while applying

- `git worktree remove` refuses when there is unsaved work, but it deletes ignored files such as `.env` without asking (tried on Windows, 2026-12-26). `start` therefore lists them before a removal.
- `git worktree add` gets `--no-track`, so that a new branch does not follow `main`.

### Tests

New tests are written first and shown to fail on 0.16.4.

| File | Covers |
| --- | --- |
| New `test_lighter_documents.py` | Items 1–7: grouping and the 500-line limit, keep-lists, removed code, short reports; that every approval and RED before GREEN is still required |
| New `test_work_stops.py` | Items 8–13 |
| New `test_strategy.py` | Items 14–21: command in both tools, template sections, no status table, one level per split reason |
| New `test_parallel_work.py` | Items 22–27: readiness by dependency kind, no force, no branch deletion, documents-only run, routing |
| `test_validator_mutations.py` | Added cases: the validator fails when a new rule, the part file or the command is removed from either tool |
| `validate_repository.py` | `create-strategy` required in both tools; `strategy.md` as a part, not loaded up front by reviews; required wording for the new rules |

One existing assertion changes, because item 8 changes its rule: `test_prepare_pr.py` line 66, "or no digest is given, do stop 1 again". It becomes "or no digest is recorded". The check that changed files are never committed stays. No test is deleted.

### Verification

- **For each PR:** the validator and the full suite (237 tests on 0.16.4), with the test files run in parallel, and word counts before and after.
- **Worktree commands:** the git commands that `start` gives are run once in a temporary repository on Windows, including the refusal to remove a worktree with unsaved work.
- **Not covered:** how a model behaves in a real run, in either tool; two sessions really working in parallel; several repositories; and whether reviews really stop adding work. These need the first project run after release. No paid trial is run for this release.
- **Existing projects** get the new routing only after they rerun `setup-claude-instructions` or `setup-copilot-instructions`.

## Not in this batch

- Parallel milestones inside one Plan (F6): Plan Content Rule 1 stays.
- A development loop runner that drives sessions automatically: its own repository, not the plugin (brief C).
- Agents that run several work items from one chat (Q11): not chosen, because questions and approvals would mix, and Copilot cannot do it with these roles.

## S11 — Copilot has no scope guard

Reported by the user on 2026-12-27. Status: approved by the user on 2026-12-27 ("Approve the plan") and applied for 0.17.0; trial pending.

**Problem.** In Claude Code a hook blocks an edit outside the active Implementation Plan's Files in Scope (0.16.0). In Copilot only the written rules and `prepare-pr` notice it, after the edit is made.

### Evidence (2026-12-27)

The GitHub and VS Code hook documentation was read, and a throwaway hook was run in the real Copilot CLI 1.0.114 on Windows. The CLI ran offline against a local stand-in model, so no paid run was made.

| Checked | Result |
| --- | --- |
| Plugin hook, named by `hooks` in `.github/plugin/plugin.json` | Runs. The blocked file was not written, and the model received the reason. |
| Edit tools | `create` and `edit` send `path`. `apply_patch` (GPT models) sends plain patch text that can name several files. All three can be blocked. |
| A hook that fails | Copilot blocks every edit. Claude Code allows it. |
| Hook file in the project's `.github/hooks/` | Runs only when the folder is trusted. |
| Windows | The hook runs in PowerShell, so the shell command of the Claude hook cannot be reused. |

### Change plan (approved 2026-12-27)

| # | File | Change |
| --- | --- | --- |
| 1 | `plan_scope_guard.py` | One script for both tools, kept identical in `.claude/hooks/` and `.github/hooks/`. It also reads Copilot's `path` and every file named in a patch (added, updated, deleted, or moved to), and answers in Copilot's format. The scope rule itself does not change. |
| 2 | `plan_scope_guard.py` | An unexpected error gives a warning and allows the edit, in both tools. Otherwise one bug would block all work in Copilot. |
| 3 | `.github/hooks/hooks.json` (new) | Runs the guard before `create`, `edit`, and `apply_patch`, with one command for Bash and one for PowerShell. It first checks that Python really starts; without Python it warns and allows the edit, as in Claude Code. |
| 4 | `.github/plugin/plugin.json` | Names the hook file. |
| 5 | `tooling/` | Validator: both guard copies are identical, the manifest names the hook file, and all three tools are matched. Tests are written first: each Copilot edit form in and out of scope, a patch with one file outside the scope, an error, missing Python, and the unchanged Claude Code results. |
| 6 | `README.md`, `docs/getting-started.md` | "Copilot has no hook" is replaced by what each tool blocks and what it does not. |

After the change, the real hook is run once more in the offline Copilot CLI: in scope, out of scope, and in a patch.

**What stays the same.** The guard acts only when exactly one approved plan is not yet executed. Edits made through shell commands are not seen in either tool, so `prepare-pr` still checks the whole diff. No command text grows.

**Limits to state.** Copilot in VS Code uses the same hook system but is not tested here. Copilot in the cloud reads hooks only from the project's own `.github/hooks/`, not from the plugin.

**Found while applying.** On Windows the Claude Code guard misread non-ASCII file names, so a file such as `café.py` was blocked even when it was in scope. The shared script reads the input as UTF-8 in both tools.

**Checked after the change.** In the offline Copilot CLI on Windows, the plugin's own hook blocked a create, an edit, and a patch outside the scope, and allowed each of them inside it.

**Release.** Part 4 of 0.17.0, before the version bump, because 0.17.0 is not released yet.
