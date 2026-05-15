# Project Guidelines

## Code Style
- Treat this repository as prompt-only content. Prefer precise, concise Markdown edits over broad rewrites.
- Preserve existing formatting and section structure in skill files unless the task requires structural changes.
- Keep language tool-agnostic where possible, and use platform-specific phrasing only where required by that platform.

## Architecture
- This is a monorepo with three plugin targets:
  - claude-plugins/devtools
  - copilot-plugins/devtools
  - cursor-plugins/devtools
- Each target contains the same core skills under a skills subtree:
  - commit-push
  - update-readme
  - tech-spec-builder
  - release-notes-generator
- Manifest locations differ by platform:
  - Claude: claude-plugins/devtools/.claude-plugin/plugin.json
  - Copilot CLI: copilot-plugins/devtools/plugin.json
  - Cursor: cursor-plugins/devtools/.cursor-plugin/plugin.json

## Build and Test
- There is no build system, package manager workflow, or automated test suite in this repo.
- Validate changes by checking:
  - Skill content remains coherent and complete in each platform directory.
  - Any cross-platform skill change is mirrored where applicable.
  - Manifest metadata and README references stay consistent with edited content.

## Conventions
- When updating shared skill behavior, mirror changes across all three platform skill directories unless a platform-specific difference is intentional.
- Keep platform-specific invocation syntax correct:
  - Claude skills are invoked with /devtools:<skill-name>.
  - Copilot and Cursor skill naming follows their plugin conventions.
- Follow the repo commit policy when asked to prepare commit messages:
  - Conventional Commits
  - Hyper-summarized subject line (5-10 words)
  - Lowercase imperative verb
  - No trailing period
- Do not introduce executable tooling (build scripts, dependency managers, test harnesses) unless explicitly requested.
- Prefer updating existing docs over duplicating guidance; keep root and platform READMEs aligned with actual plugin behavior.
