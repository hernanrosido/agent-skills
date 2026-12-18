# Project Guidelines

## Code Style
- Treat this repository as prompt-only content. Prefer precise, concise Markdown edits over broad rewrites.
- Preserve existing formatting and section structure in skill files unless the task requires structural changes.
- Keep language tool-agnostic where possible, and use platform-specific phrasing only where required by that platform.

## Architecture
- `tools` (Agent Skills) is a monorepo of custom development tools for Hernan Rosido; each tool lives in its own top-level folder.
- `agent-plugins/` holds **Agent Skills**, a plugin named `agent-skills` with four platform targets:
  - agent-plugins/claude/agent-skills
  - agent-plugins/copilot/agent-skills
  - agent-plugins/cursor/agent-skills
  - agent-plugins/opencode/agent-skills
- Skills are authored once in `agent-plugins/source/skills/<name>/` (`SKILL.md` body + `meta.yaml` with shared `common` frontmatter/variables and per-platform overrides). The `skills/` folders of each target are generated — never edit them directly.
- Manifest locations differ by platform:
  - Claude: agent-plugins/claude/agent-skills/.claude-plugin/plugin.json
  - Copilot CLI: agent-plugins/copilot/agent-skills/plugin.json
  - Cursor: agent-plugins/cursor/agent-skills/.cursor-plugin/plugin.json
  - Marketplace catalog: .claude-plugin/marketplace.json (repo root; .github/plugin/marketplace.json is a symlink to it)

## Build and Test
- `python3 agent-plugins/source/build.py` (requires `pyyaml`) builds every skill for every platform; use it locally only to test, and do not commit its output.
- The `Build skills` workflow (.github/workflows/build-skills.yml) runs on pushes to `main` touching `agent-plugins/source/**`, regenerates the platform skills, and bumps the plugin minor version. Do not bump versions by hand.

## Conventions
- Change shared skill behavior in `agent-plugins/source/`; put shared values in `meta.yaml` `common`, and only each platform's own keys or wording under `platforms.<name>` (`{}` when none).
- Keep platform-specific invocation syntax correct:
  - Claude and Cursor skills are invoked with /agent-skills:<skill-name>.
  - Copilot and OpenCode skill naming follows their plugin conventions.
- Follow the repo commit policy when asked to prepare commit messages:
  - Conventional Commits
  - Hyper-summarized subject line (5-10 words)
  - Lowercase imperative verb
  - No trailing period
- Do not introduce executable tooling (build scripts, dependency managers, test harnesses) unless explicitly requested.
- Prefer updating existing docs over duplicating guidance; keep root and platform READMEs aligned with actual plugin behavior.
