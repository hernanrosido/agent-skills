# hernanrosido — Claude Code Plugin

Conventional commit workflows and README maintenance skills for Claude Code.

## Skills

| Skill | Description |
|-------|-------------|
| `/hernanrosido:commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `/hernanrosido:update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `/hernanrosido:tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

## Install

### From a local marketplace

```bash
/plugin marketplace add /path/to/devtools
/plugin install hernanrosido@hernanrosido
```

### From GitHub

```bash
/plugin marketplace add hernanrosido/agent-skills
/plugin install hernanrosido@hernanrosido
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
/plugin install hernanrosido@hernanrosido --scope project
```

## Test locally

Load the plugin directly without installing (useful for development):

```bash
claude --plugin-dir ./claude-plugins/devtools
```

Then invoke skills:

```
/hernanrosido:commit-push
/hernanrosido:update-readme
```

Reload after making changes:

```
/reload-plugins
```

## Uninstall

```bash
/plugin uninstall hernanrosido@hernanrosido
```

Add `--scope <scope>` if you installed to a specific scope:

```bash
/plugin uninstall hernanrosido@hernanrosido --scope project
```
