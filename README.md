# Production Engineering Standards

A Copilot- and Claude Code-native engineering standards repository for production-oriented Java, Python, distributed-system, and database-modernization work.

The repository separates five concerns:

- **Instructions** — standing rules that should apply automatically.
- **Skills** — reusable engineering and domain knowledge loaded when relevant.
- **Agents** — responsibility-focused roles for planning, implementation, testing, refactoring, and review.
- **Prompts** — explicit entry points for repeatable Prompt-Driven Development workflows.
- **Tooling** — executable repository checks. Guidance is not described as enforcement unless a check can actually fail.

## Core Development Lifecycle

For work that adopts this repository's Prompt-Driven Development model:

```text
Requirements
→ Plan
→ Human Review
→ CONTRACT milestone when applicable: API / External Contract → Human Review
→ FOR EACH SEQUENCE OF IMPLEMENTATION MILESTONES, typed by the kind of change:
    behavior change:
        optional FOUNDATION milestone: Implementation Plan → Human Review → execution → Verification
        RED milestone: Implementation Plan → Human Review → execution → Verification
        → GREEN milestone: Implementation Plan → Human Review → execution → Verification
        → optional REFACTOR milestone: Implementation Plan → Human Review → execution → Verification
    behavior-preserving restructuring of existing production code:
        REFACTOR milestone from a verified GREEN baseline: Implementation Plan → Human Review → execution → Verification
    no production behavior change (test-only, build, configuration, infrastructure):
        OTHER milestone: Implementation Plan → Human Review → execution → Verification
    after each GREEN, and after each single FOUNDATION, OTHER, or REFACTOR milestone:
        prepare-pr: review → Human go → commit and draft pull request
→ Final Review
```

Each Implementation Plan authorizes exactly one repository-changing milestone. The one exception is a paired plan (`Decomposition: one pair, one plan`) for a small change: one Implementation Plan holds a RED and a GREEN part and is approved once, and RED is still executed and recorded before GREEN. FOUNDATION when required, RED, GREEN, REFACTOR, and OTHER are each separate milestones and separate authorization boundaries. Completing one milestone does not automatically authorize the next.

When an API / External Contract is required, it is a CONTRACT milestone recorded in the Plan — the first milestone after Plan approval, before any FOUNDATION milestone. It has no Implementation Plan; the contract artifact is its reviewed deliverable. The approved Plan is the single source of truth for the complete development.

How many milestones a piece of work needs is decided in `Plan.md`: as few as keep each Implementation Plan reviewable. A cohesive change uses a single RED milestone / GREEN milestone pair; the Plan splits only for a stated reason (a separate engineering decision, size, independent capabilities, different risk, ordering, or different verification setup), for example `Persistence RED → Persistence GREEN → Service RED → Service GREEN → API RED → API GREEN` for a large layered feature. A layer is a reason only when it carries its own engineering decision, and every review gate stays whatever the count. See the `prompt-driven-development` skill's Adaptive Milestone Decomposition.

Material ambiguity is also a blocking boundary:

> **Material ambiguity → Ask → Stop → Wait for human clarification**

## Quickstart

Install the plugin once for the tool you use.

**Claude Code:**

```bash
claude plugin marketplace add avinash2196/production-engineering-standards
claude plugin install production-engineering-standards@pes-marketplace --scope user
```

**GitHub Copilot CLI:**

```bash
copilot plugin marketplace add avinash2196/production-engineering-standards
copilot plugin install production-engineering-standards@pes-marketplace
```

Then, inside your application repository, generate the instruction file once. It must come from the setup command; never write it by hand, or the plugin's rules are not in it:

```text
/setup-claude-instructions     Claude Code → CLAUDE.md
/setup-copilot-instructions    Copilot     → .github/copilot-instructions.md
```

Next, run one work item end to end (for a large request, see [Large requests](#large-requests)). Start every phase with a command and the work-item name; a chat asked only to "use PDD" improvises its own files and none of the plugin's rules apply. In Claude Code, the installed commands carry the `/production-engineering-standards:` prefix, which is left out below. Each command stops for your review:

```text
/capture-requirements order-cancellation    → docs/.ai/order-cancellation/requirements.md
/create-plan order-cancellation             → Plan.md with the milestones
/create-api-contract order-cancellation     only if the Plan has a CONTRACT milestone
/create-implementation-plan order-cancellation   one plan for the next milestone
/generate-tests order-cancellation          RED milestone: failing tests only
/implement-approved-plan order-cancellation FOUNDATION, GREEN, or OTHER milestone
/prepare-pr order-cancellation              after GREEN (or a single FOUNDATION, OTHER, or REFACTOR):
                                            review; on your go, commit and open a draft PR
/review-code order-cancellation             Final Review → Final-Review.md
```

Repeat `create-implementation-plan`, the matching execution command, and `prepare-pr` for each milestone in `Plan.md`. `prepare-pr` without a work item reviews work done outside PDD on the current branch. Each report ends with a `Next:` line naming the step that follows; when that step needs a new chat, the line gives the command to paste into it. In Copilot, run each command after `capture-requirements` in a new chat. Approve each artifact when you are satisfied with it. The approval is written into the artifact before work continues. See [Getting Started](docs/getting-started.md) for the full flow.

### Large requests

When a request holds several services, libraries, repositories, or separate capabilities, or more than about 15 requirements, split it first:

```text
/create-strategy shop-rebuild              → docs/.ai/strategies/shop-rebuild/Strategy.md
/prepare-pr strategy shop-rebuild          after your approval: a documents-only PR that you merge
/create-strategy shop-rebuild start        shows what is ready; on your word, one worktree per work item
```

`Strategy.md` lists the work items, what each owns, their order, the shared contracts, and the architecture decisions you made. Work items that do not depend on each other then run in parallel, each in its own worktree and chat, with its own requirements, Plan, approvals, and Final Review. See [Getting Started](docs/getting-started.md#13-run-a-large-request-as-several-work-items).

## Current Limitations

This is a 0.x release. Rules and templates may still change between minor versions.

- **Tested scope.** The workflow has been run end to end on single-service work items in one repository, covering Java/Spring Boot and Python/FastAPI, including an LLM-backed service. Strategies, parallel work items, and work that spans several services or repositories are not yet validated in a real project. That includes product requirements shared across repositories and ordering between them.
- **Contracts.** The contract template covers HTTP, message or stream (for example WebSocket or events), and RPC interfaces. Only the HTTP form has been used in a full run so far.
- **Approvals.** Only you approve, one artifact at a time, and the approval is written into the artifact. Delegated or blanket approval ("approve everything on my behalf") is not accepted.
- **Fresh context.** In Claude Code, commands that work from artifacts run in a fresh context with their role agent (`context: fork`, bound to the namespaced agent such as `production-engineering-standards:planner`; drop-in use falls back to `general-purpose`). In Copilot they run inline in the main conversation, because Copilot CLI subagents cannot yet write files. In Copilot, start a new chat for each planning, execution, or review command. In both tools, start a new chat after the requirements are approved and after each executed GREEN, OTHER, or REFACTOR milestone, so a long work item never runs in one growing conversation.
- **Guidance, not enforcement.** Commands rely on the model following the written rules. Only the checks in `tooling/` can fail, plus one hook in each tool: while exactly one approved Implementation Plan is not yet executed, a file edit outside its Files in Scope (and outside `docs/.ai/`) is blocked in Claude Code and in Copilot. The hook needs Python 3.8 or later on the machine; without it, it warns and allows the edit. It does not see edits made through shell commands, so `prepare-pr` checks the diff against the plan in both tools. The Copilot hook was checked in Copilot CLI, not yet in VS Code. Copilot in the cloud reads hooks only from the project's own `.github/hooks/`. Review every artifact before you approve it.

Known gaps and how they were found are recorded in [docs/history](docs/history/).

## Repository Structure

**Root-level configuration files:**

- `CLAUDE.md` — Claude Code repository-wide rules (equivalent to `.github/copilot-instructions.md` plus path-scoped rules from `.github/instructions/`)
- `.github/copilot-instructions.md` — GitHub Copilot repository-wide rules
- `CLAUDE.md` and `.claude/` directory are loaded automatically by Claude Code when this repo is opened.

**Directory structure:**

```text
.github/
  copilot-instructions.md
  instructions/            Path-scoped standing rules
  agents/                  Responsibility-focused custom agents (GitHub Copilot format)
  skills/                  Domain knowledge + reusable engineering capabilities
  prompts/                 Explicit reusable workflow entry points
  hooks/                   Copilot hook: blocks an edit outside the active Implementation Plan
  workflows/               Repository validation CI

.claude/                   Drop-in project configuration AND the installable plugin root
  .claude-plugin/
    plugin.json            Installable Claude Code plugin manifest
  agents/                  Same responsibility-focused agents, Claude Code format
  skills/                  Same domain knowledge, Claude Code format
  commands/                Same workflow entry points, Claude Code format
  hooks/                   Plugin hook: blocks an edit outside the active Implementation Plan (plugin use only)

tooling/
  scripts/                 Dependency-free validators
  tests/                   Repository contract tests

docs/
  getting-started.md
  customization-model.md
  history/                 Gap briefs: findings from real runs and the fixes they led to
```

There are intentionally no top-level:

```text
standards/
playbooks/
stacks/
contracts/
templates/
examples/
```

Knowledge and supporting assets live with the skill that owns them.

Whole-project examples should be added only when they provide a runnable, end-to-end demonstration rather than acting as placeholders for folder structure.

## Mental Model

| Need | Copilot (GitHub) | Claude Code |
| --- | --- | --- |
| Rule that should almost always apply | `.github/copilot-instructions.md` | `CLAUDE.md` |
| Rule for Java, Python, SQL, or specific paths | `.github/instructions/` | `CLAUDE.md` (path sections) |
| Specialized engineering or domain expertise | `.github/skills/` | `.claude/skills/` |
| Responsibility or review role | `.github/agents/` | `.claude/agents/` |
| Explicit repeatable task | `.github/prompts/` | `.claude/commands/` |
| Executable verification | `tooling/` | `tooling/` |
| Human setup and repository explanation | `docs/` | `docs/` |

A simple way to think about the model is:

> **Instructions = rules**  
> **Skills = knowledge and capability**  
> **Agents = responsibility**  
> **Prompts = explicit workflow entry points**  
> **Tooling = enforcement**

## Using with Claude Code

The `.claude/` directory is the single Claude Code tree. It serves two uses without duplicating any files:

**Direct (drop-in) usage** — `.claude/` is project configuration loaded automatically when this repository (or any adopting project that copies it in) is opened in Claude Code. No installation step required; commands are unprefixed (e.g., `/create-plan`). Drop-in use has two limits: forked commands run as `general-purpose` instead of their role agent, because they bind the plugin's namespaced agent names (`production-engineering-standards:planner` and so on), and `${CLAUDE_PLUGIN_ROOT}` is not expanded, so commands fall back to the project's `.claude/` folder. Install the plugin (or pass `--plugin-dir ./.claude`) to run forks with their role agents.

**Plugin usage** — `.claude/` is also the plugin root: `.claude/.claude-plugin/plugin.json` is the plugin manifest, and the repository root carries `.claude-plugin/marketplace.json`, which registers this repo as a Claude Code plugin marketplace with `./.claude` as its one entry. Claude Code does not treat `.claude-plugin/` as project configuration, so it is inert for drop-in usage.

The validator enforces this: the marketplace entry must point at `./.claude`, and a separate `plugin/` copy must not exist.

If the plugin is installed at user scope and you also work inside this repository (or a project that copies `.claude/` in), both load: the same content appears once unprefixed and once as `/production-engineering-standards:<name>`.

Validate the plugin manifest:

```bash
claude plugin validate ./.claude
```

Try it ad hoc, for a single session only (must be passed every time you launch `claude`):

```bash
claude --plugin-dir ./.claude
```

Install it persistently, so it loads automatically in every future Claude Code session (`claude plugin install` takes a `<plugin>@<marketplace>` name, not a bare path — it always needs a marketplace registered first, even a local one):

```bash
# From a local checkout of this repo
claude plugin marketplace add ./
claude plugin install production-engineering-standards@pes-marketplace --scope user

# Or directly from GitHub, with no local checkout needed
claude plugin marketplace add avinash2196/production-engineering-standards
claude plugin install production-engineering-standards@pes-marketplace --scope user
```

`--scope user` makes the plugin available in every project on the current machine; use `--scope project` or `--scope local` to limit it to one repo. When installed, skills, agents, and commands are namespaced as `/production-engineering-standards:<name>` (e.g., `/production-engineering-standards:create-plan`, `/production-engineering-standards:code-review`).

To update, run `claude plugin marketplace update pes-marketplace` and then `claude plugin update production-engineering-standards@pes-marketplace`. After updating, remove the older version folders from the Claude Code plugin cache, `~/.claude/plugins/cache/pes-marketplace/production-engineering-standards/<old-version>/`, keeping only the version you just installed. The commands read plugin files only from the running version, but a leftover older copy is still on disk for a model to find.

**`.claude/` as a translation** — `.claude/` contains a translation of `.github/` content into Claude Code's format. It is kept in sync manually; `.github/` remains the source of truth for GitHub Copilot. When an adopting project copies in this standards repository:

- Copilot pulls instructions and skills from `.github/`
- Claude Code pulls the same content from `.claude/` and `CLAUDE.md`
- Both tools load the same engineering standards, expressed in their native formats

## Prompt-Driven Development

The repository preserves the controlled development lifecycle described above under "Core Development Lifecycle" — each milestone (optional FOUNDATION, RED, GREEN, optional REFACTOR) gets its own Implementation Plan and its own Human Review gate (a small change may use one paired plan for RED and GREEN, approved once and still executed in that order), and a capability or layer may need a sequence of several such milestones, as `Plan.md` defines.

The separation matters because requirements, planning, contract definition, testing, implementation, and refactoring represent different authorization boundaries.

A single end-to-end request does not automatically remove those boundaries.

### Artifact authority

PDD artifacts have distinct responsibilities:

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

Do not silently reconcile material conflicts between approved artifacts.

Stop and surface conflicts for human review.

### Approval, replanning, and Final Review

- **Approval is recorded in the artifact.** Requirements, Plan, and contract record human-review approval in their Status sections; each Implementation Plan records approval and execution in its Human Review section. Only the user approves; an approval given in conversation is written into the artifact before work continues. Commands read approval only from the artifact.
- **Plans can be replanned, with approval.** A Plan may be revised freely before approval. After approval it is the execution baseline and is never changed silently. A blocker that invalidates scope, order, architecture, assumptions, or acceptance criteria stops execution: the milestone is recorded as `Blocked — <reason>` in `Plan.md`, its Implementation Plan records that execution stopped and needs re-approval, the Plan is revised through `create-plan` and returns to awaiting review, and work continues only after the user approves it. A revision keeps executed milestones and their evidence unchanged.
- **Final Review closes a work item.** Only `review-code` or `review-production-readiness`, run for a named work item, perform the Final Review and write `docs/.ai/<work-item>/Final-Review.md`. Other reviews, such as `review-architecture`, are intermediate.

### Scope control

Engineering standards are a review and design lens, not authorization to invent requirements or expand approved scope.

Do not introduce additional architecture, observability, resilience, security features, infrastructure, dependencies, or other non-functional work unless approved scope requires it.

## Skills as the Knowledge Layer

Skills are the primary home for reusable engineering knowledge.

A skill may contain:

```text
SKILL.md
references/
templates/
checklists/
examples/
scripts/
```

Examples include:

- requirements analysis
- Prompt-Driven Development
- architecture design
- distributed systems
- API design
- code quality (size, naming, reuse, comments, and the High/Medium/Low severity scale; projects override the defaults in `docs/code-standards.md`)
- testing
- resilience and degradation
- observability
- security
- compliance engineering
- production readiness
- LLM engineering (model-backed behavior, RAG, agents and tools, AI gateways, LLM evaluation)
- Java and Spring Boot
- Python and FastAPI
- Oracle to PostgreSQL modernization

## Agents as Responsibilities

Agents own durable responsibilities such as:

- planner
- test engineer
- implementation engineer
- refactoring engineer
- code reviewer
- architecture reviewer
- production-readiness reviewer

A specialized topic does not automatically require a dedicated agent.

For example, Oracle → PostgreSQL is reusable expertise used by planning, implementation, testing, and review, so it remains a skill.

## Adopting the Standards Repository

An application using these standards should remain its own repository.

The application owns:

```text
.github/copilot-instructions.md (Copilot) or CLAUDE.md (Claude Code)
docs/requirements.md (optional product-level requirements)
docs/.ai/<work-item>/requirements.md
docs/.ai/<work-item>/Plan.md
docs/.ai/<work-item>/<API-or-external-contract>.md
docs/.ai/<work-item>/NNN_Implementation_Plan_<Milestone>.md
docs/.ai/<work-item>/Final-Review.md
docs/.ai/strategies/<strategy>/Strategy.md (large requests)
source code
tests
build configuration
application-specific CI
```

**First step:** generate the application's instruction file for the tool it uses, from inside the application repository:

```text
/setup-claude-instructions    → CLAUDE.md                        (Claude Code; /production-engineering-standards:setup-claude-instructions when installed as a plugin)
/setup-copilot-instructions   → .github/copilot-instructions.md  (Copilot)
```

The file is loaded into every session in the repository, so the PDD rules apply even to free-form requests. It holds process rules and pointers only — no stack, versions, constraints, or commands; those live in `docs/requirements.md`, the build file, the Plan, and Implementation Plans. The command asks no questions, works for new and existing projects, and when it replaces an older file it lists every project-specific line it dropped and where that belongs. Rerun it whenever the template changes. The templates are:

```text
.github/skills/prompt-driven-development/templates/application-copilot-instructions.md  (→ .github/copilot-instructions.md)
.github/skills/prompt-driven-development/templates/application-claude-instructions.md   (→ CLAUDE.md)
```

The standards repository provides reusable:

```text
agents
skills
prompts
engineering knowledge
repository validation patterns
```

Do not commit machine-specific paths to a local checkout of this standards repository.

See:

- [Getting Started](docs/getting-started.md)
- [Customization Model](docs/customization-model.md)

## Oracle to PostgreSQL Modernization

Oracle → PostgreSQL is modeled as a **skill**, not a standalone agent:

```text
.github/skills/oracle-to-postgres-modernization/
  SKILL.md
  references/
  templates/
  examples/
```

Use:

```text
/migrate-oracle-to-postgres
```

when an explicit workflow entry point is useful.

## Validation

**Python repository validation:**

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tooling/tests -p 'test_*.py'
PYTHONDONTWRITEBYTECODE=1 python tooling/scripts/validate_repository.py
```

CI runs the same repository-level checks via `.github/workflows/validate.yml`.

**Claude Code plugin validation:**

```bash
claude plugin validate ./.claude
```

This validates the plugin manifest and subagent/command/skill structure. Note: `claude plugin validate` is a separate check from the Python validators above and is not currently run in CI — consider adding it to `.github/workflows/validate.yml` in a future update.

Application-specific enforcement such as:

- unit and integration tests
- architecture tests
- migration tests
- dependency scanning
- secret scanning
- database compatibility checks
- performance tests

belongs in the adopting application.

## Human Review

Agents, skills, prompts, and instructions may accelerate engineering work, but they do not approve requirements, plans, contracts, architecture decisions, or production changes on behalf of a human reviewer.

Do not claim that tests, validators, builds, migrations, or commands passed unless they were actually executed or the result was explicitly supplied.
