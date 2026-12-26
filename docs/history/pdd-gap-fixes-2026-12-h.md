# PDD Gap Fixes — December 2026 (batch H): new-chat points give the command to paste

Status: change plan approved by the user on 2026-12-25; applied for 0.16.3. The version in the manifests is not bumped yet. Trial pending.

## Evidence

| ID | Source | What happened | Class |
| --- | --- | --- | --- |
| H1 | Voice-Narration `public-readiness-fixes` (plugin 0.16.2, Claude Code, 2026-12-25) | After the requirements were approved, the main chat mentioned the new-chat rule once, then said continuing in the same chat was fine. The Plan, the first Implementation Plan, and its execution all ran in one chat, until the user asked whether the rule was being followed. | Plugin: the rule was only a `(new chat)` suffix on the `Next:` line, with no command to paste and nothing against staying. |
| H2 | Same run | `capture-requirements` spells out its own `Next:` line without `(new chat)`, although it crosses a new-chat point. `review-requirements` has the same gap in its `Next step:` line (found while preparing this fix). | Plugin |
| H3 | Same run | The generated instruction file, the only text every chat loads, did not mention new chats. | Plugin |
| H4 | Review of `prepare-pr` | `(new chat)` at the end of its last line could cover the next milestone's command or only the Final Review. | Plugin |

## Decisions (user, 2026-12-25)

| ID | Decision |
| --- | --- |
| H-D1 | At a new-chat point, the `Next:` line gives the full command to paste. The main conversation records the approval, repeats the command, and stops. It continues in the same chat only when the user asks. |
| H-D2 | The new-chat points do not change. In Claude Code, `prepare-pr` already runs in the chat opened after execution, so its last line no longer asks for another one. In Copilot, each fresh-context command still needs its own chat. |
| H-D3 | Wording change only: no new skill. |

## Changes

`.github/` and `.claude/` carry the same change. Words are v0.16.2 → 0.16.3, measured in `.claude/`.

| File | Change | Words |
| --- | --- | --- |
| `prompt-driven-development/SKILL.md` | Fresh Context: H-D1 replaces the suffix rule | 2,845 → 2,901 |
| `capture-requirements` | `Next:` line gives the command to paste | 511 → 522 |
| `review-requirements` | `Next step:` names the new chat | 333 → 345 |
| `prepare-pr` | Unclear `(new chat)` removed | 873 → 871 |
| `templates/application-claude-instructions.md` | PDD Workflow: new-chat paragraph | 1,559 → 1,618 |
| `templates/application-copilot-instructions.md` | PDD Workflow: new-chat paragraph, per command | 1,516 → 1,568 |
| `README.md`, `docs/getting-started.md` | Same wording; "each executed milestone" is now "each executed GREEN, OTHER, or REFACTOR milestone" | 2,824 → 2,844; 2,721 → 2,739 |
| `tooling/tests/test_pdd_controls.py` | The check for the old suffix is replaced by checks for the new wording; one new test covers the commands and templates in both trees | — |

Existing applications get the template paragraph only after they rerun `setup-claude-instructions` or `setup-copilot-instructions`.
