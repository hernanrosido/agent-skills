# hernanrosido — GitHub Copilot CLI Plugin

Agentic DevOps Tools — conventional commit workflows, README maintenance, and tech spec generation for GitHub Copilot CLI.

## Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

## Install

### From a local directory

```bash
copilot plugin install ./copilot-plugins/devtools
```

### From a GitHub marketplace

If this repo is registered as a marketplace:

```bash
copilot plugin marketplace add hernanrosido/agent-skills
copilot plugin install hernanrosido@hernanrosido
```

### Verify

```bash
copilot plugin list
```

In an interactive session:

```
/skills list
```

## Plugin structure

```
copilot-plugins/devtools/
├── plugin.json                          # Plugin manifest (at root)
└── skills/
    ├── commit-push/SKILL.md
    ├── update-readme/SKILL.md
    └── tech-spec-builder/SKILL.md
```

## Uninstall

```bash
copilot plugin uninstall hernanrosido
```
