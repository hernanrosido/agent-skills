# devtools — Claude Code Plugin

Conventional commit workflows and README maintenance skills for Claude Code.

## Skills

| Skill | Description |
|-------|-------------|
| `/devtools:commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `/devtools:update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `/devtools:tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

## Install

### From a local marketplace

```bash
/plugin marketplace add /path/to/devtools
/plugin install devtools@hernanrosido
```

### From GitHub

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
