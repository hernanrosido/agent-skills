"""build.py: every skill builds for every platform, with valid frontmatter."""
import yaml

from conftest import PLATFORMS, SKILL_NAMES, run_build


def frontmatter(path):
    text = path.read_text()
    assert text.startswith("---\n"), f"{path} has no frontmatter"
    return yaml.safe_load(text.split("---\n", 2)[1])


def test_every_skill_built_for_every_platform(built):
    for platform in PLATFORMS:
        for skill in SKILL_NAMES:
            out = built / f"agent-plugins/{platform}/agent-skills/skills/{skill}/SKILL.md"
            assert out.is_file(), f"missing {out}"


def test_frontmatter_parses_and_names_match(built):
    for platform in PLATFORMS:
        for skill in SKILL_NAMES:
            fm = frontmatter(built / f"agent-plugins/{platform}/agent-skills/skills/{skill}/SKILL.md")
            assert fm["name"] == skill
            assert 1 <= len(fm["description"]) <= 1024


def test_no_unresolved_variables(built):
    for platform in PLATFORMS:
        for path in (built / f"agent-plugins/{platform}/agent-skills/skills").rglob("SKILL.md"):
            assert "{{" not in path.read_text(), f"unresolved {{{{VAR}}}} in {path}"


def test_support_files_copied(built):
    for platform in PLATFORMS:
        base = built / f"agent-plugins/{platform}/agent-skills/skills"
        assert (base / "arch-diagram/scripts/render.py").is_file()
        assert (base / "svg-diagram/scripts/check_svg.py").is_file()


def test_build_is_deterministic(built, tmp_path):
    """Building twice gives the same bytes, so CI only bumps on real changes."""
    first = {p.relative_to(built): p.read_bytes()
             for p in (built / "agent-plugins").rglob("*") if p.is_file() and "source" not in p.parts}
    assert run_build(built).returncode == 0
    second = {p.relative_to(built): p.read_bytes()
              for p in (built / "agent-plugins").rglob("*") if p.is_file() and "source" not in p.parts}
    assert first == second


def test_unknown_meta_key_fails_the_build(plugins_copy):
    meta = plugins_copy / "agent-plugins/source/skills/update-readme/meta.yaml"
    meta.write_text(meta.read_text() + "\nextra: true\n")
    result = run_build(plugins_copy)
    assert result.returncode != 0
    assert "unknown top-level key" in result.stderr
