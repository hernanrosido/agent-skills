# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a **prompt-only plugin monorepo** (no build, no tests, no dependencies) that ships the same set of agentic DevOps skills for three AI coding assistants: Claude Code, GitHub Copilot CLI, and Cursor. There is no executable code — every skill is a Markdown prompt file (`SKILL.md`).

## Architecture

Each target platform has its own plugin directory under the repo root, with an identical `skills/` subtree:

- `claude-plugins/devtools/` — Claude Code plugin. Manifest at `.claude-plugin/plugin.json`.
- `copilot-plugins/devtools/` — Copilot CLI plugin. Manifest at `plugin.json` (root level).
- `cursor-plugins/devtools/` — Cursor plugin. Manifest at `.cursor-plugin/plugin.json`.

The root `.claude-plugin/marketplace.json` is the Claude Code marketplace catalog that points to the Claude plugin.

### Skills (identical across all three platforms)

| Skill | Path (under each plugin) |
|-------|--------------------------|
| `commit-push` | `skills/commit-push/SKILL.md` |
| `update-readme` | `skills/update-readme/SKILL.md` |
| `tech-spec-builder` | `skills/tech-spec-builder/SKILL.md` || `release-notes-generator` | `skills/release-notes-generator/SKILL.md` || `release-notes-generator` | `skills/release-notes-generator/SKILL.md` |

### Key convention

When adding or modifying a skill, the change must be mirrored across all three platform directories so they stay in sync.

## Local testing (Claude Code)

```bash
claude --plugin-dir ./claude-plugins/devtools
```

Then invoke skills with `/devtools:<skill-name>` (e.g. `/devtools:commit-push`).

## Commit style

This repo uses **Conventional Commits** with hyper-summarized subject lines (5-10 words max). See `skills/commit-push/SKILL.md` for the full format. Key rules: lowercase imperative verb, no trailing period, no co-authors.
