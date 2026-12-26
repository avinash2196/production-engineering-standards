---
description: "Split a large request into several work items through one reviewed Strategy.md. Planning only."
argument-hint: "strategy name; the large request, or `start` to prepare worktrees"
agent: "planner"
tools:
  - read
  - search
  - edit
  - execute
---

Plugin files: read this plugin's skills and templates only from the installed production-engineering-standards plugin running this command; never search plugin caches or read files from another installed version.

Apply `requirements-analysis`, `architecture-design`, and `prompt-driven-development` with its `strategy.md`; `distributed-systems` only when work items exchange data across services.

Strategy: operate only on the strategy the user names, a short kebab-case name. If none is named, ask and stop.

When the instruction file for the tool in use (`CLAUDE.md`, or `.github/copilot-instructions.md` in Copilot) is missing or has no Command Routing section, say so in one line of the report and name `setup-claude-instructions` or `setup-copilot-instructions`. It does not block.

**Start mode, `create-strategy <strategy> start`.** Follow `prompt-driven-development` Starting Parallel Work and skip the steps below. It changes no file in any repository.

1. **Inspect.** Read the request, the product-level `docs/requirements.md` when it exists, and the repositories it touches. When a repository cannot be read here, ask the user for what is needed; never guess.
2. **Decide whether to split.** Apply `requirements-analysis` Size Check. When the request is one work item, say so, name `capture-requirements <work-item>`, and stop.
3. **Ask.** When a requirement's owner, a work item's boundary, a repository, a dependency, or a shared architecture decision is open, ask focused clarification questions and stop. Give alternatives and a recommendation for each architecture decision. Ask only what the split needs; each work item asks its own detailed questions later.
4. **Write.** Create or update only `docs/.ai/strategies/<strategy>/Strategy.md` from `templates/Strategy.md`. Record every question and answer in its Clarification Log. Remove every template comment (`<!-- … -->`).
5. **Check.** Every requirement of the request has exactly one owner; no dependency circle exists; no two work items of one parallel group change the same files, schema, or test resource; each shared contract has one owner; Integration names a work item or a reason. Fix what fails. Report only what was fixed, what is open, and what the user must decide.

When revising a strategy, update every reference to each changed item, return its Status to awaiting review, and list the work items already started that the change affects.

Do not create requirements, a Plan, a contract, an Implementation Plan, tests, or production code. Do not approve the strategy yourself. End the report with `Next: approve Strategy.md, then prepare-pr strategy <strategy>`; when the current branch is the default branch, add `git switch -c strategy/<strategy>` before it. After the user merges that pull request, the next command is `create-strategy <strategy> start`.
