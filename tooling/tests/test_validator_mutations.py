"""Mutation-style tests for the repository validator.

Unlike test_pdd_controls.py (which asserts properties of the real repo
directly), these tests prove the *validator itself* detects a broken
repository: each test copies the real repo into a temporary directory,
deliberately breaks one thing, and asserts that
`validate_repository(mutated_root)` reports it. A test that only checked
"does the real repo have property X" would pass even if the validator
function that's supposed to check X had a bug, or wasn't wired into
`validate_repository` at all — these tests call the actual top-level API
that CI and the CLI both use, so they can't pass for that reason.
"""

import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "tooling" / "scripts" / "validate_repository.py"

_spec = importlib.util.spec_from_file_location("validate_repository", SCRIPT_PATH)
validate_repository_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_repository_module)
validate_repository = validate_repository_module.validate_repository


def _ignore_git(_dir: str, names: list[str]) -> set[str]:
    return {".git"} & set(names)


class ValidatorMutationTestCase(unittest.TestCase):
    """Base class: gives each test its own throwaway copy of the real repo."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        shutil.copytree(ROOT, self.repo, ignore=_ignore_git)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def errors(self) -> list[str]:
        return validate_repository(self.repo)

    def assert_error_containing(self, substring: str) -> None:
        errors = self.errors()
        self.assertTrue(
            any(substring in e for e in errors),
            f"expected an error containing {substring!r}, got: {errors}",
        )


class HappyPathTest(ValidatorMutationTestCase):
    def test_unmodified_repository_has_zero_errors(self):
        self.assertEqual(self.errors(), [])


class AgentAndCommandParityTest(ValidatorMutationTestCase):
    def _append(self, rel: str, text: str) -> None:
        path = self.repo / rel
        path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")

    def test_altered_claude_agent_body_fails(self):
        self._append(".claude/agents/test-engineer.md", "\n- mutated rule\n")
        self.assert_error_containing(".claude/agents/test-engineer.md has diverged from")

    def test_altered_copilot_agent_body_fails(self):
        self._append(".github/agents/implementation-engineer.agent.md", "\n- mutated rule\n")
        self.assert_error_containing(".claude/agents/implementation-engineer.md has diverged from")

    def test_changed_agent_description_fails(self):
        path = self.repo / ".claude/agents/planner.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"^description: .*$", "description: mutated", text, count=1, flags=re.MULTILINE), encoding="utf-8")
        self.assert_error_containing(".claude/agents/planner.md: description differs")

    def test_missing_claude_agent_fails(self):
        (self.repo / ".claude/agents/code-reviewer.md").unlink()
        self.assert_error_containing("missing agent 'code-reviewer'")

    def test_altered_claude_command_body_fails(self):
        self._append(".claude/commands/generate-tests.md", "\nmutated rule\n")
        self.assert_error_containing(".claude/commands/generate-tests.md has diverged from")

    def test_altered_copilot_prompt_body_fails(self):
        self._append(".github/prompts/create-plan.prompt.md", "\nmutated rule\n")
        self.assert_error_containing(".claude/commands/create-plan.md has diverged from")

    def test_claude_command_without_copilot_prompt_fails(self):
        (self.repo / ".claude/commands/extra-command.md").write_text(
            '---\ndescription: "extra"\n---\n\nextra\n', encoding="utf-8"
        )
        self.assert_error_containing("extra-command.md: no counterpart command")

    def test_missing_plugin_files_rule_fails(self):
        # Commands must not read plugin files from another version (0.15.1, C23).
        for rel in (".github/prompts/review-requirements.prompt.md", ".claude/commands/review-requirements.md"):
            path = self.repo / rel
            text = path.read_text(encoding="utf-8")
            start = text.index("Plugin files:")
            end = text.index("\n\n", start) + 2
            path.write_text(text[:start] + text[end:], encoding="utf-8")
        self.assert_error_containing("review-requirements.prompt.md: missing the plugin-files rule")

    def test_claude_command_without_plugin_root_variable_diverges(self):
        path = self.repo / ".claude/commands/setup-claude-instructions.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn("`${CLAUDE_PLUGIN_ROOT}/skills/", text)
        path.write_text(text.replace("`${CLAUDE_PLUGIN_ROOT}/skills/", "`skills/"), encoding="utf-8")
        self.assert_error_containing(".claude/commands/setup-claude-instructions.md has diverged from")

    def test_second_role_paragraph_is_not_allowed(self):
        # Only one leading role sentence is platform-specific; a second
        # "Act as" paragraph is behavioral drift.
        path = self.repo / ".claude/commands/refactor-code.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(
            text.replace("Act as a refactoring engineer.\n\n", "Act as a refactoring engineer.\n\nAct as a reviewer.\n\n", 1),
            encoding="utf-8",
        )
        self.assert_error_containing(".claude/commands/refactor-code.md has diverged from")


class FreshContextCommandTest(ValidatorMutationTestCase):
    def _edit(self, rel: str, old: str, new: str) -> None:
        path = self.repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_missing_fork_fails(self):
        self._edit(".claude/commands/generate-tests.md", "context: fork\n", "")
        self.assert_error_containing("generate-tests.md: fresh-context command must set 'context: fork'")

    def test_wrong_claude_agent_fails(self):
        self._edit(
            ".claude/commands/review-code.md",
            "agent: production-engineering-standards:code-reviewer",
            "agent: production-engineering-standards:planner",
        )
        self.assert_error_containing(
            "review-code.md: fresh-context command must set 'agent: production-engineering-standards:code-reviewer'"
        )

    def test_bare_claude_agent_fails(self):
        # A bare agent name runs the fork as general-purpose (0.15.1, C24).
        self._edit(".claude/commands/create-plan.md", "agent: production-engineering-standards:planner", "agent: planner")
        self.assert_error_containing(
            "create-plan.md: fresh-context command must set 'agent: production-engineering-standards:planner'"
        )

    def test_renamed_plugin_fails(self):
        self._edit(
            ".claude/.claude-plugin/plugin.json",
            '"name": "production-engineering-standards"',
            '"name": "renamed-plugin"',
        )
        self.assert_error_containing("plugin.json: name must be 'production-engineering-standards'")

    def test_inline_command_may_not_fork(self):
        self._edit(".claude/commands/capture-requirements.md", "\n---\n", "\ncontext: fork\n---\n")
        self.assert_error_containing("capture-requirements.md: only fresh-context commands may set")

    def test_copilot_delegation_paragraph_is_drift(self):
        # Copilot runs fresh-context commands inline (0.15.0, C19); a
        # delegation paragraph the Claude command lacks is behavioral drift.
        self._edit(
            ".github/prompts/implement-approved-plan.prompt.md",
            "\n---\n",
            "\n---\nRun this command in the `implementation-engineer` custom agent as a subagent.\n\n",
        )
        self.assert_error_containing(".claude/commands/implement-approved-plan.md has diverged from")

    def test_wrong_copilot_agent_binding_fails(self):
        self._edit(".github/prompts/refactor-code.prompt.md", 'agent: "refactoring-engineer"', 'agent: "planner"')
        self.assert_error_containing("refactor-code.prompt.md: agent binding must be 'refactoring-engineer'")

class CopilotMarketplaceTest(ValidatorMutationTestCase):
    MARKET = ".github/plugin/marketplace.json"

    def _rewrite(self, rel: str, change) -> None:
        import json

        path = self.repo / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def test_wrong_source_fails(self):
        self._rewrite(self.MARKET, lambda d: d["plugins"][0].update(source="./.github/plugin"))
        self.assert_error_containing("marketplace.json: plugin source is './.github/plugin', expected '.'")

    def test_plugin_name_mismatch_fails(self):
        self._rewrite(self.MARKET, lambda d: d["plugins"][0].update(name="pes"))
        self.assert_error_containing("marketplace.json: plugin name 'pes' differs from .github/plugin/plugin.json")

    def test_marketplace_name_mismatch_fails(self):
        self._rewrite(self.MARKET, lambda d: d.update(name="other-marketplace"))
        self.assert_error_containing("marketplace name 'other-marketplace' differs from .claude-plugin/marketplace.json")

    def test_partial_version_bump_fails(self):
        self._rewrite(self.MARKET, lambda d: d["metadata"].update(version="9.9.9"))
        self.assert_error_containing("plugin versions differ:")

    def test_claude_manifest_version_drift_fails(self):
        self._rewrite(".claude/.claude-plugin/plugin.json", lambda d: d.update(version="0.0.1"))
        self.assert_error_containing("plugin versions differ:")

    def test_missing_component_directory_fails(self):
        self._rewrite(".github/plugin/plugin.json", lambda d: d.update(skills=".github/skillz/"))
        self.assert_error_containing("plugin.json: 'skills' must name an existing repository directory")


class MissingEnvironmentStructureTest(ValidatorMutationTestCase):
    def test_deleting_claude_skills_tree_fails(self):
        shutil.rmtree(self.repo / ".claude/skills")
        self.assert_error_containing("missing required skill mirror tree: .claude/skills")

    def test_missing_mirror_tree_does_not_silently_skip_validation(self):
        # The old implementation returned early (zero errors) if any mirror
        # tree was absent, instead of failing — deleting a whole environment
        # must be at least as loud as deleting one file inside it.
        shutil.rmtree(self.repo / ".claude/skills")
        self.assertGreater(len(self.errors()), 0)


class SkillSynchronizationTest(ValidatorMutationTestCase):
    def test_deleting_a_mirrored_skill_fails(self):
        shutil.rmtree(self.repo / ".claude/skills/code-review")
        self.assert_error_containing(
            "missing file present in .github/skills/code-review/SKILL.md"
        )

    def test_extra_obsolete_claude_only_skill_fails(self):
        extra = self.repo / ".claude/skills/obsolete-skill"
        extra.mkdir()
        (extra / "SKILL.md").write_text(
            "---\nname: obsolete-skill\ndescription: stale\n---\n", encoding="utf-8"
        )
        self.assert_error_containing("unexpected extra file")

    def test_altered_mirrored_skill_content_fails(self):
        path = self.repo / ".claude/skills/code-review/SKILL.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nmutated\n", encoding="utf-8")
        self.assert_error_containing("has diverged from")

    def test_happy_path_has_no_sync_errors_as_control(self):
        # Sanity control for the three tests above: confirm the unmutated
        # skill tree really does start with zero sync errors, so those
        # failures are caused by the mutation and not pre-existing drift.
        errors = self.errors()
        sync_errors = [e for e in errors if "code-review" in e]
        self.assertEqual(sync_errors, [])


class SingleClaudeTreeTest(ValidatorMutationTestCase):
    def test_reintroducing_packaged_plugin_copy_fails(self):
        shutil.copytree(self.repo / ".claude", self.repo / "plugin")
        self.assert_error_containing("plugin/ must not exist")

    def test_marketplace_pointing_away_from_claude_fails(self):
        path = self.repo / ".claude-plugin/marketplace.json"
        path.write_text(
            path.read_text(encoding="utf-8").replace('"./.claude"', '"./plugin"'),
            encoding="utf-8",
        )
        self.assert_error_containing("expected './.claude'")

    def test_deleting_plugin_manifest_fails(self):
        (self.repo / ".claude/.claude-plugin/plugin.json").unlink()
        self.assert_error_containing("missing plugin manifest")


class CommandCoverageTest(ValidatorMutationTestCase):
    def test_deleting_claude_implement_approved_plan_command_fails(self):
        (self.repo / ".claude/commands/implement-approved-plan.md").unlink()
        self.assert_error_containing(
            "missing required PDD command 'implement-approved-plan'"
        )

    def test_deleting_claude_create_plan_command_fails(self):
        # A second, different command than implement-approved-plan, to prove
        # command coverage is generic per-operation rather than hard-coded
        # to one filename.
        (self.repo / ".claude/commands/create-plan.md").unlink()
        self.assert_error_containing("missing required PDD command 'create-plan'")

    def test_deleting_github_generate_tests_prompt_fails(self):
        (self.repo / ".github/prompts/generate-tests.prompt.md").unlink()
        self.assert_error_containing("missing required PDD command 'generate-tests'")


class NoBypassControlBlockTest(ValidatorMutationTestCase):
    @staticmethod
    def _strip_block(text: str) -> str:
        return re.sub(
            r"<!-- PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL:START -->"
            r".*?"
            r"<!-- PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL:END -->\n?",
            "",
            text,
            flags=re.DOTALL,
        )

    def test_removing_block_from_copilot_instructions_fails(self):
        path = self.repo / ".github/copilot-instructions.md"
        path.write_text(self._strip_block(path.read_text(encoding="utf-8")), encoding="utf-8")
        self.assert_error_containing(
            "missing or malformed PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL block"
        )

    def test_removing_block_from_claude_md_fails(self):
        path = self.repo / "CLAUDE.md"
        path.write_text(self._strip_block(path.read_text(encoding="utf-8")), encoding="utf-8")
        self.assert_error_containing(
            "missing or malformed PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL block"
        )

    def test_altering_block_content_fails(self):
        # The mutated wording still contains every old loose keyword
        # ("code change", "Implementation Plan", "free-form") but reverses
        # the actual rule — proving canonical-block comparison catches what
        # keyword matching would have missed.
        path = self.repo / ".github/copilot-instructions.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace(
            "Every code change must be traceable to a human-approved, "
            "milestone-specific Implementation Plan",
            "Most code changes should ideally reference an Implementation "
            "Plan where a free-form request makes that convenient",
        )
        path.write_text(text, encoding="utf-8")
        self.assert_error_containing(
            "PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL block content diverges"
        )

    def test_malformed_marker_fails(self):
        path = self.repo / "CLAUDE.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace(
            "<!-- PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL:END -->", ""
        )
        path.write_text(text, encoding="utf-8")
        self.assert_error_containing(
            "missing or malformed PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL block"
        )


class ValidatorWiringRegressionTest(ValidatorMutationTestCase):
    def test_top_level_validator_catches_oracle_skill_breakage(self):
        # Regression guard for wiring, not logic: if validate_oracle_skill
        # were ever removed from the VALIDATORS list in validate_repository,
        # this is the only test that would notice, because it goes through
        # validate_repository() — the same top-level function CI calls —
        # rather than calling validate_oracle_skill directly.
        (
            self.repo
            / ".github/skills/oracle-to-postgres-modernization/references/assessment.md"
        ).unlink()
        self.assert_error_containing(
            "oracle-to-postgres skill missing: references/assessment.md"
        )


class CliEntryPointTest(ValidatorMutationTestCase):
    # These run the actual script file inside the mutated copy as a
    # subprocess, proving the CLI path (main() -> REPO_ROOT from __file__)
    # is the same code, not a parallel implementation, as what
    # validate_repository() above is tested through.

    def _run_cli(self) -> subprocess.CompletedProcess:
        script = self.repo / "tooling" / "scripts" / "validate_repository.py"
        return subprocess.run(
            [sys.executable, str(script)],
            capture_output=True,
            text=True,
        )

    def test_cli_passes_on_unmodified_repository(self):
        result = self._run_cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Repository validation PASSED", result.stdout)

    def test_cli_fails_and_exits_nonzero_on_broken_repository(self):
        shutil.rmtree(self.repo / ".claude/skills")
        result = self._run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Repository validation FAILED", result.stdout)
        self.assertIn("missing required skill mirror tree: .claude/skills", result.stdout)


if __name__ == "__main__":
    unittest.main()


class ReviewRuleIdTest(ValidatorMutationTestCase):
    """0.16.0, brief D: rule IDs are unique and the role agents apply code-quality."""

    def _replace(self, rel: str, old: str, new: str) -> None:
        path = self.repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, rel)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_duplicate_rule_id_fails(self):
        self._replace(".github/skills/observability/SKILL.md", "| LG2 |", "| SZ1 |")
        self.assert_error_containing("rule SZ1: defined more than once")

    def test_stack_rule_missing_from_one_stack_fails(self):
        self._replace(".github/skills/python-fastapi/SKILL.md", "| LY2 |", "| LY9 |")
        self.assert_error_containing("rule LY2: must be defined once in each of")

    def test_missing_code_quality_skill_fails(self):
        (self.repo / ".github/skills/code-quality/SKILL.md").unlink()
        self.assert_error_containing("code-quality/SKILL.md: missing")

    def test_agent_without_code_quality_fails(self):
        self._replace(".github/agents/code-reviewer.agent.md", "Apply `code-review` and `code-quality`, plus only", "Apply `code-review` plus only")
        self.assert_error_containing("code-reviewer.agent.md: must apply `code-quality`")


class PluginHooksTest(ValidatorMutationTestCase):
    """0.16.0 step 5: the plan scope guard hook is wired and its script exists."""

    def _replace(self, rel: str, old: str, new: str) -> None:
        path = self.repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, rel)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_missing_hook_script_fails(self):
        (self.repo / ".claude/hooks/plan_scope_guard.py").unlink()
        self.assert_error_containing("hook script plan_scope_guard.py does not exist")

    def test_matcher_without_write_fails(self):
        self._replace(".claude/hooks/hooks.json", "Edit|Write|MultiEdit", "Edit|MultiEdit")
        self.assert_error_containing("plan scope guard matcher misses ['Write']")

    def test_copilot_manifest_without_hooks_fails(self):
        self._replace(".github/plugin/plugin.json", '"hooks"', '"hook"')
        self.assert_error_containing("'hooks' must name .github/hooks/hooks.json")

    def test_copilot_matcher_without_patch_fails(self):
        self._replace(".github/hooks/hooks.json", "create|edit|apply_patch", "create|edit")
        self.assert_error_containing("matcher misses ['apply_patch']")

    def test_different_guard_copies_fail(self):
        self._replace(".github/hooks/plan_scope_guard.py", "return 2", "return 0")
        self.assert_error_containing("must exist and be identical")

    def test_routing_to_missing_command_fails(self):
        self._replace(
            ".github/skills/prompt-driven-development/templates/application-claude-instructions.md",
            "`review-architecture`",
            "`review-everything`",
        )
        self.assert_error_containing("Command Routing names `review-everything`")

    def test_routing_without_final_reviews_fails(self):
        self._replace(
            ".claude/skills/prompt-driven-development/templates/application-copilot-instructions.md",
            "`docs/.ai/*/Final-Review.md`",
            "`docs/.ai/*/Review.md`",
        )
        self.assert_error_containing("Command Routing must list Final Reviews")

    def test_missing_attempts_rule_fails(self):
        self._replace(
            ".claude/skills/prompt-driven-development/SKILL.md",
            "At most 3 attempts in all",
            "Several attempts",
        )
        self.assert_error_containing("missing real-verification rule 'At most 3 attempts in all'")

    def test_heavy_dry_run_rule_removed_fails(self):
        self._replace(
            ".github/skills/implementation-planning/SKILL.md",
            "Never during planning: build a container image",
            "During planning: build a container image",
        )
        self.assert_error_containing("missing real-verification rule 'Never during planning")

    def test_missing_plan_rule_14_fails(self):
        self._replace(
            ".github/skills/prompt-driven-development/plan-rules.md",
            "14. **Verification per milestone.**",
            "14. **Verification.**",
        )
        self.assert_error_containing("missing real-verification rule '14. **Verification per milestone.**'")

    def test_copilot_prepare_pr_without_the_approved_draft_fails(self):
        self._replace(
            ".github/prompts/prepare-pr.prompt.md",
            "commit with the draft's commit message, word for word",
            "commit with a new message",
        )
        self.assert_error_containing(".github/prompts/prepare-pr.prompt.md: missing run-defect rule")

    def test_cleanup_limit_removed_fails(self):
        self._replace(
            ".claude/skills/implementation-planning/SKILL.md",
            "Never delete a file or folder this run did not create",
            "Delete temporary files",
        )
        self.assert_error_containing("missing run-defect rule 'Never delete a file or folder")

    def test_saved_digest_removed_from_one_tool_fails(self):
        self._replace(
            ".github/prompts/prepare-pr.prompt.md",
            "Save the digest in `PR-Draft.digest` next to the draft",
            "Report the digest",
        )
        self.assert_error_containing(".github/prompts/prepare-pr.prompt.md: missing lighter-work rule")

    def test_grouping_without_its_review_limit_fails(self):
        self._replace(
            ".claude/skills/prompt-driven-development/milestone-types.md",
            "Grouping never merges RED and GREEN and removes no approval",
            "Grouping may merge approvals",
        )
        self.assert_error_containing("missing lighter-work rule 'Grouping never merges RED and GREEN")

    def test_point_to_stop_removed_fails(self):
        self._replace(
            ".claude/skills/prompt-driven-development/SKILL.md",
            "## When Work Stops",
            "## Follow-Up Work",
        )
        self.assert_error_containing("missing lighter-work rule '## When Work Stops'")

    def test_missing_strategy_command_in_one_tool_fails(self):
        (self.repo / ".claude/commands/create-strategy.md").unlink()
        self.assert_error_containing("missing required PDD command 'create-strategy'")

    def test_missing_strategy_part_fails(self):
        (self.repo / ".github/skills/prompt-driven-development/strategy.md").unlink()
        self.assert_error_containing("strategy.md: missing PDD skill part")

    def test_strategy_approval_rule_removed_fails(self):
        self._replace(
            ".claude/skills/prompt-driven-development/strategy.md",
            "Only the user approves it",
            "It is approved",
        )
        self.assert_error_containing("missing strategy rule 'Only the user approves it'")

    def test_forced_worktree_removal_fails(self):
        self._replace(
            ".github/skills/prompt-driven-development/strategy.md",
            "Never use `--force` and never delete a branch.",
            "Use `--force` when needed.",
        )
        self.assert_error_containing("missing strategy rule 'Never use `--force`")

    def test_documents_only_run_with_other_files_fails(self):
        self._replace(
            ".claude/commands/prepare-pr.md",
            "Any other changed file stops it",
            "Any other changed file is added",
        )
        self.assert_error_containing(".claude/commands/prepare-pr.md: missing strategy rule")

    def test_missing_pdd_part_fails(self):
        (self.repo / ".github/skills/prompt-driven-development/plan-rules.md").unlink()
        self.assert_error_containing("plan-rules.md: missing PDD skill part")

    def test_section_in_two_pdd_files_fails(self):
        path = self.repo / ".github/skills/prompt-driven-development/final-review.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n## Plan Progress\n", encoding="utf-8")
        self.assert_error_containing("section '## Plan Progress' is in both")

    def test_command_without_its_pdd_part_fails(self):
        self._replace(".claude/commands/implement-approved-plan.md", "with its `execution.md`, ", "")
        self.assert_error_containing("must apply prompt-driven-development execution.md")

    def test_prepare_pr_without_fork_fails(self):
        self._replace(".claude/commands/prepare-pr.md", "context: fork\n", "")
        self.assert_error_containing("prepare-pr")
