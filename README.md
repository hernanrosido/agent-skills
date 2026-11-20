# hernanrosido

## Overview

**Agent Skills** is a monorepo of custom development tools built for Hernan Rosido. Each tool lives in its own top-level folder with its own README; new tools are added alongside the existing ones as they are built.

## Table of Contents

- [Overview](#overview)
- [Tools](#tools)
- [Repository structure](#repository-structure)
- [CI/CD](#cicd)
- [Contributing](#contributing)

## Tools

| Tool | Folder | Description |
|------|--------|-------------|
| **Agent Skills agent plugins** | [agent-plugins/](agent-plugins/) | Agentic DevOps skills for Claude Code, GitHub Copilot CLI, Cursor, and OpenCode, invoked as `/agent-skills:<skill>` (e.g. `/agent-skills:update-readme`) |

## Repository structure

```
hernanrosido/
├── .claude-plugin/marketplace.json   # Claude Code / Copilot marketplace catalog (hernanrosido)
├── .github/
│   ├── plugin/marketplace.json       # Symlink to the catalog above
│   └── workflows/build-skills.yml    # Builds the agent plugin skills
├── agent-plugins/                    # Agent Skills agent plugins — see agent-plugins/README.md
│   ├── source/                       # Skill source of truth + build.py
│   ├── claude/agent-skills/
│   ├── copilot/agent-skills/
│   ├── cursor/agent-skills/
│   └── opencode/agent-skills/
└── README.md
```

The marketplace catalog stays at the repository root because Claude Code and Copilot CLI look for it there when you run `marketplace add hernanrosido/hernanrosido`.

## CI/CD

| Workflow | Trigger | What it does |
|----------|---------|--------------|
| [Build skills](.github/workflows/build-skills.yml) | Push to `main` touching `agent-plugins/source/**`, or manual | Builds every Agent Skills skill for every platform, bumps the plugin minor version when the output changes, and commits the result |

## Contributing

- Each tool documents its own workflow in its folder's README — for the agent plugins, see [agent-plugins/README.md](agent-plugins/README.md).
- To add a new tool, create a new top-level folder with its own README, add a row to [Tools](#tools), and add a workflow under `.github/workflows/` scoped to that folder's paths if it needs CI.
- Commits follow Conventional Commits with short, lowercase, imperative subject lines.
