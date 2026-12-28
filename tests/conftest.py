"""Shared fixtures for the agent-skills test suite.

Every test that needs build output builds into a temporary copy of agent-plugins/,
so running the suite never changes the generated files in the working tree.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
PLUGINS = REPO / "agent-plugins"
SOURCE = PLUGINS / "source"
SKILLS_SRC = SOURCE / "skills"
PLATFORMS = ("claude", "copilot", "cursor", "opencode")

# Skills that change something outside the machine (push, merge, create a repo):
# the agent must never start them on its own.
REMOTE_SKILLS = {"commit-push", "pr-create", "pr-merge", "create-repo-from-folder"}
# Skills that read content the user does not control.
UNTRUSTED_SKILLS = {"report-summary", "youtube-summary"}
# Skills that stage files for a commit.
STAGING_SKILLS = {"commit-push", "create-repo-from-folder"}

SKILL_NAMES = sorted(d.name for d in SKILLS_SRC.iterdir() if d.is_dir())


def skill_meta(name: str) -> dict:
    return yaml.safe_load((SKILLS_SRC / name / "meta.yaml").read_text())


def skill_body(name: str) -> str:
    return (SKILLS_SRC / name / "SKILL.md").read_text()


def claude_frontmatter(name: str) -> dict:
    """The Claude Code frontmatter after merging common and platforms.claude."""
    meta = skill_meta(name)
    common = (meta.get("common") or {}).get("frontmatter") or {}
    own = ((meta.get("platforms") or {}).get("claude") or {}).get("frontmatter") or {}
    return {**common, **own}


def run_build(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(root / "agent-plugins/source/build.py"), *args],
        cwd=root, capture_output=True, text=True,
    )


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> Path:
    """A temporary copy of the repo's agent-plugins/, built from source."""
    root = tmp_path_factory.mktemp("built")
    shutil.copytree(PLUGINS, root / "agent-plugins",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    result = run_build(root)
    assert result.returncode == 0, result.stdout + result.stderr
    return root


@pytest.fixture
def plugins_copy(tmp_path) -> Path:
    """A fresh, unbuilt copy of agent-plugins/ that a test may change."""
    shutil.copytree(PLUGINS, tmp_path / "agent-plugins",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return tmp_path
