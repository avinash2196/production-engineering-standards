# Prompt-Driven Development — Strategy for Large Requests

Part of the `prompt-driven-development` skill (see its Parts table). Apply it together with the core `SKILL.md`.

## Strategy Artifact

A strategy splits one large request into several work items (`requirements-analysis` Size Check). It is one reviewed artifact, `docs/.ai/strategies/<strategy>/Strategy.md`, built from `templates/Strategy.md`. Only the user approves it, in its Status section, before any of its work items starts. It authorizes no code: each work item still has its own requirements, Plan, contract, Implementation Plans, and Final Review, each with its own approval.

- **Ownership.** Every requirement is owned by exactly one work item, and every work item owns at least one or is the integration work item. Keep the user's meaning (`requirements-analysis` Requirements Capture).
- **Architecture decisions.** Record the decisions that several work items share, such as service boundaries, data ownership, synchronous or asynchronous calls, broker, and authentication. The user makes each architecture decision: give the alternatives and a recommendation, ask, and wait. A decision that concerns one work item belongs in that work item.
- **Repositories.** Name each repository by its remote URL or name, never by a folder on one computer. The strategy lives in the repository where `create-strategy` ran.
- **No status.** The strategy stores no progress status. Progress is read from each work item's own artifacts.
- **Changes.** A new work item needs a revised, approved strategy; so does a changed dependency, shared contract owner, or architecture decision. Say which started work items the change affects. A finding never adds a work item on its own (`SKILL.md` When Work Stops).

## Split Levels

Each reason to split belongs to one level.

| Test | Level | Reasons |
| --- | --- | --- |
| Delivered and useful alone | Work item, in the strategy | Separate service, library, or repository; independently deliverable capability |
| Useful only together with the rest | Milestone, in `Plan.md` | Separate engineering decision, size of one Implementation Plan, behaviors verified on their own, different risk, ordering, different verification setup |

Use as few work items as keep each one independently deliverable. Never split by layer, or to reach a number.

## Dependencies and Parallel Work

A dependency names the other work item and its kind:

- `contract`: this work item needs the other's API/external contract. It may start when that contract is approved and merged into its repository's default branch.
- `code`: this work item needs the other's code. It may start when the other's Final Review has the user's decision and its code is merged.

Dependencies never form a circle; two work items that need each other's contract depend on the contracts only, and each contract has one owner. Two work items are in one parallel group only when neither needs the other and each does not change the same files, database schema, or shared test resource (such as a port or test database) as the other.

**Shared contracts.** Each contract between work items has one owner, which delivers it as its CONTRACT milestone. Consumers never write their own version. After the user approves it, `prepare-pr <work-item>` drafts a documents-only pull request, and the consumers may start once the user has merged it. An amended shared contract goes the same way; the report names every consumer.

**Integration.** When work items call or exchange data with each other, the last row is an integration work item that tests them together and depends on the `code` of all of them. When the parts are independent, or the user does not want it, record the reason under Integration instead.

## Starting Parallel Work

`create-strategy <strategy> start` shows where every work item stands and, on the user's word, prepares a worktree for each one that is ready.

1. **Check the strategy.** It must be approved and merged into the default branch. Otherwise stop with `Next: prepare-pr strategy <strategy>`.
2. **Read each work item's state** from the default branch of its repository, after `git fetch`. Work-item branches and worktrees are read only to show progress. Ask the user where the clone of another repository is; do not write that folder into the strategy. When a repository or artifact cannot be read, ask the user; never guess.
   - **done**: its Final Review with the user's decision, and its code, are merged.
   - **running**: its branch or worktree exists, or its requirements are merged.
   - **ready**: not started, and every dependency is met (Dependencies and Parallel Work).
   - **waiting**: not started; name each open dependency and what is missing.
3. **Report** one table with work item, repository, state, and what it waits for, and ask which ready work items to start. Create nothing before the user says which work items to start.
4. **Create** for each chosen work item, from the main checkout of its repository (the first entry of `git worktree list`): `git worktree add --no-track -b <work-item> ../<repository>-worktrees/<work-item> origin/<default branch>`. When the branch or the folder already exists, create nothing for it and say so. Never commit, push, or change a file.
5. **Hand over** for each one: the folder, how to open it, and the first command, `capture-requirements <work-item>`, with the strategy's name, and its repository and merged commit when it is another one. Use one chat per work item: open the folder in the editor or app, or run `claude` or `copilot` in it. In Copilot, every later command of that work item also gets a new chat in that folder. Say that local files such as `.env` and installed packages are not in a new worktree.
6. **Remove** a worktree only when its work item is done, and only on the user's word: `git worktree remove <folder>`. Git refuses when there is unsaved work, but it deletes ignored files such as `.env` without asking, so first list them (`git status --short --ignored`) and tell the user. Never use `--force` and never delete a branch.

## Work Item of a Strategy

A work item belongs to a strategy when the user names the strategy or a `Strategy.md` lists the work item. Then:

- Read its row, the requirements it owns, its shared contracts, and the architecture decisions. Record them with the source label `[Artifact: <repository>/strategies/<strategy>/Strategy.md <ID>]`, instead of asking again. The requirements artifact names the commit of the strategy and of each shared contract it was built on.
- Stop before writing when the strategy is not approved, or when a dependency is still open; name the dependency and what is missing. When the other repository cannot be read, ask the user.
- Stop when a newer version exists on the default branch than the commit the requirements name, and say what changed. The work item's artifacts are revised before work continues.
- When the work needs something the strategy gives to another work item, or contradicts a decision, stop and route it to a strategy revision.
