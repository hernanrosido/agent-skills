#!/usr/bin/env python3
"""
Build platform-specific SKILL.md files and MCP config files from source.

Usage:
    python agent-plugins/source/build.py                                          # all platforms, all skills
    python agent-plugins/source/build.py -target claude                           # one platform, all skills
    python agent-plugins/source/build.py -target claude -skills commit-push       # one platform, one skill
    python agent-plugins/source/build.py -skills commit-push tech-spec-builder    # all platforms, two skills

Each skill under source/skills/<name>/ needs:
  SKILL.md   — body-only content, no frontmatter; use {{VAR}} for platform differences
  meta.yaml  — frontmatter and {{VAR}} values: a `common` block shared by every
               platform, plus a `platforms.<name>` entry per platform that adds or
               overrides keys (empty `{}` when it has none of its own)

    common:
      frontmatter: {name: ..., description: ...}
      variables:   {VAR: "default text"}
    platforms:
      claude:
        frontmatter: {allowed-tools: Bash}
        variables:   {VAR: "claude text"}
      copilot: {}

Every skill is built for every platform in PLATFORMS.
Any other file in the skill folder (scripts/, reference/, examples/, ...) is copied
verbatim to every platform, without variable substitution.

source/mcp.yaml holds the bundled MCP servers with the same common/platforms shape,
and every server is built into every platform's MCP config file (see MCP_PLATFORMS).
Platforms with no keys of their own (claude, cursor) can be omitted; copilot needs
`type` and `tools`, opencode needs `type` and `enabled`:

    servers:
      markitdown:
        common:     {command: uvx, args: [...]}
        platforms:
          copilot:  {type: stdio, tools: ["*"]}
          opencode: {type: local, enabled: true}

MCP files are rebuilt on every run, including runs filtered with -skills.

Requires: pip install pyyaml
"""

import argparse
import json
import re
import shutil
import sys
import yaml
from pathlib import Path

PLUGINS_ROOT = Path(__file__).parent.parent  # agent-plugins/
REPO_ROOT = PLUGINS_ROOT.parent
SOURCE_DIR = Path(__file__).parent / "skills"

PLATFORMS = {
    "claude":   PLUGINS_ROOT / "claude/agent-skills/skills",
    "copilot":  PLUGINS_ROOT / "copilot/agent-skills/skills",
    "cursor":   PLUGINS_ROOT / "cursor/agent-skills/skills",
    "opencode": PLUGINS_ROOT / "opencode/agent-skills/skills",
}

MCP_SOURCE = Path(__file__).parent / "mcp.yaml"

# Each platform's MCP config file: where it goes, the key that holds the servers,
# fixed top-level fields written before it, whether `command` + `args` are joined
# into a single `command` array (OpenCode), and the keys every server must have
# for that platform once `common` and `platforms.<name>` are merged. Every server
# is built for every platform; a platform with no keys of its own can be omitted
# from mcp.yaml, but one with required keys must set them.
MCP_PLATFORMS = {
    "claude":   {"path": PLUGINS_ROOT / "claude/agent-skills/.mcp.json",      "root": "mcpServers"},
    "copilot":  {"path": PLUGINS_ROOT / "copilot/agent-skills/.mcp.json",     "root": "mcpServers",
                 "required": ("type", "tools")},
    "cursor":   {"path": PLUGINS_ROOT / "cursor/agent-skills/mcp.json",       "root": "mcpServers"},
    "opencode": {"path": PLUGINS_ROOT / "opencode/agent-skills/opencode.json", "root": "mcp",
                 "header": {"$schema": "https://opencode.ai/config.json"},
                 "command_array": True,
                 "required": ("type", "enabled")},
}
MCP_KEYS = {"servers"}
MCP_SERVER_KEYS = {"common", "platforms"}
# Written first, in this order; any other key follows in source order
MCP_KEY_ORDER = ("type", "command", "args")

VAR_PATTERN = re.compile(r"\{\{(\w+)\}\}")

# Agent Skills name rule enforced by OpenCode: lowercase alphanumerics with single
# hyphen separators, 1-64 chars, and it must match the skill's directory name
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# Keys allowed in meta.yaml, at the top level and inside `common` / `platforms.<name>`
META_KEYS = {"common", "platforms"}
SECTION_KEYS = {"frontmatter", "variables"}

# Source-only files that are never copied to the platform directories
SOURCE_ONLY = {"SKILL.md", "meta.yaml"}
IGNORED = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

# YAML-special first characters that require quoting a scalar value
# '<' is not strictly special in YAML but we quote it to match the conventional style
# used in argument-hint values like "<pr-number>" and "[readme-path]"
_YAML_SPECIAL_FIRST = set('[{*&<')


def serialize_value(value) -> str:
    """Serialize a frontmatter value to a YAML-safe inline string."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    s = str(value)
    if s and (s[0] in _YAML_SPECIAL_FIRST or ": " in s or s.endswith(":")):
        escaped = s.replace('"', '\\"')
        return f'"{escaped}"'
    return s


def build_frontmatter(fields: dict) -> str:
    lines = ["---"]
    for key, value in fields.items():
        if isinstance(value, dict):
            # Nested string map (e.g. OpenCode `metadata`), emitted as a block mapping
            lines.append(f"{key}:")
            lines.extend(f"  {k}: {serialize_value(v)}" for k, v in value.items())
        else:
            lines.append(f"{key}: {serialize_value(value)}")
    lines.append("---")
    return "\n".join(lines)


def apply_variables(body: str, variables: dict, skill: str, platform: str) -> str:
    errors = 0

    def replace(match):
        name = match.group(1)
        if name not in variables:
            print(f"  ERROR [{skill}/{platform}]: undefined variable {{{{{name}}}}}", file=sys.stderr)
            nonlocal errors
            errors += 1
            return match.group(0)
        return variables[name]

    result = VAR_PATTERN.sub(replace, body)
    return result, errors


def validate_frontmatter(frontmatter: dict, skill: str, platform: str) -> int:
    """Check the name/description rules shared by the Agent Skills platforms."""
    errors = []
    name = str(frontmatter.get("name", ""))
    description = str(frontmatter.get("description", ""))

    if name != skill:
        errors.append(f"name '{name}' must match directory name '{skill}'")
    if not NAME_PATTERN.match(name) or len(name) > 64:
        errors.append(f"name '{name}' must be 1-64 lowercase alphanumerics separated by single hyphens")
    if not 1 <= len(description) <= 1024:
        errors.append(f"description must be 1-1024 characters (got {len(description)})")

    for error in errors:
        print(f"  ERROR [{skill}/{platform}]: {error}", file=sys.stderr)
    return len(errors)


def load_meta(meta_file: Path, skill: str) -> tuple[dict, int]:
    """Read meta.yaml and check its shape. Returns (meta, error count)."""
    meta = yaml.safe_load(meta_file.read_text()) or {}
    errors = []

    unknown = set(meta) - META_KEYS
    if unknown:
        errors.append(f"unknown top-level key(s) {sorted(unknown)}; expected {sorted(META_KEYS)}")

    sections = {"common": meta.get("common") or {}}
    platforms = meta.get("platforms") or {}
    for name in set(platforms) - set(PLATFORMS):
        errors.append(f"unknown platform '{name}'; expected one of {list(PLATFORMS)}")
    sections.update({f"platforms.{k}": v or {} for k, v in platforms.items()})

    for where, section in sections.items():
        unknown = set(section) - SECTION_KEYS
        if unknown:
            errors.append(f"unknown key(s) {sorted(unknown)} in {where}; expected {sorted(SECTION_KEYS)}")

    for error in errors:
        print(f"  ERROR [{skill}]: meta.yaml: {error}", file=sys.stderr)
    return meta, len(errors)


def resolve(meta: dict, platform: str) -> tuple[dict, dict]:
    """Merge the common block with one platform's block (platform keys win)."""
    common = meta.get("common") or {}
    own = (meta.get("platforms") or {}).get(platform) or {}
    frontmatter = {**(common.get("frontmatter") or {}), **(own.get("frontmatter") or {})}
    variables = {**(common.get("variables") or {}), **(own.get("variables") or {})}
    return frontmatter, variables


def render_mcp_server(config: dict, fmt: dict) -> dict:
    """Shape one merged server entry for a platform's MCP file."""
    config = dict(config)
    if fmt.get("command_array"):
        config["command"] = [config["command"], *config.pop("args", [])]
    ordered = {k: config.pop(k) for k in MCP_KEY_ORDER if k in config}
    return {**ordered, **config}


def build_mcp(platforms: list) -> int:
    """Write each platform's MCP config file from source/mcp.yaml."""
    if not MCP_SOURCE.exists():
        return 0
    source = yaml.safe_load(MCP_SOURCE.read_text()) or {}
    errors = []

    unknown = set(source) - MCP_KEYS
    if unknown:
        errors.append(f"unknown top-level key(s) {sorted(unknown)}; expected {sorted(MCP_KEYS)}")
    servers = source.get("servers") or {}
    for name, server in servers.items():
        server = server or {}
        unknown = set(server) - MCP_SERVER_KEYS
        if unknown:
            errors.append(f"{name}: unknown key(s) {sorted(unknown)}; expected {sorted(MCP_SERVER_KEYS)}")
        for platform in set(server.get("platforms") or {}) - set(MCP_PLATFORMS):
            errors.append(f"{name}: unknown platform '{platform}'; expected one of {list(MCP_PLATFORMS)}")

    print("\nmcp")
    outputs = {}
    for platform in platforms:
        fmt = MCP_PLATFORMS[platform]
        entries = {}
        for name, server in servers.items():
            server = server or {}
            common = server.get("common") or {}
            own = (server.get("platforms") or {}).get(platform) or {}
            config = {**common, **own}
            missing = [k for k in ("command", *fmt.get("required", ())) if k not in config]
            if missing:
                where = "common" if "command" in missing else f"platforms.{platform}"
                keys = ", ".join(f"`{k}`" for k in missing)
                errors.append(f"{name}/{platform}: missing {keys} (set it under {where})")
                continue
            entries[name] = render_mcp_server(config, fmt)
        outputs[platform] = {**fmt.get("header", {}), fmt["root"]: entries}

    for error in errors:
        print(f"  ERROR [mcp]: mcp.yaml: {error}", file=sys.stderr)
    if errors:
        return len(errors)

    for platform, data in outputs.items():
        path = MCP_PLATFORMS[platform]["path"]
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"  → {platform}: {path.relative_to(REPO_ROOT)}")
    return 0


def build(target: str = None, skills: list = None) -> int:
    total_errors = 0
    platforms = {target: PLATFORMS[target]} if target else PLATFORMS

    for skill_dir in sorted(SOURCE_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_name = skill_dir.name

        if skills and skill_name not in skills:
            continue

        body_file = skill_dir / "SKILL.md"
        meta_file = skill_dir / "meta.yaml"

        if not body_file.exists() or not meta_file.exists():
            print(f"SKIP {skill_name}: missing SKILL.md or meta.yaml")
            continue

        body = body_file.read_text()
        print(f"\n{skill_name}")
        meta, errors = load_meta(meta_file, skill_name)
        total_errors += errors

        for platform, output_dir in platforms.items():
            frontmatter, platform_vars = resolve(meta, platform)

            total_errors += validate_frontmatter(frontmatter, skill_name, platform)
            rendered_body, errors = apply_variables(body, platform_vars, skill_name, platform)
            total_errors += errors

            content = build_frontmatter(frontmatter) + "\n\n" + rendered_body

            out_dir = output_dir / skill_name
            # Rebuild from scratch so files deleted from source disappear from the output
            if out_dir.exists():
                shutil.rmtree(out_dir)
            out_dir.mkdir(parents=True)
            for item in sorted(skill_dir.iterdir()):
                if item.name in SOURCE_ONLY or IGNORED(str(skill_dir), [item.name]):
                    continue
                if item.is_dir():
                    shutil.copytree(item, out_dir / item.name, ignore=IGNORED)
                else:
                    shutil.copy2(item, out_dir / item.name)

            out_path = out_dir / "SKILL.md"
            out_path.write_text(content)
            print(f"  → {platform}: {out_path.relative_to(REPO_ROOT)}")

    total_errors += build_mcp(list(platforms))

    if total_errors:
        print(f"\n{total_errors} error(s) found. Fix them before committing.", file=sys.stderr)

    return total_errors


if __name__ == "__main__":
    available_skills = [d.name for d in sorted(SOURCE_DIR.iterdir()) if d.is_dir()]

    parser = argparse.ArgumentParser(description="Build platform-specific SKILL.md files and MCP configs from source.")
    parser.add_argument("-target", choices=PLATFORMS.keys(), metavar="PLATFORM",
                        help=f"Platform to build for: {', '.join(PLATFORMS)}. Omit for all.")
    parser.add_argument("-skills", nargs="+", metavar="SKILL",
                        help=f"Skills to build: {', '.join(available_skills)}. Omit for all.")
    args = parser.parse_args()

    if args.skills:
        unknown = [s for s in args.skills if s not in available_skills]
        if unknown:
            parser.error(f"Unknown skill(s): {', '.join(unknown)}. Available: {', '.join(available_skills)}")

    sys.exit(build(target=args.target, skills=args.skills))
