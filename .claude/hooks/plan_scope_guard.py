"""Claude Code and Copilot pre-tool hook: keep file edits inside the active Implementation Plan.

The active plan is inferred from the repository: the one Implementation Plan
under docs/.ai/<work-item>/ whose Human Review status records approval and not
yet full execution. When exactly one such plan exists, an edit of a repository
file outside its Files in Scope is blocked. Files under docs/.ai/ and files outside the repository
are always allowed. When no plan, several plans, or no file list is found, the
hook allows the edit: it never guesses. An unexpected error warns and allows.

The two tools differ in payload and answer:
- Claude Code: `tool_input` names one file; exit code 2 blocks, 1 only warns.
- Copilot: `toolArgs` names one file, or is a patch that names several; a JSON
  decision blocks. Any other exit code than 0 would block every edit there.

This file is identical in .github/hooks/ and .claude/hooks/.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PLAN_GLOB = "docs/.ai/*/*Implementation_Plan*.md"
BACKTICK_PATH = re.compile(r"`([^`\s]+)`")
PATCH_FILE = re.compile(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+?)[ \t\r]*$", re.MULTILINE)


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def is_active(plan_text: str) -> bool:
    status = _strip_comments(_section(plan_text, "Human Review")).lower()
    if "not yet executed" in status:
        return "approved" in status
    return "approved by" in status and "executed" not in status


def files_in_scope(plan_text: str) -> set[str]:
    section = _strip_comments(_section(plan_text, "Files in Scope"))
    paths: set[str] = set()
    for line in section.splitlines():
        if not line.lstrip().startswith(("-", "*", "|")):
            continue
        for token in BACKTICK_PATH.findall(line):
            if "/" in token or "." in token:
                token = token.replace("\\", "/")
                paths.add(token[2:] if token.startswith("./") else token)
    return paths


def repository_root(start: Path) -> Path | None:
    for candidate in [start, *start.parents]:
        if (candidate / ".git").exists():
            return candidate
    return None


def edited_files(payload: dict) -> list[str]:
    if "toolName" not in payload:
        tool_input = payload.get("tool_input") or {}
        target = tool_input.get("file_path") or tool_input.get("notebook_path")
        return [target] if target else []
    args = payload.get("toolArgs") or {}
    if isinstance(args, str) and args.lstrip().startswith("{"):
        args = json.loads(args)
    if payload["toolName"] == "apply_patch":
        return PATCH_FILE.findall(args if isinstance(args, str) else str(args.get("input") or ""))
    return [args["path"]] if args.get("path") else []


def repository_path(target: str, cwd: Path, root: Path) -> str | None:
    """The path inside the repository, or None when the plan does not govern the file."""
    try:
        rel = (cwd / target).resolve().relative_to(root).as_posix()
    except ValueError:
        return None
    return None if rel.startswith("docs/.ai/") else rel


def decide(payload: dict) -> tuple[bool, str]:
    cwd = Path(payload.get("cwd") or ".").resolve()
    root = repository_root(cwd)
    if root is None:
        return True, ""
    files = [rel for rel in (repository_path(f, cwd, root) for f in edited_files(payload)) if rel]
    if not files:
        return True, ""

    active = [p for p in sorted(root.glob(PLAN_GLOB)) if is_active(p.read_text(encoding="utf-8", errors="replace"))]
    if len(active) != 1:
        return True, ""
    plan = active[0]
    scope = files_in_scope(plan.read_text(encoding="utf-8", errors="replace"))
    if not scope:
        return True, ""
    folders = tuple(entry for entry in scope if entry.endswith("/"))
    outside = [rel for rel in files if rel not in scope and not rel.startswith(folders)]
    if not outside:
        return True, ""
    plan_rel = plan.relative_to(root).as_posix()
    return False, (
        f"Blocked by production-engineering-standards: {', '.join(outside)} is not in the Files in Scope of "
        f"{plan_rel}, the one approved Implementation Plan not yet executed. "
        "Do not edit it. Stop and tell the user; a change outside the plan needs an amended "
        "or new Implementation Plan approved by the user."
    )


def main() -> int:
    copilot = False
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        copilot = "toolName" in payload
        allowed, reason = decide(payload)
    except Exception as error:  # a defect here must never stop all editing
        print(f"production-engineering-standards: the plan scope guard failed ({error!r}); the edit is allowed.", file=sys.stderr)
        return 0 if copilot else 1
    if allowed:
        return 0
    if copilot:
        print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": reason}))
        return 0
    print(reason, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
