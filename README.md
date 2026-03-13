# devtools

## Overview

Agentic DevOps Tools — a prompt-only plugin monorepo providing reusable skills for **Claude Code**, **GitHub Copilot**, and **Cursor**. Each plugin includes three core skills: conventional commits with hyper-summarized messages, README review and TOC generation, and functional spec generation with Mermaid diagrams. All three platform plugins share the same skill set.

## Table of Contents

- [Repository structure](#repository-structure)
- [Claude Code](#claude-code)
  - [Skills](#skills)
  - [Install — Option A: Test locally (development)](#install--option-a-test-locally-development)
  - [Install — Option B: Add as a marketplace (local)](#install--option-b-add-as-a-marketplace-local)
  - [Install — Option C: Add as a marketplace (GitHub)](#install--option-c-add-as-a-marketplace-github)
  - [Scopes](#scopes)
  - [Uninstall](#uninstall)
- [GitHub Copilot](#github-copilot)
  - [Skills](#skills-1)
  - [Install](#install)
  - [Uninstall](#uninstall-1)
- [Cursor](#cursor)
  - [Skills](#skills-2)
  - [Install](#install-1)
- [References](#references)

## Repository structure

```
devtools/
├── .claude-plugin/
│   └── marketplace.json                        # Claude Code marketplace catalog
├── claude-plugins/
│   └── devtools/                               # Claude Code plugin
│       ├── .claude-plugin/
│       │   └── plugin.json                     # Plugin manifest
│       └── skills/
│           ├── commit-push/SKILL.md            # Conventional commit workflow
│           ├── update-readme/SKILL.md          # README review & TOC generation
│           └── tech-spec-builder/SKILL.md      # Functional spec generator
├── copilot-plugins/
│   └── devtools/                               # Copilot CLI plugin
│       ├── plugin.json                         # Plugin manifest (at root)
│       └── skills/
│           ├── commit-push/SKILL.md            # Conventional commit workflow
│           ├── update-readme/SKILL.md          # README review & TOC generation
│           └── tech-spec-builder/SKILL.md      # Functional spec generator
├── cursor-plugins/
│   └── devtools/                               # Cursor plugin
│       ├── .cursor-plugin/
│       │   └── plugin.json                     # Plugin manifest
│       └── skills/
│           ├── commit-push/SKILL.md            # Conventional commit workflow
│           ├── update-readme/SKILL.md          # README review & TOC generation
│           └── tech-spec-builder/SKILL.md      # Functional spec generator
└── README.md
```

---

## Claude Code

### Skills

| Skill | Description |
|-------|-------------|
| `/hernanrosido:commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `/hernanrosido:update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `/hernanrosido:tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

### Install — Option A: Test locally (development)

Load the plugin directly from its subdirectory:

```bash
claude --plugin-dir ./claude-plugins/devtools
```

Then invoke:

```
/hernanrosido:commit-push
/hernanrosido:update-readme
```

### Install — Option B: Add as a marketplace (local)

The repo root contains a `marketplace.json`, so you can add the whole repo as a marketplace:

```bash
/plugin marketplace add /path/to/devtools
/plugin install hernanrosido@hernanrosido
```

### Install — Option C: Add as a marketplace (GitHub)

```bash
/plugin marketplace add hernanrosido/agent-skills
/plugin install hernanrosido@hernanrosido
```

### Scopes

| Scope | Flag | Effect |
|-------|------|--------|
| **user** (default) | `--scope user` | Available across all your projects |
| **project** | `--scope project` | Shared with team via `.claude/settings.json` |
| **local** | `--scope local` | Personal, project-specific, gitignored |

### Uninstall

```bash
/plugin uninstall hernanrosido@hernanrosido
```

---

## GitHub Copilot

### Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

### Install

The `copilot-plugins/devtools/` directory is a full Copilot CLI plugin with a `plugin.json` manifest at the plugin root.

```bash
copilot plugin install ./copilot-plugins/devtools
```

Or install from GitHub:

```bash
copilot plugin install hernanrosido/agent-skills --path copilot-plugins/devtools
```

### Uninstall

```bash
copilot plugin uninstall hernanrosido
```

---

## Cursor

### Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

### Install

The `cursor-plugins/devtools/` directory is a full Cursor plugin with a `.cursor-plugin/plugin.json` manifest.

See the [Cursor plugin reference](https://cursor.com/docs/reference/plugins) for installation methods (marketplace, local directory, or GitHub repo).

---

## References

- [Claude Code Plugins — Create](https://code.claude.com/docs/en/plugins)
- [Claude Code Plugins — Reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude Code Plugins — Discover & Install](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code Plugin Marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Cursor Plugin Reference](https://cursor.com/docs/reference/plugins)
- [Cursor Plugin Template](https://github.com/cursor/plugin-template)
- [Copilot CLI — Creating Plugins](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating)
- [Copilot CLI — Plugin Reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
