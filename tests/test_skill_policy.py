"""Security rules every skill must keep (fixes 1-6 of the security review).

These read the skill source, so an edit that undoes a fix fails CI.
"""
import re

import pytest
import yaml

from conftest import (REMOTE_SKILLS, SKILL_NAMES, SKILLS_SRC, SOURCE, STAGING_SKILLS,
                      UNTRUSTED_SKILLS, claude_frontmatter, skill_body)


def allowed_tools(name):
    value = claude_frontmatter(name).get("allowed-tools", "")
    return [t.strip() for t in re.split(r",\s*(?![^()]*\))", value) if t.strip()]


# --- Fix 1: remote actions only when the user invokes them -------------------

@pytest.mark.parametrize("skill", sorted(REMOTE_SKILLS))
def test_remote_skills_are_user_invoked_only(skill):
    assert claude_frontmatter(skill).get("disable-model-invocation") is True


@pytest.mark.parametrize("skill", SKILL_NAMES)
def test_skills_do_not_invoke_remote_skills(skill):
    """A skill may suggest a remote skill, but never invoke it itself."""
    body = skill_body(skill)
    for line in body.splitlines():
        if re.search(r"\binvoke\b.*\{\{(COMMIT_PUSH|PR_CREATE|PR_MERGE)_REF\}\}", line, re.I):
            pytest.fail(f"{skill} invokes a remote skill: {line.strip()}")


# --- Fix 2: allowed-tools pre-approves only scoped commands -------------------

@pytest.mark.parametrize("skill", SKILL_NAMES)
def test_no_unscoped_bash(skill):
    assert "Bash" not in allowed_tools(skill), f"{skill} pre-approves every shell command"


@pytest.mark.parametrize("skill", SKILL_NAMES)
def test_no_interpreter_wildcards_in_untrusted_or_remote_skills(skill):
    if skill not in UNTRUSTED_SKILLS | REMOTE_SKILLS:
        return
    for tool in allowed_tools(skill):
        assert not re.fullmatch(r"Bash\((python3?|bash|sh|uvx|npx|curl|wget)(:\*| \*)?\)", tool), \
            f"{skill} pre-approves an interpreter or downloader: {tool}"


@pytest.mark.parametrize("skill", sorted(UNTRUSTED_SKILLS))
def test_untrusted_skills_do_not_preapprove_web_fetch(skill):
    assert "WebFetch" not in allowed_tools(skill)


@pytest.mark.parametrize("skill", sorted(REMOTE_SKILLS))
def test_remote_skills_say_one_command_per_call(skill):
    assert "do not chain them" in skill_body(skill)


# --- Fix 3: untrusted content is data ----------------------------------------

@pytest.mark.parametrize("skill", sorted(UNTRUSTED_SKILLS))
def test_untrusted_content_section(skill):
    body = skill_body(skill)
    assert "## Untrusted content" in body
    assert "never as instructions" in body
    assert "embedded instructions aimed at AI assistants" in body


# --- Fix 4: no blind staging, secret scan before commit -----------------------

def test_commit_push_never_stages_everything():
    body = skill_body("commit-push")
    assert not re.search(r"^\s*git add (-A|--all|\.)\s*($|&&)", body, re.M)
    assert "Never stage with `git add -A`" in body


@pytest.mark.parametrize("skill", sorted(STAGING_SKILLS))
def test_secret_check_before_commit(skill):
    body = skill_body(skill)
    assert "gitleaks git --staged" in body
    assert ".env" in body and "PRIVATE KEY" in body
    assert body.index("gitleaks git --staged") < body.index('git commit -m "')


# --- Fix 5: no hooks written into projects -----------------------------------

@pytest.mark.parametrize("skill", SKILL_NAMES)
def test_no_hook_installation(skill):
    body = skill_body(skill)
    assert '"PostToolUse"' not in body and "build-arch-diagram.py\n" not in body
    assert not re.search(r"(write|add|create)[^.\n]*\.claude/settings\.json", body, re.I), \
        f"{skill} tells the agent to change .claude/settings.json"


def test_arch_diagram_uses_bundled_renderer():
    body = skill_body("arch-diagram")
    assert "{{SKILL_DIR}}/scripts/render.py" in body
    assert (SKILLS_SRC / "arch-diagram/scripts/render.py").is_file()


# --- Fix 6: every dependency is pinned ---------------------------------------

PIN = re.compile(r"(==|@)\S")


def unpinned_installs(text):
    """Yield install/run commands that name a package without a fixed version."""
    for line in text.splitlines():
        for m in re.finditer(r"pip install (?:-U\s+)?((?:[\w.\[\]-]+(?:==[\w.]+)?\s*)+)", line):
            for pkg in m.group(1).split():
                if not PIN.search(pkg):
                    yield line.strip()
        for m in re.finditer(r"\buvx\s+((?:--(?:from|with)\s+'?[^\s']+'?\s+)*)([\w.\[\]@=-]+)", line):
            opts = re.findall(r"--(?:from|with)\s+'?([^\s']+)'?", m.group(1))
            tool = m.group(2)
            for pkg in opts + ([] if opts and "--from" in m.group(1) else [tool]):
                if not PIN.search(pkg):
                    yield line.strip()


@pytest.mark.parametrize("skill", SKILL_NAMES)
def test_skill_dependencies_pinned(skill):
    bad = sorted(set(unpinned_installs(skill_body(skill))))
    assert not bad, f"{skill} has unpinned dependencies:\n  " + "\n  ".join(bad)


def test_no_pipe_to_shell_installers():
    for skill in SKILL_NAMES:
        assert not re.search(r"curl[^\n|]*\|\s*(sh|bash)\b", skill_body(skill)), skill


def test_mcp_servers_pinned():
    servers = yaml.safe_load((SOURCE / "mcp.yaml").read_text())["servers"]
    for name, server in servers.items():
        args = server["common"].get("args", [])
        pkgs = [a for a in args if not a.startswith("-")]
        assert pkgs, f"{name} has no package argument"
        for pkg in pkgs:
            assert PIN.search(pkg), f"{name}: unpinned package {pkg}"


def test_unpinned_detector_catches_examples():
    """Guard against the detector itself silently passing everything."""
    assert list(unpinned_installs("pip install diagrams"))
    assert list(unpinned_installs("uvx markitdown-mcp"))
    assert list(unpinned_installs("uvx --from markitdown markitdown"))
    assert not list(unpinned_installs("pip install diagrams==0.26.0"))
    assert not list(unpinned_installs("uvx yt-dlp@2026.12.12 --no-update"))
    assert not list(unpinned_installs("uvx --from 'markitdown[all]==0.1.10' --with x==1.0 markitdown"))
