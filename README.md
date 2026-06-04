# devtools

## Overview

Agentic DevOps Tools — a prompt-only plugin monorepo providing reusable skills for **Claude Code**, **GitHub Copilot**, and **Cursor**. Each plugin includes five core skills: conventional commits with hyper-summarized messages, README review and TOC generation, functional spec generation with Mermaid diagrams, release notes generation from PR commit history, and GitHub repo bootstrapping. All three platform plugins share the same skill set.

Skills are authored once in `source/` and built into each platform directory. The `source/` folder is the single source of truth — never edit platform skill files directly.

## Table of Contents

- [Overview](#overview)
- [Repository structure](#repository-structure)
- [Skills](#skills)
- [Contributing](#contributing)
  - [Editing a skill](#editing-a-skill)
  - [Adding a skill](#adding-a-skill)
  - [Building](#building)
- [Claude Code](#claude-code)
- [GitHub Copilot](#github-copilot)
- [Cursor](#cursor)
- [References](#references)

## Repository structure

```
devtools/
├── source/                                     # Source of truth for all skills
│   ├── build.py                                # Build script
│   └── skills/
│       ├── commit-push/
│       │   ├── SKILL.md                        # Skill body (no frontmatter)
│       │   └── meta.yaml                       # Per-platform frontmatter + variables
│       ├── create-repo-from-folder/
│       ├── release-notes-generator/
│       ├── tech-spec-builder/
│       └── update-readme/
├── claude-plugins/devtools/skills/             # Generated — do not edit directly
├── copilot-plugins/devtools/skills/            # Generated — do not edit directly
├── cursor-plugins/devtools/skills/             # Generated — do not edit directly
└── README.md
```

---

## Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Conventional commit workflow with hyper-summarized messages |
| `update-readme` | README review, grammar fixes, and TOC generation |
| `tech-spec-builder` | Functional spec generator with Mermaid diagrams |
| `release-notes-generator` | Release notes from PR commit history |
| `create-repo-from-folder` | Bootstrap a GitHub repo from the current folder |

---

## Contributing

### Editing a skill

1. Edit the skill body in [source/skills/\<name\>/SKILL.md](source/skills/)
2. If the change is platform-specific (e.g. a new Claude-only frontmatter field or different invocation wording), update [source/skills/\<name\>/meta.yaml](source/skills/) instead
3. Rebuild and commit both the source and generated files

### Adding a skill

1. Create `source/skills/<name>/SKILL.md` with the skill body — no frontmatter, use `{{VAR}}` placeholders for any platform-specific wording
2. Create `source/skills/<name>/meta.yaml` with per-platform frontmatter and variable definitions:

```yaml
platforms:
  claude:
    frontmatter:
      name: my-skill
      description: What it does and when to use it.
      disable-model-invocation: false
      user-invokable: true
      allowed-tools: Bash
  copilot:
    frontmatter:
      name: my-skill
      description: What it does and when to use it.
  cursor:
    frontmatter:
      name: my-skill
      description: What it does and when to use it.

# optional — only needed when body wording differs across platforms
variables:
  claude:
    MY_VAR: "claude-specific text"
  copilot:
    MY_VAR: "copilot-specific text"
  cursor:
    MY_VAR: "cursor-specific text"
```

Frontmatter fields per platform:

| Field | Claude | Copilot | Cursor |
|-------|--------|---------|--------|
| `name` | optional (defaults to dir name) | optional | required |
| `description` | recommended | optional | required |
| `disable-model-invocation` | optional | — | — |
| `user-invokable` | optional | — | — |
| `argument-hint` | optional | — | — |
| `allowed-tools` | optional | — | — |

3. Build and commit

### Building

Requires Python 3 and `pyyaml` (`pip install pyyaml`).

```bash
# All platforms, all skills
python3 source/build.py

# One platform
python3 source/build.py -target claude

# One platform, specific skills
python3 source/build.py -target claude -skills commit-push
python3 source/build.py -target claude -skills commit-push tech-spec-builder

# All platforms, specific skills
python3 source/build.py -skills update-readme
```

Always commit both the `source/` change and the generated files in the same commit.

---

## Claude Code

Plugin for Claude Code. See [claude-plugins/devtools/README.md](claude-plugins/devtools/README.md) for installation and usage.

---

## GitHub Copilot

Plugin for GitHub Copilot CLI. See [copilot-plugins/devtools/README.md](copilot-plugins/devtools/README.md) for installation and usage.

---

## Cursor

Plugin for Cursor. See [cursor-plugins/devtools/README.md](cursor-plugins/devtools/README.md) for installation and usage.

---

## References

- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
- [GitHub Copilot CLI skills documentation](https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/skills)
- [Cursor plugins documentation](https://cursor.com/docs/reference/plugins)
