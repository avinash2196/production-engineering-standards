"""0.17.0 (brief F S3, S4): work items of one strategy run in parallel, each in
its own worktree; approved documents are merged first. Checked in both tools."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREES = [".github", ".claude"]
PDD = "skills/prompt-driven-development"


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def in_trees(rel: str) -> dict[str, str]:
    return {f"{tree}/{rel}": read(f"{tree}/{rel}") for tree in TREES}


def commands(op: str) -> dict[str, str]:
    return {rel: read(rel) for rel in (f".github/prompts/{op}.prompt.md", f".claude/commands/{op}.md")}


class ParallelTestCase(unittest.TestCase):
    def check(self, texts: dict[str, str], *phrases: str) -> None:
        for rel, text in texts.items():
            for phrase in phrases:
                self.assertIn(phrase, text, (rel, phrase))


class StartTest(ParallelTestCase):
    def test_command_has_the_start_mode(self):
        self.check(
            commands("create-strategy"),
            "`create-strategy <strategy> start`",
            "`prompt-driven-development` Starting Parallel Work",
            "`Next: approve Strategy.md, then prepare-pr strategy <strategy>`",
        )
        self.assertIn("  - execute\n", read(".github/prompts/create-strategy.prompt.md").split("---\n")[1])

    def test_readiness_is_read_from_the_default_branch(self):
        self.check(
            in_trees(f"{PDD}/strategy.md"),
            "## Starting Parallel Work",
            "after `git fetch`",
            "read only to show progress",
            "**ready**", "**waiting**", "**running**", "**done**",
            "ask the user; never guess",
        )

    def test_creates_only_on_the_users_go(self):
        self.check(
            in_trees(f"{PDD}/strategy.md"),
            "Create nothing before the user says which work items to start.",
            "git worktree add --no-track -b <work-item> ../<repository>-worktrees/<work-item> origin/<default branch>",
            "When the branch or the folder already exists, create nothing for it",
            "`.env`",
        )

    def test_removal_is_safe(self):
        for rel, text in in_trees(f"{PDD}/strategy.md").items():
            self.assertIn("only on the user's word", text, rel)
            self.assertIn("Never use `--force` and never delete a branch", text, rel)
            self.assertNotRegex(text, r"git worktree remove[^`\n]*(--force|-f\b)", rel)
            self.assertNotRegex(text, r"git branch -[dD]", rel)

    def test_each_tool_opens_its_own_chat(self):
        self.check(in_trees(f"{PDD}/strategy.md"), "one chat per work item", "`claude`", "`copilot`")


class DocumentsOnlyRunTest(ParallelTestCase):
    def test_prepare_pr_accepts_only_approved_documents(self):
        self.check(
            commands("prepare-pr"),
            "**Documents-only run.**",
            "`prepare-pr strategy <strategy>`",
            "an approved strategy",
            "an approved contract with its approved requirements and Plan",
            "a Final Review with the user's decision",
            "Any other changed file stops it",
            "runs no test suite",
            "the same draft, digest, and go",
        )

    def test_reviewer_and_planner_boundaries(self):
        for rel in (".github/agents/code-reviewer.agent.md", ".claude/agents/code-reviewer.md"):
            self.assertIn("approved documents of a documents-only run", read(rel), rel)
        for rel in (".github/agents/planner.agent.md", ".claude/agents/planner.md"):
            self.assertIn("`create-strategy <strategy> start` may create and remove worktrees", read(rel), rel)


class SharedContractTest(ParallelTestCase):
    def test_owner_reports_its_consumers(self):
        self.check(
            commands("create-api-contract"),
            "shared contract of a strategy",
            "list the consumers that wait for it",
            "then prepare-pr <work-item>",
        )
        self.check(in_trees(f"{PDD}/strategy.md"), "An amended shared contract")


class RoutingAndGuidesTest(ParallelTestCase):
    def test_templates_route_large_requests(self):
        for tool in ("claude", "copilot"):
            for rel, text in in_trees(f"{PDD}/templates/application-{tool}-instructions.md").items():
                section = re.search(r"^## Command Routing\n(.*?)(?=^## )", text, re.MULTILINE | re.DOTALL).group(1)
                self.assertIn("`create-strategy <strategy>`", section, rel)
                self.assertIn("`docs/.ai/strategies/*/Strategy.md`", section, rel)
                self.assertIn("`docs/.ai/strategies/<strategy>/Strategy.md`", text.split("## Planning Artifacts")[1], rel)

    def test_guides(self):
        for rel in ("README.md", "docs/getting-started.md"):
            text = read(rel)
            self.assertIn("create-strategy", text, rel)
            self.assertIn("in parallel", text, rel)
            self.assertNotIn("go <digest>", text, rel)
        self.assertIn("not yet validated", read("README.md"))
        self.assertIn("When Does the Work Stop?", read("docs/getting-started.md"))


if __name__ == "__main__":
    unittest.main()
