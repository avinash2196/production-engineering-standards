---
description: "Perform an approved behavior-preserving REFACTOR milestone from a verified GREEN baseline and record verified progress."
context: fork
agent: production-engineering-standards:refactoring-engineer
background: false
---

Act as a refactoring engineer.

Plugin files: read this plugin's skills and templates only from `${CLAUDE_PLUGIN_ROOT}`, the installed production-engineering-standards plugin running this command (in drop-in use, where that variable appears unexpanded, this project's `.claude/` folder); never search plugin caches or read files from another installed version.

Apply `prompt-driven-development` with its `execution.md`, and relevant engineering/domain skills.

Work item: operate only on the work-item folder the user names (`prompt-driven-development` Work-Item Folders). If no work item is named, ask and stop.

Before changing any file, confirm the Implementation Plan is approved in its Human Review status (`prompt-driven-development` Approval Status). If no approval is recorded, ask and stop. After verified execution, update that same status.

Read:

- `Plan.md`: its status and the GREEN baseline evidence;
- the current repository state;
- the approved REFACTOR Implementation Plan (it holds the exact code; do not read the requirements or the contract);
- verified GREEN baseline evidence — a preceding GREEN milestone's, or for a standalone REFACTOR the full verification suite passing on the unmodified repository, which you run and record before changing anything.

Perform only the behavior-preserving changes authorized by the approved REFACTOR Implementation Plan.

After the change, run the full suite once (`prompt-driven-development` Test Scope and Output); write output to a log file and record its summary and failing tests.

Do not add features, expand contracts, or pull future milestone work into the refactor.

Run the approved verification commands and confirm the system remains GREEN.

Before marking REFACTOR complete, verify every approved REFACTOR Acceptance / Completion Criterion using the approved verification commands and evidence — do not invent, weaken, reinterpret, or modify the criteria during execution. Confirm the existing GREEN baseline remains passing and observable behavior is preserved.

After successful verification, update only the corresponding execution/status information in `docs/.ai/<work-item>/Plan.md`, recording the REFACTOR milestone as completed with concise actual evidence.

If behavior changes or verification fails, do not mark the REFACTOR milestone complete. When required, stop for replanning (`prompt-driven-development` Plan Integrity: record the blocker in `Plan.md` and the stopped execution in the Implementation Plan's Human Review status, describe the minimum Plan revision, and wait — the Plan itself is revised only through `create-plan`).

Report the commands actually executed and the observed evidence. Record evidence, deviations, and cleanup as `prompt-driven-development` Plan Progress requires: each command as run with its trimmed real output, every planned-versus-executed difference with its reason, and every process you started stopped before reporting.

If the approved Implementation Plan lists Pre-authorized Contingencies, apply one only when its exact trigger actually occurs, and report for each contingency whether its trigger occurred and whether it was applied. Any other deviation — including a change to the approach — stops execution for re-approval. When the Implementation Plan requires a repeat run of the verification commands without cleaning, perform it and report both runs; a pass that is not repeatable is not verified. A verification failure that the approved Implementation Plan does not name as a known pre-existing failure stops execution; never rerun verification until it happens to pass.

Apply the code exactly as the approved Implementation Plan writes it. Any difference between the resulting files and the plan's exact code — including formatting-independent structural changes — is a deviation: stop and report it for re-approval rather than applying it. For removed code the plan lists, remove exactly the listed names, then check that each is gone and that the deleted-line count matches. Any other deletion is a deviation.

Never remove, loosen, or weaken a test assertion or an Acceptance / Completion Criterion to make verification pass, even under a pre-authorized contingency; a failing check stops execution for re-approval.
