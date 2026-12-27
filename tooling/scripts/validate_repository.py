from __future__ import annotations

from pathlib import Path
import json
import re

# The repo root when this script is run directly (CLI entry point only —
# every validation function below takes its root explicitly so the same
# logic can run against a temporary/mutated copy in tests).
REPO_ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Canonical control block for the "no code change without an approved
# Implementation Plan" rule. This is the single source of truth: every
# persistent instruction file that must enforce this rule carries a
# <!-- PDD-CONTROL:NO-CODE-CHANGE-WITHOUT-APPROVAL:START/END --> block whose
# normalized content must match this exactly. Loose keyword matching can
# pass even if a file says the opposite of the rule; comparing against one
# canonical block cannot.
# ---------------------------------------------------------------------------

NO_CODE_CHANGE_CONTROL_ID = "NO-CODE-CHANGE-WITHOUT-APPROVAL"

CANONICAL_NO_CODE_CHANGE_BLOCK = (
    "Every code change must be traceable to a human-approved, "
    "milestone-specific Implementation Plan — this applies regardless of "
    "which command, prompt, or free-form request produced the change. "
    "Do not modify production source, tests, configuration, "
    "dependencies, schemas, migrations, scripts, or other executable "
    "repository artifacts from a free-form request, review finding, "
    "failing test, or inferred fix alone.\n"
    "If no approved Implementation Plan authorizes the requested "
    "change, do not implement it; route the work through the "
    "appropriate PDD planning and human-review boundary first.\n"
    "The size and detail of an Implementation Plan should be "
    "proportional to the change — small changes may use a very small "
    "Implementation Plan, but they do not bypass human approval. This "
    "applies to all code changes, not only behavior-changing ones.\n"
    "Documentation-only changes clearly outside executable/code "
    "artifacts may follow the project's normal documentation workflow; "
    "do not invent exceptions to the above for source, tests, "
    "configuration, dependencies, or other executable artifacts."
)

NO_CODE_CHANGE_REQUIRED_FILES = [
    ".github/copilot-instructions.md",
    "CLAUDE.md",
    ".github/skills/prompt-driven-development/templates/application-copilot-instructions.md",
    ".github/skills/prompt-driven-development/templates/application-claude-instructions.md",
]

# ---------------------------------------------------------------------------
# Skill/command environments. Every skill under .github/skills must exist,
# byte-identical, under the .claude mirror. Populate this only if a specific
# relative path is deliberately allowed to differ or be environment-only —
# do not weaken the comparison itself to work around an unreviewed drift.
# ---------------------------------------------------------------------------

SKILL_MIRROR_ENVIRONMENTS = [".github/skills", ".claude/skills"]
SKILL_SYNC_ALLOWED_DIVERGENCES: set[str] = set()

REQUIRED_PDD_OPERATIONS = [
    "create-strategy",
    "capture-requirements",
    "create-plan",
    "create-api-contract",
    "create-implementation-plan",
    "generate-tests",
    "implement-approved-plan",
    "refactor-code",
    "review-code",
    "prepare-pr",
]

COMMAND_ENVIRONMENTS = {
    ".github/prompts": "{name}.prompt.md",
    ".claude/commands": "{name}.md",
}


def validate_required_structure(root: Path, errors: list[str]) -> None:
    required = [
        ".github/agents",
        ".github/skills",
        ".github/prompts",
        ".github/instructions",
        ".github/workflows",
        "tooling/tests",
        "docs",
    ]
    for rel in required:
        if not (root / rel).exists():
            errors.append(f"missing required path: {rel}")


def validate_no_legacy_top_level_taxonomy(root: Path, errors: list[str]) -> None:
    for name in ["standards", "playbooks", "stacks", "contracts", "templates", "agents"]:
        if (root / name).exists():
            errors.append(f"legacy top-level taxonomy is not allowed: {name}")


def validate_skills(root: Path, errors: list[str]) -> None:
    skill_root = root / ".github/skills"
    if not skill_root.is_dir():
        return

    names = set()
    valid_name = re.compile(r"^[a-z0-9-]{1,64}$")

    for directory in sorted(p for p in skill_root.iterdir() if p.is_dir()):
        skill_file = directory / "SKILL.md"
        if not skill_file.exists():
            errors.append(f"{directory.relative_to(root)}: missing SKILL.md")
            continue

        text = skill_file.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not match:
            errors.append(f"{skill_file.relative_to(root)}: missing YAML frontmatter")
            continue

        front = match.group(1)
        name_match = re.search(r"^name:\s*(.+)$", front, re.MULTILINE)
        desc_match = re.search(r"^description:\s*(.+)$", front, re.MULTILINE)

        if not name_match or not desc_match:
            errors.append(f"{skill_file.relative_to(root)}: name and description are required")
            continue

        name = name_match.group(1).strip().strip('"')
        description = desc_match.group(1).strip().strip('"')

        if not valid_name.fullmatch(name):
            errors.append(f"{skill_file.relative_to(root)}: invalid skill name")
        if len(description) > 1024:
            errors.append(f"{skill_file.relative_to(root)}: description exceeds 1024 characters")
        if name != directory.name:
            errors.append(f"{skill_file.relative_to(root)}: skill name must match directory")
        if name in names:
            errors.append(f"duplicate skill name: {name}")

        names.add(name)


def _relative_file_set(base: Path) -> dict[str, Path]:
    return {
        p.relative_to(base).as_posix(): p
        for p in base.rglob("*")
        if p.is_file()
    }


def validate_skill_sync(root: Path, errors: list[str]) -> None:
    # Skills are translated verbatim across tool formats (unlike agents/
    # prompts, which legitimately differ in frontmatter and opening
    # structure), so every file under .github/skills must exist, with
    # identical content, under every mirror. Every required environment is
    # checked explicitly below — none of them are allowed to be silently
    # skipped just because a whole tree is missing; a missing tree is itself
    # reported as an error.
    env_paths = {name: root / name for name in SKILL_MIRROR_ENVIRONMENTS}
    missing_envs = [name for name, path in env_paths.items() if not path.is_dir()]
    for name in missing_envs:
        errors.append(f"missing required skill mirror tree: {name}")

    if missing_envs:
        # Can't meaningfully diff file sets against a tree that doesn't
        # exist — the absence itself is already reported above.
        return

    canonical_root = env_paths[".github/skills"]
    canonical_files = _relative_file_set(canonical_root)

    for mirror_name in (".claude/skills",):
        mirror_root = env_paths[mirror_name]
        mirror_files = _relative_file_set(mirror_root)

        canonical_rels = set(canonical_files) - SKILL_SYNC_ALLOWED_DIVERGENCES
        mirror_rels = set(mirror_files) - SKILL_SYNC_ALLOWED_DIVERGENCES

        for rel in sorted(canonical_rels - mirror_rels):
            errors.append(
                f"{mirror_name}/{rel}: missing file present in .github/skills/{rel}"
            )

        for rel in sorted(mirror_rels - canonical_rels):
            errors.append(
                f"{mirror_name}/{rel}: unexpected extra file with no counterpart "
                f"in .github/skills — remove it or add it to "
                "SKILL_SYNC_ALLOWED_DIVERGENCES if it is intentionally "
                "environment-specific"
            )

        for rel in sorted(canonical_rels & mirror_rels):
            canonical_text = canonical_files[rel].read_text(encoding="utf-8")
            mirror_text = mirror_files[rel].read_text(encoding="utf-8")
            if canonical_text != mirror_text:
                errors.append(
                    f"{mirror_name}/{rel} has diverged from "
                    f".github/skills/{rel} — skills must stay "
                    "behaviorally identical across .github and .claude"
                )


def validate_pdd_commands_across_environments(root: Path, errors: list[str]) -> None:
    # A deleted .claude command must fail validation just as
    # loudly as a deleted .github prompt — this does not require
    # byte-identical files (environment-specific frontmatter/opening
    # structure legitimately differ), only that the operation exists
    # somewhere in each required environment.
    for env_rel, pattern in COMMAND_ENVIRONMENTS.items():
        env_root = root / env_rel
        if not env_root.is_dir():
            errors.append(f"missing required command directory: {env_rel}")
            continue

        for operation in REQUIRED_PDD_OPERATIONS:
            filename = pattern.format(name=operation)
            if not (env_root / filename).is_file():
                errors.append(
                    f"{env_rel}: missing required PDD command '{operation}' "
                    f"(expected {filename})"
                )


# ---------------------------------------------------------------------------
# Agents and commands/prompts carry platform-specific frontmatter, but their
# behavior must not drift between Copilot (.github, canonical) and Claude
# Code (.claude). The only allowed body differences are listed here.
# ---------------------------------------------------------------------------

AGENT_ENVIRONMENTS = (".github/agents", ".claude/agents")
COMMAND_PARITY_ENVIRONMENTS = (".github/prompts", ".claude/commands")

# Claude commands may open with one role sentence, which Copilot expresses
# through the prompt's `agent:` binding instead.
CLAUDE_COMMAND_ROLE_LINE = re.compile(r"\AAct as [^\n]*\.\n\n")

# Plugin files resolve from the running plugin, never from a cached older
# version (C23). Every Copilot prompt states the rule below; its Claude
# command names the root through `${CLAUDE_PLUGIN_ROOT}`, which Claude Code
# expands in plugin commands (inline and forked) and leaves literal in
# drop-in use. Skill paths are rebased onto that root. These substitutions
# are the only allowed wording differences besides the role line.
PLUGIN_NAME = "production-engineering-standards"
COPILOT_PLUGIN_ROOT_PHRASE = f"the installed {PLUGIN_NAME} plugin running this command"
CLAUDE_PLUGIN_ROOT_PHRASE = (
    f"`${{CLAUDE_PLUGIN_ROOT}}`, {COPILOT_PLUGIN_ROOT_PHRASE} "
    "(in drop-in use, where that variable appears unexpanded, this project's `.claude/` folder)"
)
PLUGIN_FILES_RULE = (
    f"Plugin files: read this plugin's skills and templates only from {COPILOT_PLUGIN_ROOT_PHRASE}; "
    "never search plugin caches or read files from another installed version."
)
COPILOT_TO_CLAUDE_SUBSTITUTIONS = (
    ("`.github/skills/", "`${CLAUDE_PLUGIN_ROOT}/skills/"),
    (COPILOT_PLUGIN_ROOT_PHRASE, CLAUDE_PLUGIN_ROOT_PHRASE),
)

# Commands that work from artifacts run in a fresh context with their role
# agent in Claude Code through `context: fork` (`prompt-driven-development`
# Fresh Context). Copilot runs them inline, bound to the same role agent:
# Copilot CLI subagents cannot yet write files with these agents' tool lists.
# Claude Code registers plugin agents as `<plugin>:<agent>` and runs a fork
# whose bare agent name does not resolve as `general-purpose` (C24), so the
# Claude command binds the namespaced name; the Copilot prompt keeps the
# bare name.
FRESH_CONTEXT_COMMANDS = {
    "create-plan": "planner",
    "create-api-contract": "planner",
    "create-implementation-plan": "planner",
    "generate-tests": "test-engineer",
    "implement-approved-plan": "implementation-engineer",
    "refactor-code": "refactoring-engineer",
    "review-code": "code-reviewer",
    "review-production-readiness": "production-readiness-reviewer",
    "review-architecture": "architecture-reviewer",
    "prepare-pr": "code-reviewer",
}


def _split_frontmatter(text: str) -> tuple[str, str] | None:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None
    return match.group(1), text[match.end():].lstrip("\n")


def _frontmatter_field(frontmatter: str, field: str) -> str | None:
    match = re.search(rf"^{field}:\s*(.*)$", frontmatter, re.MULTILINE)
    return match.group(1).strip() if match else None


def _paired_files(
    root: Path,
    errors: list[str],
    environments: tuple[str, str],
    suffixes: tuple[str, str],
    kind: str,
) -> list[tuple[Path, Path]]:
    canonical_env, mirror_env = environments
    canonical_root, mirror_root = root / canonical_env, root / mirror_env
    if not canonical_root.is_dir() or not mirror_root.is_dir():
        # Missing trees are reported by the structure validators.
        return []

    canonical = {
        p.name.removesuffix(suffixes[0]): p for p in canonical_root.glob(f"*{suffixes[0]}")
    }
    mirror = {
        p.name.removesuffix(suffixes[1]): p for p in mirror_root.glob(f"*{suffixes[1]}")
    }
    for name in sorted(canonical.keys() - mirror.keys()):
        errors.append(f"{mirror_env}: missing {kind} '{name}' present in {canonical_env}")
    for name in sorted(mirror.keys() - canonical.keys()):
        errors.append(f"{mirror_env}/{name}{suffixes[1]}: no counterpart {kind} in {canonical_env}")
    return [(canonical[name], mirror[name]) for name in sorted(canonical.keys() & mirror.keys())]


def _check_pair(
    root: Path,
    errors: list[str],
    canonical: Path,
    mirror: Path,
    normalize_canonical,
    normalize_mirror,
) -> None:
    canonical_parts = _split_frontmatter(canonical.read_text(encoding="utf-8"))
    mirror_parts = _split_frontmatter(mirror.read_text(encoding="utf-8"))
    for path, parts in ((canonical, canonical_parts), (mirror, mirror_parts)):
        if parts is None:
            errors.append(f"{path.relative_to(root).as_posix()}: missing YAML frontmatter")
    if canonical_parts is None or mirror_parts is None:
        return

    if _frontmatter_field(canonical_parts[0], "description") != _frontmatter_field(
        mirror_parts[0], "description"
    ):
        errors.append(
            f"{mirror.relative_to(root).as_posix()}: description differs from "
            f"{canonical.relative_to(root).as_posix()}"
        )

    if normalize_canonical(canonical_parts[1]) != normalize_mirror(mirror_parts[1]):
        errors.append(
            f"{mirror.relative_to(root).as_posix()} has diverged from "
            f"{canonical.relative_to(root).as_posix()} — bodies must stay behaviorally "
            "identical across .github and .claude"
        )


def validate_agent_body_sync(root: Path, errors: list[str]) -> None:
    # Agent bodies are identical; only frontmatter (tools syntax) differs.
    for canonical, mirror in _paired_files(
        root, errors, AGENT_ENVIRONMENTS, (".agent.md", ".md"), "agent"
    ):
        _check_pair(root, errors, canonical, mirror, str.rstrip, str.rstrip)


def validate_command_prompt_parity(root: Path, errors: list[str]) -> None:
    # A Claude command is its Copilot prompt's body, optionally preceded by
    # one role sentence, with the plugin root named through
    # `${CLAUDE_PLUGIN_ROOT}` (COPILOT_TO_CLAUDE_SUBSTITUTIONS).
    def normalize_copilot(body: str) -> str:
        for copilot_text, claude_text in COPILOT_TO_CLAUDE_SUBSTITUTIONS:
            body = body.replace(copilot_text, claude_text)
        return body.rstrip()

    def normalize_claude(body: str) -> str:
        return CLAUDE_COMMAND_ROLE_LINE.sub("", body, count=1).rstrip()

    for canonical, mirror in _paired_files(
        root, errors, COMMAND_PARITY_ENVIRONMENTS, (".prompt.md", ".md"), "command"
    ):
        _check_pair(root, errors, canonical, mirror, normalize_copilot, normalize_claude)
        if PLUGIN_FILES_RULE not in canonical.read_text(encoding="utf-8"):
            errors.append(
                f"{canonical.relative_to(root).as_posix()}: missing the plugin-files rule "
                f"'{PLUGIN_FILES_RULE}'"
            )


def validate_fresh_context_commands(root: Path, errors: list[str]) -> None:
    # Fresh-context commands fork in Claude Code to their role agent and bind
    # the same agent in Copilot; every other Claude command runs inline.
    manifest = root / PLUGIN_ROOT / ".claude-plugin/plugin.json"
    if manifest.is_file():
        try:
            name = json.loads(manifest.read_text(encoding="utf-8")).get("name")
        except json.JSONDecodeError:
            name = None  # reported by the manifest validators
        if name is not None and name != PLUGIN_NAME:
            errors.append(
                f"{PLUGIN_ROOT}/.claude-plugin/plugin.json: name must be '{PLUGIN_NAME}', "
                "the namespace fresh-context commands bind their agents under"
            )
    for path in sorted((root / ".claude/commands").glob("*.md")):
        name = path.name.removesuffix(".md")
        parts = _split_frontmatter(path.read_text(encoding="utf-8"))
        if parts is None:
            continue  # reported by the parity validator
        rel = path.relative_to(root).as_posix()
        fields = {f: _frontmatter_field(parts[0], f) for f in ("context", "agent", "background")}
        agent = FRESH_CONTEXT_COMMANDS.get(name)
        if agent is None:
            if any(fields.values()):
                errors.append(f"{rel}: only fresh-context commands may set context, agent, or background")
            continue
        expected = {"context": "fork", "agent": f"{PLUGIN_NAME}:{agent}", "background": "false"}
        for field, value in expected.items():
            if fields[field] != value:
                errors.append(f"{rel}: fresh-context command must set '{field}: {value}'")
        if not (root / ".claude/agents" / f"{agent}.md").is_file():
            errors.append(f"{rel}: agent '{agent}' has no .claude/agents/{agent}.md")

    for path in sorted((root / ".github/prompts").glob("*.prompt.md")):
        name = path.name.removesuffix(".prompt.md")
        parts = _split_frontmatter(path.read_text(encoding="utf-8"))
        if parts is None:
            continue
        rel = path.relative_to(root).as_posix()
        agent = FRESH_CONTEXT_COMMANDS.get(name)
        if agent is None:
            continue
        binding = (_frontmatter_field(parts[0], "agent") or "").strip('"')
        if binding != agent:
            errors.append(f"{rel}: agent binding must be '{agent}'")


# ---------------------------------------------------------------------------
# .claude/ is both the drop-in project configuration and the installable
# plugin. The marketplace must point at it, and no second packaged copy may
# exist, so there is only one Claude Code tree to maintain.
# ---------------------------------------------------------------------------

PLUGIN_ROOT = ".claude"


def validate_single_claude_tree(root: Path, errors: list[str]) -> None:
    manifest = root / PLUGIN_ROOT / ".claude-plugin/plugin.json"
    if not manifest.is_file():
        errors.append(f"missing plugin manifest: {PLUGIN_ROOT}/.claude-plugin/plugin.json")

    if (root / "plugin").exists():
        errors.append(
            "plugin/ must not exist — .claude/ is the plugin root; "
            "do not reintroduce a duplicated packaged copy"
        )

    marketplace = root / ".claude-plugin/marketplace.json"
    if not marketplace.is_file():
        errors.append("missing marketplace manifest: .claude-plugin/marketplace.json")
        return

    try:
        entries = json.loads(marketplace.read_text(encoding="utf-8")).get("plugins", [])
    except json.JSONDecodeError as exc:
        errors.append(f".claude-plugin/marketplace.json is not valid JSON: {exc}")
        return

    for entry in entries:
        source = entry.get("source")
        if source != f"./{PLUGIN_ROOT}":
            errors.append(
                f".claude-plugin/marketplace.json: plugin '{entry.get('name')}' "
                f"source is {source!r}, expected './{PLUGIN_ROOT}'"
            )


# ---------------------------------------------------------------------------
# Copilot loads the plugin from the repository root through its own
# marketplace. Both marketplaces publish one plugin under one name, and every
# manifest carries the same version, so a release bump cannot be partial.
# ---------------------------------------------------------------------------

COPILOT_MARKETPLACE = ".github/plugin/marketplace.json"
COPILOT_PLUGIN_MANIFEST = ".github/plugin/plugin.json"
CLAUDE_MARKETPLACE = ".claude-plugin/marketplace.json"
CLAUDE_PLUGIN_MANIFEST = f"{PLUGIN_ROOT}/.claude-plugin/plugin.json"


def _load_json(root: Path, rel: str, errors: list[str]) -> dict | None:
    path = root / rel
    if not path.is_file():
        errors.append(f"missing manifest: {rel}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{rel} is not valid JSON: {exc}")
        return None
    if not isinstance(data, dict):
        errors.append(f"{rel}: top level must be a JSON object")
        return None
    return data


def validate_copilot_marketplace(root: Path, errors: list[str]) -> None:
    market = _load_json(root, COPILOT_MARKETPLACE, errors)
    plugin = _load_json(root, COPILOT_PLUGIN_MANIFEST, errors)
    claude_market = _load_json(root, CLAUDE_MARKETPLACE, errors)
    claude_plugin = _load_json(root, CLAUDE_PLUGIN_MANIFEST, errors)
    if market is None or plugin is None:
        return

    if claude_market is not None and market.get("name") != claude_market.get("name"):
        errors.append(
            f"{COPILOT_MARKETPLACE}: marketplace name {market.get('name')!r} differs from "
            f"{CLAUDE_MARKETPLACE} name {claude_market.get('name')!r}"
        )

    entries = market.get("plugins", [])
    if len(entries) != 1:
        errors.append(f"{COPILOT_MARKETPLACE}: expected exactly one plugin entry, found {len(entries)}")
        return
    entry = entries[0]
    if entry.get("name") != plugin.get("name"):
        errors.append(
            f"{COPILOT_MARKETPLACE}: plugin name {entry.get('name')!r} differs from "
            f"{COPILOT_PLUGIN_MANIFEST} name {plugin.get('name')!r}"
        )
    if entry.get("source") != ".":
        errors.append(
            f"{COPILOT_MARKETPLACE}: plugin source is {entry.get('source')!r}, expected '.' "
            f"(the repository root, where {COPILOT_PLUGIN_MANIFEST} is found)"
        )

    for key in ("agents", "skills", "commands"):
        target = plugin.get(key)
        if not target or ".." in target or not (root / target).is_dir():
            errors.append(f"{COPILOT_PLUGIN_MANIFEST}: '{key}' must name an existing repository directory, got {target!r}")

    versions = {
        f"{COPILOT_MARKETPLACE} metadata.version": (market.get("metadata") or {}).get("version"),
        f"{COPILOT_MARKETPLACE} plugins[0].version": entry.get("version"),
        f"{COPILOT_PLUGIN_MANIFEST} version": plugin.get("version"),
    }
    if claude_plugin is not None:
        versions[f"{CLAUDE_PLUGIN_MANIFEST} version"] = claude_plugin.get("version")
    if len(set(versions.values())) != 1:
        listed = ", ".join(f"{where} = {value!r}" for where, value in versions.items())
        errors.append(f"plugin versions differ: {listed}")


def validate_agent_and_prompt_names(root: Path, errors: list[str]) -> None:
    agent_root = root / ".github/agents"
    prompt_root = root / ".github/prompts"

    if agent_root.is_dir():
        for path in agent_root.glob("*"):
            if path.is_file() and not path.name.endswith(".agent.md"):
                errors.append(f"invalid agent filename: {path.relative_to(root)}")

    if prompt_root.is_dir():
        for path in prompt_root.glob("*"):
            if path.is_file() and not path.name.endswith(".prompt.md"):
                errors.append(f"invalid prompt filename: {path.relative_to(root)}")


def validate_prompt_agent_bindings(root: Path, errors: list[str]) -> None:
    agent_root = root / ".github/agents"
    prompt_root = root / ".github/prompts"

    if not agent_root.is_dir() or not prompt_root.is_dir():
        return

    agents = {
        p.name.removesuffix(".agent.md").removesuffix(".md")
        for p in agent_root.glob("*.md")
    }
    built_in = {"ask", "agent", "plan", "edit"}

    for path in prompt_root.glob("*.prompt.md"):
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not match:
            errors.append(f"{path.relative_to(root)}: missing YAML frontmatter")
            continue

        agent_match = re.search(
            r'^agent:\s*"?([^"\n]+)"?$',
            match.group(1),
            re.MULTILINE,
        )
        if agent_match:
            agent = agent_match.group(1).strip()
            if agent not in built_in and agent not in agents:
                errors.append(f"{path.relative_to(root)}: unknown agent binding: {agent}")


def validate_markdown_links(root: Path, errors: list[str]) -> None:
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

    for path in root.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for target in link_re.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue

            target_path = target.split("#", 1)[0]
            if not target_path:
                continue

            resolved = (path.parent / target_path).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{path.relative_to(root)}: link escapes repository: {target}")
                continue

            if not resolved.exists():
                errors.append(f"{path.relative_to(root)}: broken relative link: {target}")


def validate_portability(root: Path, errors: list[str]) -> None:
    # Placeholder paths such as C:\Users\<name>\... and /Users/<name>/...
    # are valid documentation examples. Concrete machine-specific paths are not.
    windows_abs = re.compile(r"\b[A-Za-z]:\\")
    unix_user_abs = re.compile(r"/(?:Users|home)/[^/\s]+")

    for path in root.rglob("*.md"):
        text = path.read_text(encoding="utf-8")

        for line_number, line in enumerate(text.splitlines(), start=1):
            # Allow documented placeholders such as <name>, <user>, or <project>.
            if re.search(r"<[^>]+>", line):
                continue

            if windows_abs.search(line) or unix_user_abs.search(line):
                errors.append(
                    f"{path.relative_to(root)}:{line_number}: "
                    "contains machine-specific absolute path"
                )


def validate_oracle_skill(root: Path, errors: list[str]) -> None:
    base = root / ".github/skills/oracle-to-postgres-modernization"
    required = [
        "SKILL.md",
        "references/assessment.md",
        "references/schema-and-sql-mapping.md",
        "references/spring-boot-migration.md",
        "references/verification-and-cutover.md",
    ]

    for rel in required:
        if not (base / rel).exists():
            errors.append(f"oracle-to-postgres skill missing: {rel}")

    if not (root / ".github/prompts/migrate-oracle-to-postgres.prompt.md").exists():
        errors.append("missing explicit Oracle-to-PostgreSQL migration prompt")


def _normalize_control_block(text: str) -> str:
    lines = []
    for line in text.strip("\n").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("- "):
            stripped = stripped[2:].strip()
        lines.append(stripped)
    return "\n".join(lines)


def _extract_control_block(text: str, control_id: str) -> str | None:
    start_marker = f"<!-- PDD-CONTROL:{control_id}:START -->"
    end_marker = f"<!-- PDD-CONTROL:{control_id}:END -->"
    start_idx = text.find(start_marker)
    end_idx = text.find(end_marker)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        return None
    return text[start_idx + len(start_marker):end_idx]


def validate_no_code_change_bypass(root: Path, errors: list[str]) -> None:
    # The global authorization boundary ("no code change without an approved
    # Implementation Plan") must survive in every persistent instruction
    # file, independent of which command a user happens to invoke — this is
    # what closes the free-form-prompt bypass a real incident exploited.
    # Compared as a canonical block, not loose keywords: keyword presence
    # can pass even if a file asserts the opposite of the rule.
    canonical_normalized = _normalize_control_block(CANONICAL_NO_CODE_CHANGE_BLOCK)

    for rel in NO_CODE_CHANGE_REQUIRED_FILES:
        path = root / rel
        if not path.is_file():
            errors.append(f"missing required persistent instruction file: {rel}")
            continue

        text = path.read_text(encoding="utf-8")
        block = _extract_control_block(text, NO_CODE_CHANGE_CONTROL_ID)
        if block is None:
            errors.append(
                f"{rel}: missing or malformed "
                f"PDD-CONTROL:{NO_CODE_CHANGE_CONTROL_ID} block"
            )
            continue

        if _normalize_control_block(block) != canonical_normalized:
            errors.append(
                f"{rel}: PDD-CONTROL:{NO_CODE_CHANGE_CONTROL_ID} block "
                "content diverges from the canonical rule"
            )


def validate_pdd_contract(root: Path, errors: list[str]) -> None:
    required_prompts = [f"{op}.prompt.md" for op in REQUIRED_PDD_OPERATIONS]

    prompt_root = root / ".github/prompts"
    for name in required_prompts:
        if not (prompt_root / name).is_file():
            errors.append(f"missing required PDD prompt: {name}")

    required_templates = [
        ".github/skills/prompt-driven-development/templates/Strategy.md",
        ".github/skills/prompt-driven-development/templates/Plan.md",
        ".github/skills/prompt-driven-development/templates/Final-Review.md",
        ".github/skills/prompt-driven-development/templates/application-copilot-instructions.md",
        ".github/skills/prompt-driven-development/templates/application-claude-instructions.md",
        ".github/skills/api-design/templates/API-Contract.md",
    ]
    for rel in required_templates:
        if not (root / rel).is_file():
            errors.append(f"missing required PDD template: {rel}")

    pdd_skill = root / ".github/skills/prompt-driven-development/SKILL.md"
    if pdd_skill.is_file():
        # Normalize spacing around "/" so "API / External Contract" and
        # "API/External Contract" both satisfy the same required-token check.
        whole = "\n".join(
            p.read_text(encoding="utf-8")
            for p in [pdd_skill, *(pdd_skill.parent / part for part in PDD_PARTS)]
            if p.is_file()
        )
        text = re.sub(r"\s*/\s*", "/", whole)
        for token in [
            "Requirements",
            "Plan",
            "Human Review",
            "API/External Contract",
            "RED",
            "GREEN",
            "REFACTOR",
            "Artifact Authority",
            "separate authorization boundaries",
        ]:
            if token not in text:
                errors.append(f"{pdd_skill.relative_to(root)}: missing PDD control: {token}")

    requirements_skill = root / ".github/skills/requirements-analysis/SKILL.md"
    if requirements_skill.is_file():
        text = requirements_skill.read_text(encoding="utf-8").lower()
        for token in ["material unresolved", "clarification", "stop", "wait"]:
            if token not in text:
                errors.append(
                    f"{requirements_skill.relative_to(root)}: "
                    f"missing clarification control: {token}"
                )


# 0.16.1 (brief F S7): the PDD skill is a core SKILL.md plus part files read on
# demand. Every part exists in the Parts table, every section heading lives in
# exactly one file, and each command names the parts it reads up front.
PDD_SKILL_DIR = ".github/skills/prompt-driven-development"
PDD_REVIEW_PARTS = {"milestone-types.md", "plan-rules.md", "execution.md", "final-review.md"}
# strategy.md is read up front only by create-strategy (0.17.0).
PDD_PARTS = ["milestone-types.md", "plan-rules.md", "execution.md", "final-review.md", "strategy.md"]
PDD_PART_LOADS = {
    "create-strategy": {"strategy.md"},
    "create-plan": {"milestone-types.md", "plan-rules.md"},
    "create-api-contract": {"plan-rules.md"},
    "create-implementation-plan": {"milestone-types.md", "execution.md"},
    "generate-tests": {"milestone-types.md", "execution.md"},
    "implement-approved-plan": {"execution.md"},
    "refactor-code": {"execution.md"},
    "prepare-pr": {"execution.md"},
    "review-code": PDD_REVIEW_PARTS,
    "review-production-readiness": PDD_REVIEW_PARTS,
}
SECTION_HEADING = re.compile(r"^#{2,3} .+$", re.MULTILINE)


def validate_pdd_skill_parts(root: Path, errors: list[str]) -> None:
    skill_dir = root / PDD_SKILL_DIR
    core_path = skill_dir / "SKILL.md"
    if not core_path.is_file():
        return
    core = core_path.read_text(encoding="utf-8")
    seen: dict[str, str] = {}
    for name in ["SKILL.md", *PDD_PARTS]:
        path = skill_dir / name
        if not path.is_file():
            errors.append(f"{PDD_SKILL_DIR}/{name}: missing PDD skill part")
            continue
        if name != "SKILL.md" and f"| `{name}` |" not in core:
            errors.append(f"{PDD_SKILL_DIR}/SKILL.md: Parts table does not list {name}")
        for heading in SECTION_HEADING.findall(path.read_text(encoding="utf-8")):
            if heading in seen:
                errors.append(f"{PDD_SKILL_DIR}: section '{heading}' is in both {seen[heading]} and {name}")
            seen[heading] = name
    for op, parts in PDD_PART_LOADS.items():
        for env_rel, pattern in COMMAND_ENVIRONMENTS.items():
            path = root / env_rel / pattern.format(name=op)
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for part in sorted(parts):
                if f"`{part}`" not in text:
                    errors.append(f"{env_rel}/{pattern.format(name=op)}: must apply prompt-driven-development {part}")


# 0.16.0 (brief D): review rule IDs are defined once, in their owning skill.
# LY1-LY3 are defined in each stack skill, in that stack's terms.
RULE_ID_ROW = re.compile(r"^\| ((?:SZ|NM|RU|CM|LG|LY|AP|RV)\d+) \|", re.MULTILINE)
RULE_ID_SHARED = {
    "LY1": {"java-spring-boot", "python-fastapi"},
    "LY2": {"java-spring-boot", "python-fastapi"},
    "LY3": {"java-spring-boot", "python-fastapi"},
}
CODE_QUALITY_AGENTS = ("planner", "implementation-engineer", "refactoring-engineer", "code-reviewer")


# Claude Code loads plugin hooks from <plugin root>/hooks/hooks.json. Every
# hook command must run a script shipped in that folder through
# ${CLAUDE_PLUGIN_ROOT}, so the hook works from any install location.
PLUGIN_HOOKS_FILE = f"{PLUGIN_ROOT}/hooks/hooks.json"
HOOK_SCRIPT_REF = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/hooks/([A-Za-z0-9_.-]+)")


def validate_plugin_hooks(root: Path, errors: list[str]) -> None:
    data = _load_json(root, PLUGIN_HOOKS_FILE, errors)
    if data is None:
        return
    events = data.get("hooks")
    if not isinstance(events, dict) or not events:
        errors.append(f"{PLUGIN_HOOKS_FILE}: missing 'hooks' object")
        return
    guarded = False
    for event, groups in events.items():
        for group in groups if isinstance(groups, list) else []:
            for hook in group.get("hooks", []):
                command = hook.get("command", "")
                scripts = HOOK_SCRIPT_REF.findall(command)
                if hook.get("type") != "command" or not scripts:
                    errors.append(
                        f"{PLUGIN_HOOKS_FILE}: {event} hook must be a command that runs "
                        "a script through ${CLAUDE_PLUGIN_ROOT}/hooks/"
                    )
                for script in scripts:
                    if not (root / PLUGIN_ROOT / "hooks" / script).is_file():
                        errors.append(f"{PLUGIN_HOOKS_FILE}: hook script {script} does not exist")
                if event == "PreToolUse" and "plan_scope_guard.py" in scripts:
                    matcher = set(group.get("matcher", "").split("|"))
                    missing = {"Edit", "Write", "MultiEdit", "NotebookEdit"} - matcher
                    if missing:
                        errors.append(
                            f"{PLUGIN_HOOKS_FILE}: plan scope guard matcher misses {sorted(missing)}"
                        )
                    guarded = True
    if not guarded:
        errors.append(f"{PLUGIN_HOOKS_FILE}: no PreToolUse hook runs plan_scope_guard.py")


# 0.17.0 (brief F S11): Copilot runs the same guard. Its hook file is named by the
# plugin manifest and also works from a project's own .github/hooks/.
COPILOT_HOOKS_FILE = ".github/hooks/hooks.json"
GUARD_COPIES = (".github/hooks/plan_scope_guard.py", f"{PLUGIN_ROOT}/hooks/plan_scope_guard.py")


def validate_copilot_hooks(root: Path, errors: list[str]) -> None:
    manifest = _load_json(root, COPILOT_PLUGIN_MANIFEST, errors)
    if manifest is not None and manifest.get("hooks") != COPILOT_HOOKS_FILE:
        errors.append(f"{COPILOT_PLUGIN_MANIFEST}: 'hooks' must name {COPILOT_HOOKS_FILE}")
    copies = [root / rel for rel in GUARD_COPIES]
    if not all(path.is_file() for path in copies) or copies[0].read_bytes() != copies[1].read_bytes():
        errors.append(f"plan scope guard: {GUARD_COPIES[0]} and {GUARD_COPIES[1]} must exist and be identical")
    data = _load_json(root, COPILOT_HOOKS_FILE, errors)
    if data is None:
        return
    entries = (data.get("hooks") or {}).get("preToolUse") or []
    guards = [e for e in entries if all(GUARD_COPIES[0] in e.get(shell, "") for shell in ("bash", "powershell"))]
    if not guards:
        errors.append(f"{COPILOT_HOOKS_FILE}: no preToolUse hook runs the plan scope guard in both bash and powershell")
    for entry in guards:
        missing = {"create", "edit", "apply_patch"} - set(entry.get("matcher", "").split("|"))
        if missing:
            errors.append(f"{COPILOT_HOOKS_FILE}: plan scope guard matcher misses {sorted(missing)}")


# The fixed Command Routing section (brief E C29) is the only text a new chat
# always loads that points requests at the commands. Every command it names
# must exist in both tools, and it must list open Final Reviews (C36).
ROUTING_TEMPLATES = [
    f"{tree}/skills/prompt-driven-development/templates/application-{tool}-instructions.md"
    for tree in (".github", ".claude")
    for tool in ("claude", "copilot")
]
ROUTING_COMMAND = re.compile(r"`([a-z][a-z-]+)(?: [^`]*)?`")


def validate_command_routing(root: Path, errors: list[str]) -> None:
    for rel in ROUTING_TEMPLATES:
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^## Command Routing\n(.*?)(?=^## )", text, re.MULTILINE | re.DOTALL)
        if not match:
            errors.append(f"{rel}: missing '## Command Routing' section")
            continue
        section = match.group(1)
        if "<!-- FIXED — preserve verbatim -->" not in section:
            errors.append(f"{rel}: Command Routing must be marked FIXED")
        if "Final-Review.md" not in section:
            errors.append(f"{rel}: Command Routing must list Final Reviews awaiting a user decision")
        for name in sorted(set(ROUTING_COMMAND.findall(section))):
            if "-" not in name or name == "production-engineering-standards":
                continue
            for env_rel, pattern in COMMAND_ENVIRONMENTS.items():
                if not (root / env_rel / pattern.format(name=name)).is_file():
                    errors.append(f"{rel}: Command Routing names `{name}`, missing from {env_rel}/")


# 0.16.2 (brief G): real-system verification, light dry runs, attempts and escalation.
REAL_VERIFICATION_TOKENS = {
    "skills/requirements-analysis/SKILL.md": ["## Real-System Verification", "## Diagnosis Before a Fix", "A fake is never invented."],
    "skills/prompt-driven-development/SKILL.md": ["## Attempts and Escalation", "At most 3 attempts in all", "**Stop and discuss**"],
    "skills/prompt-driven-development/plan-rules.md": ["14. **Verification per milestone.**"],
    "skills/prompt-driven-development/execution.md": ["### Real-System Evidence"],
    "skills/prompt-driven-development/final-review.md": ["has only double evidence, with no accepted gap"],
    "skills/prompt-driven-development/templates/requirements.md": ["## Real-System Verification", "## Diagnosis"],
    "skills/prompt-driven-development/templates/Plan.md": ["## Verification Environment"],
    "skills/implementation-planning/SKILL.md": ["Never during planning: build a container image", "Budget about 10 minutes"],
}


def validate_real_verification(root: Path, errors: list[str]) -> None:
    for tree in (".github", ".claude"):
        for rel, tokens in REAL_VERIFICATION_TOKENS.items():
            path = root / tree / rel
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for token in tokens:
                if token not in text:
                    errors.append(f"{tree}/{rel}: missing real-verification rule '{token}'")


# 0.16.4 (brief I): rules added after the Voice-Narration run, required in both tools.
RUN_DEFECT_TOKENS = {
    "command:prepare-pr": [
        "`docs/.ai/<work-item>/PR-Draft.md`",
        "commit with the draft's commit message, word for word",
        "with the draft's title and body, word for word",
        "Stop 2 never drafts or reviews again",
        "never only \"considered\"",
        "`not started yet — look again`",
        "share it (`prepare-pr <work-item> share PR <number>`)",
    ],
    "command:implement-approved-plan": ["`implement-approved-plan <work-item> <milestone> result: \"…\"`"],
    "skills/implementation-planning/SKILL.md": [
        "**Guard check.**",
        "Never delete a file or folder this run did not create",
    ],
    "skills/prompt-driven-development/execution.md": ["Cleanup removes only what this run created"],
    "skills/prompt-driven-development/milestone-types.md": ["**Out-of-scope notice.**"],
}


# 0.17.0 (brief F): lighter documents that keep every review, a plain go, and a
# point where work stops, required in both tools.
LIGHTER_WORK_TOKENS = {
    "command:prepare-pr": [
        "Save the digest in `PR-Draft.digest` next to the draft",
        "or no digest is recorded, do stop 1 again and stop",
    ],
    "command:implement-approved-plan": ["remove exactly the listed names"],
    "command:generate-tests": ["remove exactly the listed names"],
    "command:refactor-code": ["remove exactly the listed names"],
    "skills/implementation-planning/SKILL.md": ["**Removed code.**", "is still shown in full"],
    "skills/code-review/SKILL.md": ["Not part of this work"],
    "skills/prompt-driven-development/SKILL.md": [
        "## When Work Stops",
        "Only a High one is put to the user as a question",
    ],
    "skills/prompt-driven-development/milestone-types.md": [
        "**Grouped small changes.**",
        "Grouping never merges RED and GREEN and removes no approval",
    ],
    "skills/prompt-driven-development/execution.md": ["**Sections that do not apply.**"],
    "skills/prompt-driven-development/templates/requirements.md": ["<!-- Always keep: Goal; Status;"],
    "skills/prompt-driven-development/templates/Plan.md": ["<!-- Always keep: Status; Objective;"],
    "skills/prompt-driven-development/templates/Implementation-Plan.md": ["<!-- Always keep: Milestone; Milestone Type;"],
}


# 0.17.0 (brief F S1-S6): large requests as several reviewed, parallel work items.
STRATEGY_TOKENS = {
    "command:create-strategy": ["Do not approve the strategy yourself.", "`prompt-driven-development` Starting Parallel Work"],
    "command:prepare-pr": ["**Documents-only run.**", "Any other changed file stops it"],
    "command:capture-requirements": ["`requirements-analysis` Size Check"],
    "skills/requirements-analysis/SKILL.md": ["## Size Check", "more than about 15 requirements"],
    "skills/prompt-driven-development/strategy.md": [
        "Every requirement is owned by exactly one work item",
        "Only the user approves it",
        "The strategy stores no progress status.",
        "Create nothing before the user says which work items to start.",
        "Never use `--force` and never delete a branch.",
    ],
}


def validate_run_defects(root: Path, errors: list[str]) -> None:
    _require_tokens(root, errors, RUN_DEFECT_TOKENS, "run-defect")


def validate_lighter_work(root: Path, errors: list[str]) -> None:
    _require_tokens(root, errors, LIGHTER_WORK_TOKENS, "lighter-work")


def validate_strategy(root: Path, errors: list[str]) -> None:
    _require_tokens(root, errors, STRATEGY_TOKENS, "strategy")


def _require_tokens(root: Path, errors: list[str], required: dict[str, list[str]], kind: str) -> None:
    for key, tokens in required.items():
        if key.startswith("command:"):
            name = key.removeprefix("command:")
            rels = [f"{env_rel}/{pattern.format(name=name)}" for env_rel, pattern in COMMAND_ENVIRONMENTS.items()]
        else:
            rels = [f"{tree}/{key}" for tree in (".github", ".claude")]
        for rel in rels:
            path = root / rel
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for token in tokens:
                if token not in text:
                    errors.append(f"{rel}: missing {kind} rule '{token}'")


def validate_review_rule_ids(root: Path, errors: list[str]) -> None:
    skill_root = root / ".github/skills"
    if not (skill_root / "code-quality/SKILL.md").exists():
        errors.append(".github/skills/code-quality/SKILL.md: missing (brief D)")
    defined: dict[str, list[str]] = {}
    for skill_file in sorted(skill_root.glob("*/SKILL.md")):
        for rule_id in RULE_ID_ROW.findall(skill_file.read_text(encoding="utf-8")):
            defined.setdefault(rule_id, []).append(skill_file.parent.name)
    for rule_id, skills in sorted(defined.items()):
        allowed = RULE_ID_SHARED.get(rule_id)
        if allowed is not None:
            if len(skills) != len(set(skills)) or set(skills) != allowed:
                errors.append(f"rule {rule_id}: must be defined once in each of {sorted(allowed)}, found in {skills}")
        elif len(skills) > 1:
            errors.append(f"rule {rule_id}: defined more than once, in {skills}")
    for agent in CODE_QUALITY_AGENTS:
        rel = f".github/agents/{agent}.agent.md"
        path = root / rel
        if path.exists() and "`code-quality`" not in path.read_text(encoding="utf-8"):
            errors.append(f"{rel}: must apply `code-quality` (brief D)")


VALIDATORS = [
    validate_required_structure,
    validate_no_legacy_top_level_taxonomy,
    validate_skills,
    validate_skill_sync,
    validate_pdd_commands_across_environments,
    validate_agent_body_sync,
    validate_command_prompt_parity,
    validate_fresh_context_commands,
    validate_single_claude_tree,
    validate_copilot_marketplace,
    validate_agent_and_prompt_names,
    validate_prompt_agent_bindings,
    validate_markdown_links,
    validate_portability,
    validate_oracle_skill,
    validate_pdd_contract,
    validate_no_code_change_bypass,
    validate_review_rule_ids,
    validate_run_defects,
    validate_lighter_work,
    validate_strategy,
    validate_plugin_hooks,
    validate_copilot_hooks,
    validate_command_routing,
    validate_real_verification,
    validate_pdd_skill_parts,
]


def validate_repository(root: Path) -> list[str]:
    """Run every validator against `root` and return the list of error
    strings (empty if the repository at `root` satisfies the contract).
    Clean state every call — no shared/global mutable state — so this can
    run repeatedly against different (including temporary/mutated) roots
    within the same process, which is what the test suite relies on."""
    errors: list[str] = []
    for validator in VALIDATORS:
        validator(root, errors)
    return errors


def main() -> int:
    errors = validate_repository(REPO_ROOT)

    if errors:
        print("Repository validation FAILED")
        for item in errors:
            print(f"- {item}")
        return 1

    print("Repository validation PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
