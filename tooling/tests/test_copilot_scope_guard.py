"""0.17.0 (brief F S11): Copilot blocks an edit outside the active
Implementation Plan's Files in Scope, with the same guard as Claude Code."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARDS = [ROOT / ".github/hooks/plan_scope_guard.py", ROOT / ".claude/hooks/plan_scope_guard.py"]
HOOKS = ROOT / ".github/hooks/hooks.json"
PLAN = """# Implementation Plan

## Files in Scope

- `src/app.py`
- `src/café.py`

## Human Review

Approved by Avi on 2026-12-27.
"""


def patch(*headers: str) -> str:
    return "*** Begin Patch\n" + "".join(f"*** {h}\n@@\n-a\n+*** Add File: src/quoted.py\n" for h in headers) + "*** End Patch\n"


class CopilotGuardTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve() / "my app"
        (self.repo / ".git").mkdir(parents=True)
        self.plan = self.repo / "docs/.ai/orders/001_Implementation_Plan_GREEN.md"
        self.plan.parent.mkdir(parents=True)
        self.plan.write_text(PLAN, encoding="utf-8")

    def payload(self, tool: str, args) -> bytes:
        body = {"sessionId": "s", "cwd": str(self.repo), "toolName": tool, "toolArgs": args}
        return json.dumps(body, ensure_ascii=False).encode("utf-8")

    def run_guard(self, guard: Path, data: bytes) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(guard)], input=data, capture_output=True, check=False)

    def assert_blocked(self, result, name: str) -> None:
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual(answer["permissionDecision"], "deny")
        self.assertIn(f"{name} is not in the Files in Scope", answer["permissionDecisionReason"])

    def assert_no_decision(self, result) -> None:
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), b"")


class GuardAnswersCopilotTest(CopilotGuardTestCase):
    def test_edit_and_create(self):
        for guard in GUARDS:
            for tool in ("edit", "create"):
                blocked = self.run_guard(guard, self.payload(tool, {"path": str(self.repo / "src/other.py")}))
                self.assert_blocked(blocked, "src/other.py")
                for rel in ("src/app.py", "src/café.py", "docs/.ai/orders/Plan.md"):
                    self.assert_no_decision(self.run_guard(guard, self.payload(tool, {"path": str(self.repo / rel)})))

    def test_arguments_as_json_text(self):
        args = json.dumps({"path": "src/other.py"})
        self.assert_blocked(self.run_guard(GUARDS[0], self.payload("edit", args)), "src/other.py")

    def test_every_file_of_a_patch_is_checked(self):
        allowed = patch("Update File: src/app.py")
        self.assert_no_decision(self.run_guard(GUARDS[0], self.payload("apply_patch", allowed)))
        for header in ("Add File: src/x.py", "Update File: src/x.py", "Delete File: src/x.py", "Move to: src/x.py"):
            text = patch("Update File: src/app.py", header)
            for args in (text, {"input": text}):
                self.assert_blocked(self.run_guard(GUARDS[0], self.payload("apply_patch", args)), "src/x.py")

    def test_no_active_plan_allows(self):
        self.plan.write_text(PLAN.replace("Approved by Avi on 2026-12-27.", "Awaiting human review."), encoding="utf-8")
        self.assert_no_decision(self.run_guard(GUARDS[0], self.payload("edit", {"path": "src/other.py"})))

    def test_an_error_warns_and_allows(self):
        broken = json.dumps({"toolName": "edit", "cwd": 5, "toolArgs": {"path": "src/other.py"}}).encode()
        result = self.run_guard(GUARDS[0], broken)
        self.assert_no_decision(result)
        self.assertIn(b"the edit is allowed", result.stderr)
        claude = json.dumps({"tool_name": "Edit", "cwd": 5, "tool_input": {"file_path": "src/other.py"}}).encode()
        result = self.run_guard(GUARDS[1], claude)
        self.assertEqual(result.returncode, 1)  # Claude Code shows a warning and allows; only 2 blocks
        self.assertIn(b"the edit is allowed", result.stderr)

    def test_claude_code_reads_non_ascii_paths(self):
        body = {"tool_name": "Edit", "cwd": str(self.repo), "tool_input": {"file_path": str(self.repo / "src/café.py")}}
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.assertEqual(self.run_guard(GUARDS[1], data).returncode, 0)


class HookCommandTest(CopilotGuardTestCase):
    """Runs the exact command Copilot runs on this operating system."""

    def run_hook(self, data: bytes, plugin_root: Path | None, cwd: Path, path: str | None = None):
        hook = json.loads(HOOKS.read_text(encoding="utf-8"))["hooks"]["preToolUse"][0]
        env = {k: v for k, v in os.environ.items() if k != "PLUGIN_ROOT"}
        if plugin_root:
            env["PLUGIN_ROOT"] = str(plugin_root)
        if os.name == "nt":
            argv = [shutil.which("powershell"), "-NoProfile", "-NonInteractive", "-Command", hook["powershell"]]
        else:
            argv = [shutil.which("bash"), "-c", hook["bash"]]
        if path is not None:
            env = {k: v for k, v in env.items() if k.upper() != "PATH"} | {"PATH": path}
        return subprocess.run(argv, input=data, capture_output=True, cwd=cwd, env=env, check=False)

    def test_plugin_install(self):
        blocked = self.payload("create", {"path": str(self.repo / "src/other.py")})
        self.assert_blocked(self.run_hook(blocked, ROOT, self.repo), "src/other.py")
        allowed = self.payload("create", {"path": str(self.repo / "src/café.py")})
        self.assert_no_decision(self.run_hook(allowed, ROOT, self.repo))

    def test_project_folder_install(self):
        shutil.copytree(ROOT / ".github/hooks", self.repo / ".github/hooks")
        blocked = self.payload("edit", {"path": "src/other.py"})
        self.assert_blocked(self.run_hook(blocked, None, self.repo), "src/other.py")

    def test_missing_python_or_script_warns_and_allows(self):
        data = self.payload("edit", {"path": "src/other.py"})
        for result in (self.run_hook(data, ROOT, self.repo, path=str(self.repo)), self.run_hook(data, self.repo, self.repo)):
            self.assert_no_decision(result)
            self.assertIn(b"the edit is allowed", result.stderr)


class WiringTest(unittest.TestCase):
    def test_manifest_names_the_hook_file(self):
        manifest = json.loads((ROOT / ".github/plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["hooks"], ".github/hooks/hooks.json")

    def test_matcher_covers_every_edit_tool(self):
        hook = json.loads(HOOKS.read_text(encoding="utf-8"))["hooks"]["preToolUse"][0]
        self.assertEqual(set(hook["matcher"].split("|")), {"create", "edit", "apply_patch"})

    def test_one_guard_in_two_places(self):
        self.assertEqual(GUARDS[0].read_bytes(), GUARDS[1].read_bytes())

    def test_docs_state_what_is_and_is_not_blocked(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("Copilot has no hook", readme)
        self.assertIn("one hook in each tool", readme)
        self.assertIn("does not see edits made through shell commands", readme)
        self.assertIn(".github/hooks/", (ROOT / "docs/getting-started.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
