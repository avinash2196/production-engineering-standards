# Getting Started

This repository is intended to remain separate from the applications that use it.

The standards repository provides reusable agents, skills, prompts, engineering knowledge, and validation patterns.

The application remains responsible for its own project context, source code, tests, planning artifacts, runtime configuration, and application-specific Copilot instructions.

## 1. Keep the Standards Repository Separate

Do not make every application a Git submodule of this repository by default. Install it as a plugin instead, once per machine.

Claude Code:

```bash
claude plugin marketplace add avinash2196/production-engineering-standards
claude plugin install production-engineering-standards@pes-marketplace --scope user
```

GitHub Copilot CLI:

```bash
copilot plugin marketplace add avinash2196/production-engineering-standards
copilot plugin install production-engineering-standards@pes-marketplace
```

In both tools, the plugin also blocks a file edit outside the approved Implementation Plan's Files in Scope. This needs Python 3.8 or later. If you copy the `.github/` folder into a project instead of installing the plugin, Copilot runs the hook from `.github/hooks/` once you trust the folder.

In Copilot, start a new chat for each planning, execution, or review command. Copilot runs these commands inline, so a new chat keeps the earlier conversation out of them. Claude Code gives them a fresh context on its own, but its main chat still grows with each report and approval, so start a new chat after the requirements are approved and after each executed GREEN, OTHER, or REFACTOR milestone. The report's `Next:` line then gives the command to paste into the new chat. The artifacts in `docs/.ai/<work-item>/` hold all the state, so nothing is lost.

To pick up a new release, update the marketplace and then the plugin:

```bash
claude plugin marketplace update pes-marketplace
claude plugin update production-engineering-standards@pes-marketplace
```

```bash
copilot plugin marketplace update pes-marketplace
copilot plugin update production-engineering-standards@pes-marketplace
```

After updating, remove the older version folders from the Claude Code plugin cache, `~/.claude/plugins/cache/pes-marketplace/production-engineering-standards/<old-version>/`, keeping only the version you just installed. The commands read plugin files only from the running version, but a leftover older copy is still on disk for a model to find.

To work on the standards themselves, register a local checkout as the marketplace instead (`plugin marketplace add <path-to-checkout>`). Copilot CLI then loads the plugin live from that folder. Claude Code copies it and picks up changes only when the plugin version changes.

Machine-specific checkout paths belong in personal IDE or user settings.

Do not commit paths such as:

```text
C:\Users\<name>\production-engineering-standards
/Users/<name>/repos/production-engineering-standards
/home/<name>/projects/production-engineering-standards
```

into the adopting application's source control.

## 2. Let the Application Own Its Context

The adopting application should own its own:

```text
CLAUDE.md and/or .github/copilot-instructions.md    # generated in step 3
docs/requirements.md                               # optional product-level requirements, read-only for PDD commands
docs/.ai/<work-item>/requirements.md
docs/.ai/<work-item>/Plan.md
docs/.ai/<work-item>/<API-or-external-contract>.md  # when applicable
docs/.ai/<work-item>/NNN_Implementation_Plan_<Milestone>.md
docs/.ai/<work-item>/Final-Review.md
docs/.ai/strategies/<strategy>/Strategy.md          # large requests only
```

Those files describe the current application and current work. Every piece of work — the initial build of a new project and each later enhancement or fix — gets its own `docs/.ai/<work-item>/` folder, and every PDD command takes the work item as an argument (for example `create-plan order-cancellation`). See the `prompt-driven-development` skill's Work-Item Folders.

They do not belong in the standards repository.

## 3. Generate the Application Instruction File (first step)

Before any PDD work item, generate the application's persistent PDD rules for the tool it uses, from inside the application repository:

```text
/setup-claude-instructions    → CLAUDE.md (repo root)              — Claude Code
/setup-copilot-instructions   → .github/copilot-instructions.md    — Copilot
```

When the standards are installed as a Claude Code plugin, the command is `/production-engineering-standards:setup-claude-instructions`.

The file is loaded into every session in the repository, so the PDD rules — the workflow, no code change without approval, clarification before assumption — apply even when no PDD command is used. It holds process rules and pointers only. The command copies the template verbatim, asks no questions, and writes only that one file, so it works for a new project before any code exists.

Always generate the file with the setup command; never write it by hand. A hand-written file lacks the fixed sections, including Command Routing, which sends each kind of request to its command, lists open work items before new work starts, and routes a defect in finished work to a fix work item.

Rerun it whenever the template changes. When it replaces an existing file, it lists every project-specific line it dropped and where that information belongs.

The commands are built on these templates, which remain the reference:

For Copilot:

```text
.github/skills/prompt-driven-development/templates/application-copilot-instructions.md
```

as a starter for the adopting application's:

```text
.github/copilot-instructions.md
```

For Claude Code, use the equivalent template instead:

```text
.github/skills/prompt-driven-development/templates/application-claude-instructions.md
```

as a starter for the adopting application's:

```text
CLAUDE.md
```

(repo root). Both templates carry the same PDD workflow and the same no-code-change-without-approval rule — pick the one matching the tool the adopting project actually uses.

Project facts do not go into the instruction file. Record them where PDD reads them:

- technology stack, database, API compatibility, scope exclusions, conventions → `docs/requirements.md` (product level) or the work item's `requirements.md`;
- runtime, framework, and dependency versions → the build file;
- build and verification commands → the Plan and each milestone's Implementation Plan.

For a new project, these are captured in the first work item's requirements (for example `initial-build`). When the executable prerequisites — build, dependencies, test infrastructure — are missing, its FOUNDATION milestone establishes them; a new repository that already has working build and test infrastructure needs no FOUNDATION.

Do not copy the full engineering standards library into the application.

Reusable expertise remains in externally available skills.

## 4. Choose the Correct Primitive

Use the following rule when deciding where new content belongs:

- always-on repository rule → instruction
- path-specific rule → `.github/instructions/`
- specialized expertise → skill
- responsibility → agent
- explicit reusable command → prompt
- executable rule → tooling or tests

Examples:

```text
"Never commit secrets"
    → instruction

"How to design idempotent message processing"
    → distributed-systems skill

"Review this implementation"
    → code-reviewer agent

"Start an Oracle to PostgreSQL migration assessment"
    → migration prompt using the Oracle-to-Postgres skill

"Fail CI if skill frontmatter is invalid"
    → tooling
```

## 5. Start a New PDD Work Item

For a new application or a change whose requirements are not yet captured (after step 3; for a large request, start with section 13):

1. `/capture-requirements <work-item>`
2. resolve all material ambiguity
3. human requirements review
4. `/create-plan` — the Plan decides how many implementation milestones this work needs (see step 8): as few as keep each Implementation Plan reviewable, splitting only for a stated reason recorded as `Split: <reason>`; a cohesive change needs one RED/GREEN pair, larger work several
5. human Plan review
6. `/create-api-contract` when externally visible behavior must be defined before implementation
7. human contract review
8. for each milestone defined in the Plan, run the Behavior-Changing Milestone Flow (section 6) in sequence
9. final code and production-readiness review as applicable

For an existing application with already-approved requirements, start from the earliest artifact that needs to change.

Start every phase with its command and the work-item name. A chat asked only to "use PDD" improvises its own requirements and plans, and none of the plugin's rules apply to them. For a defect in finished work, or a Final Review finding you accepted, start a fix work item: `/capture-requirements <fix-work-item>` with the defect, the expected behavior, and how to reproduce it (`prompt-driven-development` Fix Work Items).

## 6. Behavior-Changing Milestone Flow

Choose each milestone's type by the kind of change, not by whether the project is new (`prompt-driven-development` Milestone Types): behavior changes are always RED then GREEN; a new or changed external contract is CONTRACT; a missing prerequisite for RED is FOUNDATION; behavior-preserving cleanup of production code is REFACTOR — after GREEN, or standalone from the existing system's verified GREEN baseline; an approved change with no production behavior change — test-only fixes, characterization tests, or replacing infrastructure under unchanged behavior — is OTHER. A new project normally needs CONTRACT, FOUNDATION (only when its build or test infrastructure is missing), RED, and GREEN; an enhancement uses what its requirements call for.

Common enhancement cases:

| Work | Milestones |
| --- | --- |
| Existing API unchanged, new internal behavior | RED → GREEN; the Plan references the current contract |
| Add or change an API operation | CONTRACT from the verified current contract plus the delta → RED → GREEN |
| A test is wrong; production behavior is correct | OTHER |
| A correct existing test fails because production is wrong | RED using that test as evidence (no file changes) → GREEN |
| Production is wrong and no test exposes it | RED writes the test → GREEN |
| Build, configuration, or infrastructure swap with unchanged behavior | OTHER |
| Restructure existing production code without behavior change | REFACTOR from the existing system's verified GREEN baseline (an OTHER characterization-test milestone first if coverage is missing) |

When the requirements do not settle whether a failing test or production is wrong, the planner asks and stops.

For an OTHER milestone:

1. `/create-implementation-plan` for the OTHER milestone (it records the baseline evidence and the existing tests that must keep passing).
2. human review
3. `/implement-approved-plan`
4. verify the completion evidence against the baseline and that the preserved tests pass


Each milestone the Plan defines runs this flow on its own — a separate Implementation Plan per milestone. The one exception is a paired plan (`Decomposition: one pair, one plan`) for a small change: one Implementation Plan holds a RED and a GREEN part and is approved once, and RED is still executed and recorded before GREEN. FOUNDATION, RED, GREEN, REFACTOR, and OTHER are each their own milestone — there is no containing milestone that runs more than one of these itself. A capability or layer that needs several of these gets a separate milestone entry, and a separate run of this flow, for each.

For a FOUNDATION milestone (only when `Plan.md` records one as genuinely required):

1. `/create-implementation-plan` for the FOUNDATION milestone.
2. Human reviews and approves it.
3. Execute only the approved FOUNDATION changes (`/implement-approved-plan`).
4. Verify the FOUNDATION Acceptance / Completion Criteria.
5. Stop. The following RED milestone is a separate milestone requiring its own Implementation Plan and Human Review — FOUNDATION never flows automatically into it.

For a RED milestone:

1. `/create-implementation-plan` for the RED milestone.
2. human review
3. `/generate-tests`
4. verify valid RED evidence

For a GREEN milestone:

1. `/create-implementation-plan` for the GREEN milestone.
2. human review
3. `/implement-approved-plan`
4. verify GREEN

For an optional REFACTOR milestone (only when justified):

1. `/create-implementation-plan` for the REFACTOR milestone.
2. human review
3. `/refactor-code`
4. verify the system remains GREEN

Run this flow once per milestone, in the sequence `Plan.md` defines — for example FOUNDATION → RED → GREEN → optional REFACTOR for one capability, or Persistence RED → Persistence GREEN → Service RED → Service GREEN → ... across several. After each GREEN milestone, and after each single FOUNDATION, OTHER, or REFACTOR milestone, run `/prepare-pr <work-item>`. It reviews the diff against the executed plans, runs the full suite once unless a full run is recorded for the current commit, and saves a draft of the commit message, PR title, and PR body; it writes nothing else. When you are satisfied, say go, and that text is published unchanged: `/prepare-pr <work-item> go` checks that nothing changed since the review, commits exactly the reviewed files with `docs/.ai/<work-item>/`, records the commit in `Plan.md`, and opens a draft pull request. It never merges. Run `/prepare-pr` with no work item for work done outside PDD. After every milestone for the feature is complete, proceed to Final Review.

The important control is not the command names.

The important control is that:

```text
FOUNDATION
RED
GREEN
REFACTOR
```

are each separate milestones and separate authorization boundaries.

Completing one milestone does not authorize the next.

## 7. Adaptive Milestone Decomposition — Illustrative Examples

This section illustrates how the milestone boundaries in section 6 might be chosen for different kinds of work. It is documentation only — the runtime rule lives in the `prompt-driven-development` skill's Adaptive Milestone Decomposition, and `Plan.md` records the actual decision made for a given task, with its rationale.

Possible milestone boundaries include:

- persistence/data access
- domain/service behavior
- API/controller behavior
- validation
- concurrency
- integration
- migration
- infrastructure/configuration

A cohesive change (e.g. a new read-only endpoint with one new field and one query) uses one RED milestone / GREEN milestone pair, even though it touches several layers — none of them carries a separate engineering decision, so the layers are not a reason to split. The Plan records `Decomposition: one pair`.

A small change (no contract change, at most about 3 production or build files; test files do not count, e.g. a one-line defect fix and its test) may record `Decomposition: one pair, one plan`: the RED and GREEN milestones stay separate in `Plan.md`, but one Implementation Plan holds both parts and is approved once. `generate-tests` runs its RED part, then `implement-approved-plan` its GREEN part.

A larger change (e.g. a new resource with persistence, validation rules, computed fields, and an HTTP API, where one Implementation Plan would be too large to review) states its reason (`Split: size`) and is typically decomposed into several sequential RED/GREEN milestone pairs — a separate RED milestone and GREEN milestone for each independently testable architectural layer, rather than one feature-wide pair. There is no containing milestone per layer; each layer simply contributes its own RED and GREEN milestones to the sequence — this is the common case for a layered application:

```text
Complex Spring Boot feature

M1 — Persistence prerequisite setup — FOUNDATION (only if genuinely required)
M2 — Persistence behavior tests — RED
M3 — Persistence implementation — GREEN
M4 — Service behavior tests — RED
M5 — Service implementation — GREEN
M6 — API behavior tests — RED
M7 — API implementation — GREEN
optional REFACTOR milestones — only when justified, after their preceding GREEN milestone
```

This is a common layered decomposition, not a mandatory template. The real rule is independent reviewability, not architectural layering for its own sake — a different system might instead need capability-oriented milestones (e.g. one per business capability), workflow-oriented milestones (e.g. one per user journey), or milestones around a migration step, integration boundary, or concurrency concern. Choose whichever boundary makes each milestone genuinely reviewable and testable on its own. Do not mechanically create one milestone per class or file, and do not force layer boundaries onto an architecture that does not support them.

**Setup/Foundation is conditional, not automatic, for each layer:**

- Most milestones need no setup at all — proceed straight to RED.
- A missing production class, service, repository, controller, method, or interface is never, by itself, a reason for setup — that absence is the expected RED condition (a compilation failure caused by an intentionally absent approved production symbol is valid RED evidence), and creating the real thing is GREEN's job.
- Setup exists only for genuine executable prerequisites that prevent RED from meaningfully running at all — e.g. required build/dependency setup, test framework/infrastructure that doesn't exist yet, required configuration, or a prerequisite contract established by an earlier architectural decision.
- Every setup code change still requires its own approved Implementation Plan and human review, exactly like RED, GREEN, REFACTOR, and OTHER — setup is never a way to change code without approval.

## 8. Clarification Is a Blocking Gate

When material information is missing, ambiguous, or contradictory:

```text
ASK
 ↓
STOP
 ↓
WAIT FOR USER
```

Do not create or finalize the dependent artifact.

Do not use an Open Questions section as a substitute for required clarification.

## 9. Artifact Authority

Use this authority model:

```text
Requirements
    ↓
Plan
    ↓
API / External Contract when applicable
    ↓
Milestone Implementation Plan
    ↓
Tests / Checks
    ↓
Production Implementation
```

If authoritative artifacts materially conflict, stop and surface the conflict for human review.

Do not silently rewrite one artifact to match another.

## 10. Oracle to PostgreSQL Modernization

For Oracle → PostgreSQL modernization, use:

```text
/migrate-oracle-to-postgres
```

as an explicit workflow entry point when supported.

The migration capability itself lives in:

```text
.github/skills/oracle-to-postgres-modernization/
```

It may be used by multiple responsibility-focused agents during:

- assessment
- planning
- schema conversion
- SQL conversion
- Spring Boot configuration changes
- migration testing
- reconciliation
- performance validation
- cutover planning
- post-migration cleanup

Oracle → PostgreSQL is therefore a skill rather than a dedicated migration agent.

## 11. Where Examples Belong

Do not create placeholder root-level examples simply to demonstrate folder structure.

Skill-specific examples should live with the relevant skill:

```text
.github/skills/<skill-name>/examples/
```

A root-level `examples/` directory should be introduced only when there is a real, runnable whole-project demonstration.

A valid whole-project example should include meaningful source code, tests, build configuration, project-specific instructions, and realistic PDD artifacts.

Until such an example exists, the repository does not need a root `examples/` directory.

## 12. Validate Before Publishing Changes

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tooling/tests -p 'test_*.py'
PYTHONDONTWRITEBYTECODE=1 python tooling/scripts/validate_repository.py
```

Repository validation confirms the customization structure itself.

Application-specific behavior must still be validated inside the adopting application.

## 13. Run a Large Request as Several Work Items

`/capture-requirements` checks the size first. When the request is too large for one work item, it stops, shows a split, and names `/create-strategy`. You may still keep one work item.

1. `/create-strategy <strategy>` asks about boundaries, order, and shared architecture decisions, and writes `Strategy.md`.
2. You review and approve it. No work item starts before that.
3. `/prepare-pr strategy <strategy>` drafts a documents-only pull request. You say go and merge it, so every session starts from the same text.
4. `/create-strategy <strategy> start` shows each work item as ready, waiting, running, or done. On your word it creates a branch and a worktree next to the repository for each ready one, and gives the command to paste.
5. Open one chat per worktree and run the normal flow there. Independent work items run in parallel. Copilot also needs a new chat for each later command, as always.
6. When a shared contract is approved, `/prepare-pr <work-item>` publishes it the same way. After you merge it, its consumers become ready.
7. When the parts talk to each other, a last integration work item tests them together.

New worktrees do not contain local files such as `.env`, or installed packages. Every review and approval of a normal work item stays.

## 14. When Does the Work Stop?

A work item is finished when its approved acceptance criteria are met and you have decided on its Final Review. Problems that existed before are listed in one line each under "Not part of this work". Only a High one is put to you as a question. The commands propose no other new work; start a new work item when you want one.
