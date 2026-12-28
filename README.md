# Agent Skills

## Overview

**Agent Skills** is a plugin of agentic DevOps skills that I built and use every day with **Claude Code**, **GitHub Copilot CLI**, **Cursor** and **OpenCode**. Each skill encodes a workflow I run often (conventional commits, pull requests, release notes, READMEs, specs, architecture diagrams, document summaries) so that every AI assistant follows the same engineering standards.

Skills are written once in [agent-plugins/source/](agent-plugins/source/) and a Python build script compiles them into each platform's skill format, frontmatter rules and plugin manifest. A GitHub Actions pipeline rebuilds the platform outputs and bumps the plugin version whenever the generated output changes.

## Table of Contents

- [Overview](#overview)
- [Skills](#skills)
- [Install](#install)
- [Repository structure](#repository-structure)
- [CI/CD](#cicd)
- [Contributing](#contributing)

## Skills

Skills are invoked as `/agent-skills:<skill>`, for example `/agent-skills:update-readme`.

| Skill | What it does |
|-------|--------------|
| `arch-diagram` | Architecture diagrams (PNG + SVG) with the Python `diagrams` library, with visual QA of the render |
| `commit-push` | Conventional commits with hyper-summarized messages, then push |
| `create-repo-from-folder` | Turn the current folder into a GitHub repository with `gh` |
| `pr-create` | Open a pull request with a conventional-commit title and a description from the commit history |
| `pr-merge` | Merge a pull request, delete its branch and switch to the updated base branch |
| `release-notes-generator` | Release notes from pull request commit history |
| `report-summary` | Structured Markdown summary of a PDF, Word, PowerPoint, Excel or web page through the bundled MarkItDown MCP server |
| `svg-diagram` | Hand-laid-out SVG diagrams with a Python helper kit, a Playwright geometry check and visual review |
| `tech-spec-builder` | Functional spec for an existing application, with Mermaid diagrams |
| `update-readme` | README review: grammar, clarity, Overview and Table of Contents |
| `youtube-summary` | Structured Markdown summary of a YouTube video (captions, or Whisper as a fallback) |

## Install

| Platform | Install guide |
|----------|---------------|
| Claude Code | [agent-plugins/claude/agent-skills/README.md](agent-plugins/claude/agent-skills/README.md) |
| GitHub Copilot CLI | [agent-plugins/copilot/agent-skills/README.md](agent-plugins/copilot/agent-skills/README.md) |
| Cursor | [agent-plugins/cursor/agent-skills/README.md](agent-plugins/cursor/agent-skills/README.md) |
| OpenCode | Copy `agent-plugins/opencode/agent-skills/skills/*` into `.opencode/skills/` or `~/.config/opencode/skills/` |

Claude Code, in short:

```bash
/plugin marketplace add hernanrosido/agent-skills
/plugin install agent-skills@hernanrosido
```

## Repository structure

```
agent-skills/
├── .claude-plugin/marketplace.json   # Claude Code / Copilot marketplace catalog (hernanrosido)
├── .github/
│   ├── plugin/marketplace.json       # Symlink to the catalog above
│   └── workflows/build-skills.yml    # Builds the platform skills and bumps the version
├── agent-plugins/                    # See agent-plugins/README.md
│   ├── source/                       # Skill source of truth + build.py
│   ├── claude/agent-skills/
│   ├── copilot/agent-skills/
│   ├── cursor/agent-skills/
│   └── opencode/agent-skills/
└── README.md
```

The marketplace catalog stays at the repository root because Claude Code and Copilot CLI look for it there when you run `marketplace add hernanrosido/agent-skills`.

## CI/CD

| Workflow | Trigger | What it does |
|----------|---------|--------------|
| [Build skills](.github/workflows/build-skills.yml) | Push to `main` touching `agent-plugins/source/**`, or manual | Builds every skill for every platform, bumps the plugin minor version when the output changes, and commits the result |

## Contributing

- Skill authoring and the build are documented in [agent-plugins/README.md](agent-plugins/README.md).
- Commits follow Conventional Commits with short, lowercase, imperative subject lines.
