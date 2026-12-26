---
description: "Create or update an API/external contract from an approved Plan and requirements."
context: fork
agent: production-engineering-standards:planner
background: false
---

Act as an API designer.

Plugin files: read this plugin's skills and templates only from `${CLAUDE_PLUGIN_ROOT}`, the installed production-engineering-standards plugin running this command (in drop-in use, where that variable appears unexpanded, this project's `.claude/` folder); never search plugin caches or read files from another installed version.

Apply `api-design`, `requirements-analysis`, and `prompt-driven-development` with its `plan-rules.md`.

Work item: operate only on the work-item folder the user names (`prompt-driven-development` Work-Item Folders). If no work item is named, ask and stop.

When the arguments carry the user's answers to questions an earlier run stopped on, record each in the artifact under its question ID (`prompt-driven-development` Fresh Context).

Read the approved requirements and Plan before defining the contract. Confirm the Plan's Status records approval (`prompt-driven-development` Approval Status); if none is recorded, ask and stop.

This command executes the CONTRACT milestone recorded in the approved `Plan.md`. If the Plan records no CONTRACT milestone, or its predecessor is not satisfied, stop and surface that for human review. Resolve every decision the Plan assigns to the CONTRACT milestone; do not add scope the Plan does not assign.

Create or update only the API/external contract artifact inside the work item's folder.

Amendment mode: when `Plan.md` records a milestone `Blocked` because an approved contract decision cannot be met (`prompt-driven-development` Plan Integrity), revise the approved contract instead of executing the CONTRACT milestone. Change only that decision, add a row to the Amendments section (change, reason with evidence, impact, executed milestones that encode the old decision), update every reference to the changed decision, and return the contract to awaiting review. Do not change `Plan.md`; the Plan revision belongs to `create-plan`.

Every contract interface must be traceable to approved requirements or Plan scope.

When the requirements require externally settable configuration, define the names and shapes operators set (`prompt-driven-development` Plan Content Rule 2).

Do not invent endpoints, fields, validations, errors, status codes, compatibility behavior, or implementation details.

If material contract behavior is unresolved, ask focused clarification questions and stop. Do not finalize the contract until the blocking questions are resolved.

Do not create production code, tests, controllers, services, repositories, database schema, or implementation plans.

Do not approve the contract yourself. The user's approval is recorded in the contract's Contract Review Status, and the CONTRACT milestone is marked complete in `Plan.md` Execution Status, pointing to the contract (`prompt-driven-development` Approval Status); nothing else in `Plan.md` changes.

For a shared contract of a strategy (`prompt-driven-development` Work Item of a Strategy), list the consumers that wait for it, cover every decision the strategy says it must settle, and end with `Next: approve the contract, then prepare-pr <work-item>`.

Use the `api-design` skill's `templates/API-Contract.md` structure and answer every applicable Contract Completeness question from the approved requirements, the approved Plan, or the task prompt. Project-specific choices come only from those sources; this command stays project-neutral.

When the Plan records that this CONTRACT milestone changes an existing contract, follow `prompt-driven-development` Changed Contracts: start from the verified current contract, carry its unchanged content over, apply only the approved changes, and fill in the template's Baseline and Changes in This Work Item sections. If the baseline diverges from the repository or a published contract, stop and surface the divergence for human review.

Before stopping, check the contract with evidence: re-read the written contract, confirm each Contract Completeness question is answered or marked not applicable with a reason, and search for statements that contradict each other, the requirements, or the Plan. Fix what the sources already answer. For a decision the approved requirements or Plan explicitly defer to the contract, propose a resolution and record it in Decisions Resolved with Source `Proposed — deferred by <requirement or Plan item>` (or ask about it before writing); list every proposal in the report. The user's contract approval accepts the listed proposals, and a rejected proposal sends the contract back for revision. For anything the sources neither answer nor defer, ask focused clarification questions and stop instead of choosing. Do the check in full. The report gives one line that points to the contract's Decisions Resolved, and then only what was fixed, what is open, and what the user must decide.

When revising an existing contract (for example to fold in clarification answers), treat it as a revision, not a fresh draft:

- find every reference to each changed or newly resolved item — status lines, Decisions Resolved rows, checklists, cross-references, and "see below" pointers — and update all of them; no stale "unresolved", "blocked", or pointer text to removed sections may remain;
- record each answered clarification in Decisions Resolved with its source;
- if the contract contains a completeness checklist, give it exactly one row per `api-design` Contract Completeness question, never a self-invented list;
- in the self-check, compare against the previous version and report what changed and that every affected reference was updated.

Remove every template comment (`<!-- … -->`) from the finished artifact.

Before stopping, confirm that no label or identifier this artifact introduces reuses a label already defined by an approved artifact it references (`prompt-driven-development` Artifact Authority).
