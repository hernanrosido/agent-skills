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

### From the VS Code extension (UI)

Install through the in-editor plugin manager — no terminal commands required.

1. **Open the plugin manager.** In the Claude chat input, type `/plugin` and submit (or use **Customize → Manage plugins**).

   ![Type /plugin in the Claude chat input](assets/screenshots/01-open-plugin-manager.png)

2. **Add the marketplace.** Switch to the **Marketplaces** tab, paste `hernanrosido/agent-skills` into the **GitHub repo, URL, or path…** field, then click **Add**. It registers as **hernanrosido**.

   ![Add hernanrosido/agent-skills on the Marketplaces tab](assets/screenshots/02-add-marketplace.png)

3. **Install the plugin.** Switch to the **Plugins** tab. Under **AVAILABLE**, find **devtools** and click **Install**.

   ![Install devtools from the Plugins tab](assets/screenshots/03-install-plugin.png)

4. **Choose a scope.** Review the trust notice, then pick where to install:

   ![Trust notice and install scope options](assets/screenshots/04-choose-scope.png)

   | Option | Effect |
   |--------|--------|
   | **Install for you** | Available across all your projects |
   | **Install for this project** | Shared with collaborators via `.claude/settings.json` |
   | **Install locally** | Personal, project-specific, gitignored |

5. **Restart Claude.** When prompted with *Restart Claude to apply plugin changes*, click **Restart**. The plugin then appears under **INSTALLED** as **devtools@hernanrosido**, with a toggle to enable or disable it.

   ![Restart Claude to apply, plugin shows under Installed](assets/screenshots/05-restart.png)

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
