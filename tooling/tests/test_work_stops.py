"""0.17.0 (brief F S9, S10): a plain go, a checked Next line, a missing
instruction file, and a point where work stops. Checked in both tools."""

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


class WorkStopsTestCase(unittest.TestCase):
    def check(self, texts: dict[str, str], *phrases: str) -> None:
        for rel, text in texts.items():
            for phrase in phrases:
                self.assertIn(phrase, text, (rel, phrase))


class PlainGoTest(WorkStopsTestCase):
    def test_stop_1_saves_the_digest_and_offers_go(self):
        for rel, text in commands("prepare-pr").items():
            stop1 = text.split("**Stop 2 — ")[0]
            for phrase in (
                "Save the digest in `PR-Draft.digest` next to the draft",
                "Never list the draft file or the digest file",
                "`Next: prepare-pr <work-item> go`",
            ):
                self.assertIn(phrase, stop1, (rel, phrase))

    def test_stop_2_still_refuses_a_changed_state(self):
        for rel, text in commands("prepare-pr").items():
            stop2 = text.split("**Stop 2 — ")[1]
            for phrase in (
                "Recompute the file list and the digest, draft file included.",
                "If either differs from the saved digest, or from one given with `go`, or no digest is recorded, do stop 1 again and stop.",
                "delete the draft file and the digest file",
            ):
                self.assertIn(phrase, stop2, (rel, phrase))


class NextLineTest(WorkStopsTestCase):
    def test_next_line_is_checked(self):
        self.check(
            in_trees(f"{PDD}/SKILL.md"),
            "read the next open row in `Plan.md`",
            "name only commands this plugin has",
        )


class MissingInstructionFileTest(WorkStopsTestCase):
    def test_first_command_says_so(self):
        self.check(
            commands("capture-requirements"),
            "has no Command Routing section",
            "`setup-claude-instructions`",
            "`setup-copilot-instructions`",
            "It does not block.",
        )


class PointToStopTest(WorkStopsTestCase):
    def test_core_rule(self):
        self.check(
            in_trees(f"{PDD}/SKILL.md"),
            "## When Work Stops",
            "finished when its approved criteria are met",
            "Not part of this work",
            "Only a High one is put to the user as a question",
            "proposes no other new work",
        )

    def test_reviews_list_older_problems(self):
        self.check(in_trees("skills/code-review/SKILL.md"), "Not part of this work", "caused by the change")
        for op in ("prepare-pr", "review-code", "review-production-readiness"):
            self.check(commands(op), "`prompt-driven-development` When Work Stops")
        self.check(in_trees(f"{PDD}/final-review.md"), "Not part of this work", "`Next: none — work item closed`")
        self.check(in_trees(f"{PDD}/templates/Final-Review.md"), "## Not Part of This Work")

    def test_final_review_of_a_fix_covers_the_fix(self):
        self.check(
            in_trees(f"{PDD}/milestone-types.md"),
            "covers the fix and what it affects",
            "does not search the rest of the project again",
        )


if __name__ == "__main__":
    unittest.main()
