# Requirements — <work-item>

<!-- Template guidance — remove every template comment from the finished artifact.
Apply the `requirements-analysis` skill's Requirements Capture rules to every section below. Build this artifact from this template, the user's input, and inspection of the current repository — never from another work item's requirements artifact. -->

<!-- Always keep: Goal; Status; Requirements; Explicit Exclusions; Acceptance Criteria; Clarification Log; Provenance Check. Leave out any other section that does not apply (`prompt-driven-development` Sections that do not apply) and name it in the last line: `Left out (does not apply): <section> — <reason>`. -->

Every item ends with one source label:

- `[User: brief]` or `[User: Qn]` — stated by the user, in the brief or in the answer to clarification question n (see Clarification Log).
- `[Repo: <path>:<line>]` — established by inspecting the current repository during this capture.
- `[Artifact: <work-item>/<file> <ID>]` — an approved requirement of another work item that this work item explicitly depends on; quote it, do not extend it.
- `[Artifact: <repository>/strategies/<strategy>/Strategy.md <ID>]` — a requirement or decision of this work item's strategy; name the commit once under Business Context.
- `[Derived from <sources> — confirmed Qn]` — a consequence derived from other items; recorded only after the user confirmed it.
- `[Left to <phase> — non-blocking]` — valid only in Non-Blocking Decisions.

## Goal

## Status

Awaiting human review. This artifact does not authorize a Plan, contract, Implementation Plan, test, or code change.

<!-- Only the user approves. On approval, replace the line above with: Approved by <name> on <date>. -->

## Relationship to Product-Level Requirements

<!-- State which product-level statements this work item changes or makes out of date, each with its source. A statement this work item contradicts or replaces is recorded as changed only after the user confirmed it (`Derived … confirmed Qn`); never record it as still in force without confirmation. Omit this section when there is no product-level `docs/requirements.md`. -->

## Business Context

<!-- `requirements-analysis` Business Intent: the problem and why now, the actors and what each may and may not do, the business outcome and how it is seen, and the business rules and invariants (including identity and equality). Each item with its source label. -->

## Repository-Confirmed Facts

<!-- Only facts established by inspection during this capture, each with `[Repo: <path>:<line>]`. No `Derived` items here — a confirmed derived consequence goes under Requirements. Existing tests and behavior are facts, not requirements. -->

## Requirements

## Scenarios

<!-- Concrete examples of the main flows, including what must happen when something goes wrong. Each with its source label and the acceptance criteria it maps to. -->

## Operational Characteristics

| Characteristic | Answer | Source |
|----------------|--------|--------|

<!-- One row per characteristic this work item could change or depends on. Record "not required for this work item" as not required. It is not an exclusion unless the user excluded it. -->

## Real-System Verification

| System | Proven how | Where it runs | Who deploys / revision read by | Fake built from | Cannot run locally | Gap accepted | Source |
|--------|------------|---------------|--------------------------------|-----------------|--------------------|--------------|--------|

<!-- `requirements-analysis` Real-System Verification: one row per external system the work item calls. "Gap accepted" only with the user's answer. Omit this section when the work item calls no external system. -->

## Diagnosis

<!-- Fix work items only (`requirements-analysis` Diagnosis Before a Fix): the quick-path line with its evidence, or the evidence read, the reproduction, the root cause with citations, the alternatives ruled out, and evidence requested from the user. Omit this section for other work items. -->

## Decisions Deferred to Later Milestones

<!-- In scope for this work item, decided by a named later milestone (for example CONTRACT). Each with that milestone and its source. Something not in this work item at all is an Explicit Exclusion, not a deferral. -->

## Explicit Exclusions

<!-- Only what the user or an approved artifact excludes — capabilities that must not be introduced. Each with its source. -->

## Non-Blocking Decisions

<!-- Decisions left to a later phase that do not change correctness or approved scope. Label each `[Left to <phase> — non-blocking]`; never `Derived`. -->

## Acceptance Criteria

<!-- Each criterion traces to the requirement IDs above, and every requirement above has at least one criterion. -->

## Clarification Log

| Q | Question | Answer |
|---|----------|--------|

<!-- One row per question asked for this work item, numbered continuously across every clarification round and every review — never restarting at 1. -->

## Provenance Check

<!-- Completed before finalizing (`requirements-analysis` Requirements Capture), and re-derived after every edit. Each line lists what was checked — a count or a restated earlier check is not a pass. -->

- Every item above carries a source label.
- `Derived` items, each with its confirming `Qn`: <list>
- `Left to` items: <list>
- `Repo` citations verified against the current repository during this capture: <list>
- Requirements without an acceptance criterion: <none, or list>
- Scenarios without an acceptance criterion: <none, or list>
- Statements that contradict each other, including product-level statements this work item relies on: <none, or list>
- Answers taken from a recommended option, each with its confirming `Qn`: <none, or list>
- No statement about this artifact as a whole (for example "nothing was inferred") is made unless it was checked.
