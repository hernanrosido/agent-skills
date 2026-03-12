# hernanrosido — Cursor Plugin

Agentic DevOps Tools — conventional commit workflows, README maintenance, and tech spec generation for Cursor.

## Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

## Install

### From the Cursor Marketplace

If published, search for **hernanrosido** in the Cursor plugin marketplace.

### From a local directory

You can load the plugin by pointing Cursor at the plugin directory. See the [Cursor plugin docs](https://cursor.com/docs/reference/plugins) for details.

### From a GitHub marketplace

Add the monorepo as a marketplace, then install:

1. Add marketplace: point to `hernanrosido/agent-skills`
2. Install the `hernanrosido` plugin from the `cursor-plugins/` directory

## Plugin structure

```
cursor-plugins/devtools/
├── .cursor-plugin/
│   └── plugin.json
└── skills/
    ├── commit-push/SKILL.md
    ├── update-readme/SKILL.md
    └── tech-spec-builder/SKILL.md
```
