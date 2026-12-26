"""0.16.4 (brief I): nine defects from the Voice-Narration run. Every rule is
checked in the Copilot and the Claude Code files."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREES = [".github", ".claude"]
PDD = "skills/prompt-driven-development"
TEMPLATES = [f"{PDD}/templates/application-{tool}-instructions.md" for tool in ("claude", "copilot")]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def commands(op: str) -> dict[str, str]:
    paths = [f".github/prompts/{op}.prompt.md", f".claude/commands/{op}.md"]
    return {rel: read(rel) for rel in paths}


class RunDefectsTest(unittest.TestCase):
    def assert_phrases(self, texts: dict[str, str], phrases: list[str]) -> None:
        for rel, text in texts.items():
            for phrase in phrases:
                self.assertIn(phrase, text, (rel, phrase))

    def in_both_trees(self, rel: str) -> dict[str, str]:
        return {f"{tree}/{rel}": read(f"{tree}/{rel}") for tree in TREES}


class PreparePrTest(RunDefectsTest):
    def stops(self) -> list[tuple[str, str, str]]:
        result = []
        for rel, text in commands("prepare-pr").items():
            stop1, stop2 = text.split("**Stop 2 — ")
            result.append((rel, stop1.split("**Stop 1 — ")[1], stop2))
        return result

    def test_stop_1_saves_and_shows_the_draft(self):
        for rel, stop1, _ in self.stops():
            self.assert_phrases({rel: stop1}, [
                "`docs/.ai/<work-item>/PR-Draft.md` (branch mode: `docs/.ai/PR-Draft.md`)",
                "show the title, commit message, and body in full in the report",
                "Never list the draft file",
                "over the listed files that exist and the draft file",
                "the user says what to change and stop 1 runs again",
            ])

    def test_stop_2_publishes_the_draft_word_for_word(self):
        for rel, _, stop2 in self.stops():
            self.assert_phrases({rel: stop2}, [
                "commit with the draft's commit message, word for word",
                "with the draft's title and body, word for word",
                "Stop 2 never drafts or reviews again",
                "A missing draft file counts as a difference.",
                "delete the draft file",
            ])
            self.assertNotIn("drafted again", stop2, rel)

    def test_no_observation_is_only_considered(self):
        for rel, stop1, _ in self.stops():
            self.assertIn("either a finding or dropped with its reason, never only \"considered\"", stop1, rel)

    def test_checks_are_reported_as_they_are(self):
        for rel, _, stop2 in self.stops():
            self.assert_phrases({rel: stop2}, [
                "passed, failed, running, or `not started yet — look again`",
                "only when the repository has no CI configuration",
                "Never poll.",
            ])

    def test_shared_pull_request(self):
        for rel, stop1, stop2 in self.stops():
            self.assertIn("a separate branch (recommended), or share it (`prepare-pr <work-item> share PR <number>`)", stop1, rel)
            self.assertIn("keeps the other work item's section and findings unchanged", stop1, rel)
            self.assertIn("each pushes its own commits", stop2, rel)

    def test_reviewer_agents_may_write_the_draft(self):
        agents = [".github/agents/code-reviewer.agent.md", ".claude/agents/code-reviewer.md"]
        self.assert_phrases({rel: read(rel) for rel in agents}, ["`prepare-pr` stop 1 writes its draft file, and stop 2 deletes it."])


class PlanningAndCleanupTest(RunDefectsTest):
    def test_cleanup_removes_only_what_the_run_created(self):
        self.assert_phrases(self.in_both_trees("skills/implementation-planning/SKILL.md"), [
            "Create one new, uniquely named folder in a temporary location",
            "delete only that folder afterward",
            "Never delete a file or folder this run did not create, even in a temporary location; list it instead.",
        ])
        self.assert_phrases(self.in_both_trees(f"{PDD}/execution.md"), [
            "Cleanup removes only what this run created",
        ])

    def test_guard_check(self):
        self.assert_phrases(self.in_both_trees("skills/implementation-planning/SKILL.md"), [
            "**Guard check.**",
            "remove only that condition from the scratch copy and confirm that the test fails",
            "no probes beyond the RED fail-and-pass proof and the guard check",
            "list it in the plan as not done",
        ])


class PairedPlanTest(RunDefectsTest):
    def test_templates_name_the_paired_plan(self):
        for template in TEMPLATES:
            texts = self.in_both_trees(template)
            self.assert_phrases(texts, [
                "The one exception is a paired plan (`Decomposition: one pair, one plan`)",
                "RED is still executed and recorded before GREEN",
                "A fix work item with the fewest milestones: a RED and GREEN pair in one plan when behavior changes, otherwise one OTHER milestone",
            ])
            for rel, text in texts.items():
                self.assertNotIn("never RED and GREEN together", text, rel)
                self.assertNotIn("one-milestone work item", text, rel)

    def test_readme_overview_names_the_paired_plan(self):
        line = next(x for x in read("README.md").splitlines() if x.startswith("The repository preserves the controlled"))
        self.assertIn("a small change may use one paired plan for RED and GREEN", line)

    def test_docs_name_the_paired_plan(self):
        for rel in ["README.md", "docs/getting-started.md"]:
            text = read(rel)
            self.assertIn("The one exception is a paired plan (`Decomposition: one pair, one plan`)", text, rel)
            self.assertNotIn("never RED and GREEN together", text, rel)
            self.assertNotIn("never one Implementation Plan covering more than one milestone", text, rel)


class ManualCheckTest(RunDefectsTest):
    def test_command_records_the_result(self):
        self.assert_phrases(commands("implement-approved-plan"), [
            "`implement-approved-plan <work-item> <milestone> result: \"…\"`",
            "It applies no code.",
            "confirm that the files still equal the approved plan's exact code",
            "who ran the check and when",
            "For any milestone type, if a named input or a manual check",
        ])

    def test_skill_and_routing_name_the_command(self):
        self.assert_phrases(self.in_both_trees(f"{PDD}/execution.md"), [
            "implement-approved-plan <work-item> <milestone> result: \"…\"",
            "Nobody edits the status lines by hand",
        ])
        for template in TEMPLATES:
            self.assert_phrases(self.in_both_trees(template), [
                "`implement-approved-plan <work-item> <milestone> result: \"…\"`",
            ])


class ScopeNoticeTest(RunDefectsTest):
    def test_fix_work_items_define_the_notice(self):
        self.assert_phrases(self.in_both_trees(f"{PDD}/milestone-types.md"), [
            "**Out-of-scope notice.**",
            "`Outside the scope of <work item>`",
            "whether that work item can finish without it",
            "requirements, Plan, one Implementation Plan, the `prepare-pr` go, and the Final Review decision",
            "adds no approval of its own",
        ])

    def test_commands_give_the_notice(self):
        for op in ["capture-requirements", "prepare-pr", "review-code"]:
            self.assert_phrases(commands(op), ["out-of-scope notice (`prompt-driven-development` Fix Work Items)"])
        self.assert_phrases(commands("capture-requirements"), ["before the first question"])


if __name__ == "__main__":
    unittest.main()
