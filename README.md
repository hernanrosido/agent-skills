# devtools

## Overview

Agentic DevOps Tools — a prompt-only plugin monorepo providing reusable skills for **Claude Code**, **GitHub Copilot**, and **Cursor**. Each plugin includes four core skills: conventional commits with hyper-summarized messages, README review and TOC generation, functional spec generation with Mermaid diagrams, and release notes generation from PR commit history. All three platform plugins share the same skill set.

## Table of Contents

- [Repository structure](#repository-structure)
- [Claude Code](#claude-code)
- [GitHub Copilot](#github-copilot)
- [Cursor](#cursor)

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
│           ├── tech-spec-builder/SKILL.md      # Functional spec generator
│           └── release-notes-generator/SKILL.md # Release notes from PR commits
├── copilot-plugins/
│   └── devtools/                               # Copilot CLI plugin
│       ├── plugin.json                         # Plugin manifest (at root)
│       └── skills/
│           ├── commit-push/SKILL.md            # Conventional commit workflow
│           ├── update-readme/SKILL.md          # README review & TOC generation
│           ├── tech-spec-builder/SKILL.md      # Functional spec generator
│           └── release-notes-generator/SKILL.md # Release notes from PR commits
├── cursor-plugins/
│   └── devtools/                               # Cursor plugin
│       ├── .cursor-plugin/
│       │   └── plugin.json                     # Plugin manifest
│       └── skills/
│           ├── commit-push/SKILL.md            # Conventional commit workflow
│           ├── update-readme/SKILL.md          # README review & TOC generation
│           ├── tech-spec-builder/SKILL.md      # Functional spec generator
│           └── release-notes-generator/SKILL.md # Release notes from PR commits
└── README.md
```

---

## Claude Code

Plugin for Claude Code with four core skills: conventional commits, README maintenance, tech spec generation, and release notes generation.

See [claude-plugins/devtools/README.md](claude-plugins/devtools/README.md) for installation instructions and usage details.

---

## GitHub Copilot

Plugin for GitHub Copilot CLI with four core skills: conventional commits, README maintenance, tech spec generation, and release notes generation.

See [copilot-plugins/devtools/README.md](copilot-plugins/devtools/README.md) for installation instructions and usage details.

---

## Cursor

Plugin for Cursor with four core skills: conventional commits, README maintenance, tech spec generation, and release notes generation.

See [cursor-plugins/devtools/README.md](cursor-plugins/devtools/README.md) for installation instructions and usage details.
