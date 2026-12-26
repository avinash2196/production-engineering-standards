"""0.17.0 (brief F S1, S2, S5, S6): a large request becomes several work items
through one reviewed Strategy.md. Checked in both tools."""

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


class StrategyTestCase(unittest.TestCase):
    def check(self, texts: dict[str, str], *phrases: str) -> None:
        for rel, text in texts.items():
            for phrase in phrases:
                self.assertIn(phrase, text, (rel, phrase))


class SizeCheckTest(StrategyTestCase):
    def test_reasons_and_number(self):
        self.check(
            in_trees("skills/requirements-analysis/SKILL.md"),
            "## Size Check",
            "separate services, libraries, or repositories",
            "independently deliverable capabilities",
            "more than about 15 requirements",
            "Several small fixes in one repository are one work item",
            "The user may keep one work item",
        )

    def test_capture_stops_and_names_the_command(self):
        self.check(commands("capture-requirements"), "`requirements-analysis` Size Check", "`create-strategy <strategy>`")


class CreateStrategyCommandTest(StrategyTestCase):
    def test_runs_in_the_main_conversation(self):
        text = read(".claude/commands/create-strategy.md")
        front = text.split("---\n")[1]
        self.assertNotIn("context:", front)
        self.assertIn('agent: "planner"', read(".github/prompts/create-strategy.prompt.md"))

    def test_writes_only_the_strategy_and_stops(self):
        self.check(
            commands("create-strategy"),
            "`docs/.ai/strategies/<strategy>/Strategy.md`",
            "with its `strategy.md`",
            "Do not create requirements, a Plan, a contract, an Implementation Plan, tests, or production code.",
            "Do not approve the strategy yourself.",
            "ask focused clarification questions and stop",
            "has no Command Routing section",
        )


class StrategyRulesTest(StrategyTestCase):
    def test_part_is_listed_and_reviews_do_not_load_it(self):
        self.check(in_trees(f"{PDD}/SKILL.md"), "| `strategy.md` |", "`docs/.ai/strategies/<strategy>/Strategy.md`")
        for op in ("review-code", "review-production-readiness", "implement-approved-plan"):
            for rel, text in commands(op).items():
                self.assertNotIn("`strategy.md`", text, rel)

    def test_rules(self):
        self.check(
            in_trees(f"{PDD}/strategy.md"),
            "Every requirement is owned by exactly one work item",
            "The user makes each architecture decision",
            "stores no progress status",
            "never by a folder on one computer",
            "A new work item needs a revised, approved strategy",
            "integration work item",
            "does not change the same files, database schema, or shared test resource",
            "`contract`",
            "`code`",
        )

    def test_each_split_reason_has_one_level(self):
        self.check(in_trees(f"{PDD}/strategy.md"), "Delivered and useful alone", "Useful only together with the rest")
        self.check(
            in_trees(f"{PDD}/milestone-types.md"),
            "- **independent capabilities:**",
            "one that is delivered and useful alone is its own work item",
        )
        self.check(commands("create-plan"), "is its own work item")

    def test_approval_is_the_users(self):
        self.check(in_trees(f"{PDD}/strategy.md"), "Only the user approves", "before any of its work items starts")


class StrategyTemplateTest(StrategyTestCase):
    def test_sections_and_no_status_column(self):
        for rel, text in in_trees(f"{PDD}/templates/Strategy.md").items():
            for heading in (
                "Goal", "Status", "Requirements", "Work Items", "Parallel Groups", "Shared Contracts",
                "Architecture Decisions", "Integration", "Out of Scope", "Risks", "Clarification Log",
            ):
                self.assertRegex(text, rf"(?m)^## {heading}$", (rel, heading))
            table = re.search(r"^## Work Items\n(.*?)^## ", text, re.MULTILINE | re.DOTALL).group(1)
            header = next(line for line in table.splitlines() if line.startswith("|"))
            self.assertNotIn("Status", header, rel)
            for column in ("Repository", "Owns", "Split reason", "Depends on"):
                self.assertIn(column, header, rel)
            self.assertIn("Awaiting human review.", text, rel)


class WorkItemOfAStrategyTest(StrategyTestCase):
    def test_commands_follow_the_strategy(self):
        for op in ("capture-requirements", "create-plan", "create-implementation-plan"):
            self.check(commands(op), "`prompt-driven-development` Work Item of a Strategy")
        self.check(
            in_trees(f"{PDD}/strategy.md"),
            "## Work Item of a Strategy",
            "instead of asking again",
            "names the commit",
            "a newer version exists",
        )


class ArchitectureTest(StrategyTestCase):
    def test_shared_decisions_live_in_the_strategy(self):
        self.check(in_trees("skills/architecture-design/SKILL.md"), "Decisions shared by several work items")
        self.check(commands("review-architecture"), "`Strategy.md`")


if __name__ == "__main__":
    unittest.main()
