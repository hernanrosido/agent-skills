# Claude Code Plugin

Agentic DevOps Tools:
 * Conventional Commit workflows.
 * README maintenance.
 * Technical spececification generation.
 * Release notes generation.

## Plugin structure

```
claude-plugins/devtools/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    ├── commit-push/SKILL.md
    ├── update-readme/SKILL.md
    ├── tech-spec-builder/SKILL.md
    └── release-notes-generator/SKILL.md
```

## Skills

| Skill | Description |
|-------|-------------|
| `/devtools:commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `/devtools:update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `/devtools:tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |
| `/devtools:release-notes-generator` | Generate a release notes document from PR commit history |

## Install

### From this GitHub marketplace

```bash
/plugin marketplace add hernanrosido/agent-skills
/plugin install devtools@hernanrosido
```

### Scopes

Append `--scope <scope>` to choose where the plugin is installed:

| Scope | Effect |
|-------|--------|
| `user` (default) | Available across all your projects |
| `project` | Shared with team via `.claude/settings.json` |
| `local` | Personal, project-specific, gitignored |

Example:

```bash
/plugin install devtools@hernanrosido --scope project
```

### Manual install (local directory)

```bash
/plugin marketplace add /path/to/devtools
/plugin install devtools@hernanrosido
```

## Test locally

Load the plugin directly without installing (useful for development):

```bash
claude --plugin-dir ./claude-plugins/devtools
```

Then invoke skills:

```
/devtools:commit-push
/devtools:update-readme
```

Reload after making changes:

```
/reload-plugins
```

## Uninstall

```bash
/plugin uninstall devtools@hernanrosido
```

Add `--scope <scope>` if you installed to a specific scope:

```bash
/plugin uninstall devtools@hernanrosido --scope project
```

## References

- [Claude Code Plugins — Create](https://code.claude.com/docs/en/plugins)
- [Claude Code Plugins — Reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude Code Plugins — Discover & Install](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code Plugin Marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
