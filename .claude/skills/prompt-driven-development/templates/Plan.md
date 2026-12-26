# Plan

<!-- Template guidance — remove every template comment from the finished artifact.
Apply the `prompt-driven-development` skill's Plan Content Rules to every section below. The Plan defines WHAT is delivered and in which milestone order — not HOW (Implementation Plans) and not externally observable behavior (the API/external contract). After approval it is the single source of truth for the complete development. -->

<!-- Always keep: Status; Objective; In Scope; Out of Scope; Milestones; Requirement Traceability; Verification Commands; Verification Environment; Execution Status; Risks; Final Acceptance Criteria. Leave out any other section that does not apply (`prompt-driven-development` Sections that do not apply) and name it in the last line: `Left out (does not apply): <section> — <reason>`. -->

## Status

Awaiting human review. This Plan authorizes no contract, Implementation Plan, test, or code change until approved.

<!-- Only the user approves (`prompt-driven-development` Approval Status). On approval, replace the line above with: Approved by <name> on <date>. Before approval this Plan may be revised freely; after approval only through replanning that the user approves (`prompt-driven-development` Plan Integrity). A revised Plan returns to "Awaiting human review". -->

## Objective

## Current State

<!-- Describe only what inspection of the repository shows. When this work item changes existing code, list the existing behavior it affects and the existing tests that cover that behavior, naming them. For a new project with no code yet, say so. -->

## In Scope

## Out of Scope

## Requirements and Constraints

<!-- Include only confirmed requirements, confirmed constraints, and repository-confirmed facts. -->

## Non-Blocking Open Decisions

<!-- List only decisions that do not block approval or change the correctness/scope of the current Plan.

Material unresolved decisions must be clarified before this Plan is approved.

Decisions the requirements explicitly defer to the API/external contract are not listed here as open — they are owned by the CONTRACT milestone and listed under External Contract Requirements. -->

## External Contract Requirements

<!-- Identify whether an API or other external contract must be defined before implementation.

If applicable, state the required contract artifact, the approved scope it must cover, and every decision it must resolve (including decisions the requirements defer to it). Do not resolve, narrow, or presume any of them here.

If the work item leaves an existing contract unchanged, reference that contract here as a constraint and record no CONTRACT milestone.

If the work item changes an existing contract, name the current contract the CONTRACT milestone starts from as its baseline (`prompt-driven-development` Changed Contracts) and list only the changes it must define. -->

## Milestones

Decomposition: one pair | one pair, one plan | one milestone | Split: <reason — separate engineering decision, size, independent capabilities, different risk, ordering, or different verification setup>

Grouped: <small changes of one kind — why they are one kind; omit this line when nothing is grouped>

<!-- Apply the `prompt-driven-development` skill's Adaptive Milestone Decomposition rules: as few milestones as keep each Implementation Plan reviewable; split only for a stated reason, never mechanically.

A milestone represents one independently approved execution boundary — CONTRACT, FOUNDATION, RED, GREEN, REFACTOR, or OTHER. There is no containing milestone that owns several of these as internal phases; a capability or layer that needs more than one milestone type gets a separate milestone entry for each (for example: Persistence RED, then Persistence GREEN, as two entries, not one "Persistence" milestone with a RED/GREEN lifecycle).

Record milestones in one strictly linear order. When a CONTRACT milestone exists it is the first milestone after Plan approval, and any FOUNDATION milestone follows it.

For each milestone record:

- capability / purpose: the independently reviewable unit of behavior this milestone covers
- rationale: why this boundary was chosen
- milestone type: CONTRACT | FOUNDATION | RED | GREEN | REFACTOR | OTHER
- predecessor: exactly one — Plan approval for the first milestone, otherwise one earlier milestone (e.g. the CONTRACT milestone a FOUNDATION milestone follows, or the RED milestone a GREEN milestone depends on)
- scope: the behavior or prerequisite this milestone covers, stated without naming classes, files, methods, test classes, or internal design
- owned requirements / concerns: the approved requirements and cross-cutting concerns (e.g. validation, authorization, error mapping, observability, persistence behavior — illustrative only) explicitly assigned to this milestone. A GREEN milestone may own delivery of an approved behavioral requirement while its predecessor RED milestone verifies that same requirement without being treated as its implementation owner.
- explicit exclusions
- success criteria: what successful completion of this milestone means. Only a RED milestone may end with a failing check; every other milestone ends with all its verification commands passing.

For an OTHER milestone also record:

- no-behavior-change statement: why none of its owned requirements adds or changes production behavior
- baseline evidence: what shows the problem or starting state before the change
- preserved tests: the existing tests that prove behavior is preserved and must pass afterwards
- completion evidence: what shows the change is done

For a RED milestone whose evidence is an existing failing test also record:

- existing failing test: the test, its current failure, and the requirement it expresses (`prompt-driven-development` Failing Tests: RED or OTHER)

For a standalone REFACTOR milestone (no preceding GREEN in this work item) also record:

- GREEN baseline: the existing system's verification suite passing on the unmodified repository
- preserved tests: the existing tests that cover the code being restructured

A milestone must not authorize work from a later milestone. Recording a milestone here does not itself authorize it — each repository-changing milestone still requires its own Implementation Plan, Human Review, and execution, in that order. A CONTRACT milestone changes no executable artifact and has no Implementation Plan; its human-reviewed deliverable is the contract artifact itself.

A FOUNDATION milestone requires its own approved Implementation Plan and Human Review before any repository change, exactly like a RED, GREEN, REFACTOR, or OTHER milestone. It is conditional — include one only for a genuine executable prerequisite (e.g. initial project scaffolding, required build/dependency/test-infrastructure setup) that the RED milestones it serves need (record which ones), never merely because a production type or behavior that RED is meant to drive does not yet exist. FOUNDATION is not a way to change code outside the RED/GREEN/REFACTOR sequence or without approval. -->

## Requirement Traceability

| Requirement / Concern | Owning Milestone | Verifying Milestone |
| --- | --- | --- |
|  |  |  |

<!-- Every approved requirement and cross-cutting concern appears exactly once (Plan Content Rule 8). Rows that no milestone delivers use exactly one of these forms:
- exclusion (must not be introduced): Owning "none — exclusion", Verifying "Final Review";
- not required for this work item: Owning "none — not required", Verifying "none"; never called an exclusion;
- preserved existing behavior: Owning "none — preserved", Verifying the milestone whose preserved tests cover it;
- a requirement the Final Review itself fulfils: Owning "none — Final Review obligation", Verifying "Final Review". -->

## Verification Commands

<!-- List the commands that verify milestones, each with its source (requirements, or repository evidence such as the build file). Do not take them from the application instruction file. For a project with no build yet, state that the FOUNDATION milestone establishes them. -->

## Verification Environment

| Milestone | Level | Target | Who deploys | Fake built from | Source |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

<!-- Plan Content Rule 14: one row per milestone, prefilled from the requirements' Real-System Verification; every row that differs, is new, or is not covered is confirmed by the user (`User: Qn`). Levels: local tests, local container, deployed test service, CI, user run. -->

## Execution Status

| Milestone | Status | Evidence / Notes |
| --- | --- | --- |
|  | Pending |  |

<!-- A newly created Plan records every milestone as Pending; a revision keeps executed milestones and their evidence unchanged. After Plan approval, update only execution/status information unless an explicit replanning step is approved. Status values: Pending; `Waiting — <named input> from <who>` while an approved milestone waits on an input or action from the user (no replanning); `Blocked — <reason>` for a blocker, until a revised Plan is approved; completed, with evidence. Keep each row on one line; put evidence (each command as run with its trimmed real output) below the table and point to it from the row. -->

## Risks

<!-- Risks and mitigations must not weaken, reinterpret, or contradict an approved requirement. A mitigation may reference only in-scope work; one that needs new scope is a question, not a plan item. Cite repository evidence for each risk. -->

## Final Acceptance Criteria

| Criterion | Source | Demonstrated by |
| --- | --- | --- |
|  |  |  |

<!-- Every acceptance criterion from the requirements and every Plan-level success criterion. "Demonstrated by" names the milestone whose completion evidence shows it, or Final Review inspection; that milestone must be able to produce that evidence. A criterion that names a real external system also states its evidence kind: real, double, or not proven (accepted Qn). -->
