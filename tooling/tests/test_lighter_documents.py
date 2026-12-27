"""0.17.0 (brief F S8): lighter documents for small fixes, with every review and
approval kept. Every rule is checked in the Copilot and the Claude Code files."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREES = [".github", ".claude"]
PDD = "skills/prompt-driven-development"

KEEP = {
    "requirements.md": [
        "Goal", "Status", "Requirements", "Explicit Exclusions", "Acceptance Criteria",
        "Clarification Log", "Provenance Check",
    ],
    "Plan.md": [
        "Status", "Objective", "In Scope", "Out of Scope", "Milestones", "Requirement Traceability",
        "Verification Commands", "Verification Environment", "Execution Status", "Risks",
        "Final Acceptance Criteria",
    ],
    "Implementation-Plan.md": [
        "Milestone", "Milestone Type", "Review Summary", "Authoritative References",
        "Preconditions / Predecessor Evidence", "Files in Scope", "Proposed Changes",
        "Proposed Code / Tests", "Acceptance / Completion Criteria", "Verification", "Risks",
        "Explicitly Out of Scope", "Human Review",
    ],
}


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def in_trees(rel: str) -> dict[str, str]:
    return {f"{tree}/{rel}": read(f"{tree}/{rel}") for tree in TREES}


def commands(op: str) -> dict[str, str]:
    return {rel: read(rel) for rel in (f".github/prompts/{op}.prompt.md", f".claude/commands/{op}.md")}


class LighterDocumentsTest(unittest.TestCase):
    def check(self, texts: dict[str, str], *phrases: str) -> None:
        for rel, text in texts.items():
            for phrase in phrases:
                self.assertIn(phrase, text, (rel, phrase))


class GroupingTest(LighterDocumentsTest):
    def test_small_changes_of_one_kind_share_a_milestone(self):
        self.check(
            in_trees(f"{PDD}/milestone-types.md"),
            "**Grouped small changes.**",
            "about 500 lines",
            "Removed code that is only listed does not count",
            "`Grouped: <changes> — <why they are one kind>`",
            "Grouping never merges RED and GREEN and removes no approval",
        )

    def test_too_long_plan_is_the_users_choice(self):
        self.check(in_trees("skills/implementation-planning/SKILL.md"), "passes about 500 lines", "review it as it is, or split it")
        self.check(commands("create-implementation-plan"), "about 500 lines")
        self.check(commands("create-plan"), "`Grouped:")


class LeftOutSectionsTest(LighterDocumentsTest):
    def test_one_rule_and_one_line(self):
        self.check(
            in_trees(f"{PDD}/execution.md"),
            "`Left out (does not apply): <section> — <reason>`",
        )

    def test_every_template_names_its_keep_list_and_has_those_sections(self):
        for name, sections in KEEP.items():
            for rel, text in in_trees(f"{PDD}/templates/{name}").items():
                match = re.search(r"<!-- Always keep: (.*?)\. ", text, re.DOTALL)
                self.assertIsNotNone(match, rel)
                self.assertEqual(match.group(1).split("; "), sections, rel)
                self.assertIn("`Left out (does not apply): <section> — <reason>`", text, rel)
                for section in sections:
                    self.assertRegex(text, rf"(?m)^## {re.escape(section)}$", (rel, section))

    def test_contract_and_final_review_keep_every_section(self):
        for rel in ("skills/api-design/templates/API-Contract.md", f"{PDD}/templates/Final-Review.md"):
            for path, text in in_trees(rel).items():
                self.assertNotIn("Left out (does not apply)", text, path)

    def test_open_deployment_questions_still_block(self):
        self.check(
            in_trees("skills/requirements-analysis/SKILL.md"),
            "A characteristic the work item cannot change gets no row",
            "Deployment topology and consistency/concurrency are material: while unanswered, they block planning.",
        )


class RemovedCodeTest(LighterDocumentsTest):
    def test_planned_removals_are_listed(self):
        self.check(
            in_trees("skills/implementation-planning/SKILL.md"),
            "**Removed code.**",
            "file, name, and line range at a named commit",
            "the number of deleted lines",
            "All new or changed code, including the lines around a removal, is still shown in full",
        )
        self.check(in_trees(f"{PDD}/execution.md"), "Removed code that `Plan.md` approves by name may be listed instead")
        self.check(commands("create-implementation-plan"), "Removed code")
        agents = {rel: read(rel) for rel in (".github/agents/planner.agent.md", ".claude/agents/planner.md")}
        self.check(agents, "`implementation-planning` Exact Code, Removed code")

    def test_execution_removes_exactly_the_list(self):
        for op in ("generate-tests", "implement-approved-plan", "refactor-code"):
            self.check(
                commands(op),
                "remove exactly the listed names",
                "the deleted-line count matches",
                "Any other deletion is a deviation",
            )
        self.check(commands("prepare-pr"), "a listed removal")


class ShortReportTest(LighterDocumentsTest):
    def test_report_points_to_the_evidence(self):
        for op in ("create-plan", "create-api-contract", "create-implementation-plan"):
            self.check(
                commands(op),
                "one line that points to",
                "what was fixed, what is open, and what the user must decide",
            )


class ReviewsStayTest(LighterDocumentsTest):
    """The user, 2026-12-26: a lighter path that cuts a review violates PDD itself."""

    def test_no_approval_is_removed(self):
        self.check(
            in_trees(f"{PDD}/milestone-types.md"),
            "Every review gate stays whatever the count",
            "RED evidence is still required before any production change.",
        )
        for op in ("generate-tests", "implement-approved-plan", "refactor-code"):
            self.check(commands(op), "If no approval is recorded, ask and stop.")


if __name__ == "__main__":
    unittest.main()
