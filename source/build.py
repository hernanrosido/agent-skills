#!/usr/bin/env python3
"""
Build platform-specific SKILL.md files from source.

Usage:
    python source/build.py                                      # all platforms, all skills
    python source/build.py -target claude                       # one platform, all skills
    python source/build.py -target claude -skills commit-push   # one platform, one skill
    python source/build.py -skills commit-push tech-spec-builder  # all platforms, two skills

Each skill under source/skills/<name>/ needs:
  SKILL.md   — body-only content, no frontmatter; use {{VAR}} for platform differences
  meta.yaml  — per-platform frontmatter and variable substitutions

Requires: pip install pyyaml
"""

import argparse
import re
import sys
import yaml
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
SOURCE_DIR = Path(__file__).parent / "skills"

PLATFORMS = {
    "claude":  REPO_ROOT / "claude-plugins/devtools/skills",
    "copilot": REPO_ROOT / "copilot-plugins/devtools/skills",
    "cursor":  REPO_ROOT / "cursor-plugins/devtools/skills",
}

VAR_PATTERN = re.compile(r"\{\{(\w+)\}\}")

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
        meta = yaml.safe_load(meta_file.read_text())
        common_vars = meta.get("variables", {}).get("_common", {})

        print(f"\n{skill_name}")
        for platform, output_dir in platforms.items():
            platform_cfg = meta.get("platforms", {}).get(platform, {})
            frontmatter = platform_cfg.get("frontmatter", {})
            platform_vars = {
                **common_vars,
                **meta.get("variables", {}).get(platform, {}),
            }

            rendered_body, errors = apply_variables(body, platform_vars, skill_name, platform)
            total_errors += errors

            content = build_frontmatter(frontmatter) + "\n\n" + rendered_body

            out_path = output_dir / skill_name / "SKILL.md"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(content)
            print(f"  → {platform}: {out_path.relative_to(REPO_ROOT)}")

    if total_errors:
        print(f"\n{total_errors} error(s) found. Fix undefined variables before committing.", file=sys.stderr)

    return total_errors


if __name__ == "__main__":
    available_skills = [d.name for d in sorted(SOURCE_DIR.iterdir()) if d.is_dir()]

    parser = argparse.ArgumentParser(description="Build platform-specific SKILL.md files from source.")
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
