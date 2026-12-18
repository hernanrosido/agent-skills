# Claude Code Plugin

**Agent Skills** — agentic DevOps skills:
 * Git workflows: conventional commits, PRs, repo bootstrap.
 * Documentation: README maintenance, tech specs, release notes, architecture diagrams.
 * Summaries: YouTube videos and reports.

## Plugin structure

```
agent-plugins/claude/agent-skills/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    ├── arch-diagram/SKILL.md
    ├── commit-push/SKILL.md
    ├── create-repo-from-folder/SKILL.md
    ├── pr-create/SKILL.md
    ├── pr-merge/SKILL.md
    ├── release-notes-generator/SKILL.md
    ├── report-summary/SKILL.md
    ├── svg-diagram/SKILL.md
    ├── tech-spec-builder/SKILL.md
    ├── update-readme/SKILL.md
    └── youtube-summary/SKILL.md
```

## Skills

| Skill | Description |
|-------|-------------|
| `/agent-skills:arch-diagram` | Architecture diagrams from a description with the Python `diagrams` library |
| `/agent-skills:commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `/agent-skills:create-repo-from-folder` | Bootstrap a GitHub repo from the current folder with the GitHub CLI |
| `/agent-skills:pr-create` | Open a PR with a conventional-commit title and a description built from its commit history |
| `/agent-skills:pr-merge` | Merge a PR, delete its head branch (unless the repo does it on merge) and switch to the base branch |
| `/agent-skills:release-notes-generator` | Generate a release notes document from PR commit history |
| `/agent-skills:report-summary` | Structured Markdown summary of a report (PDF, DOCX, PPTX, XLSX, HTML) via the markitdown MCP server |
| `/agent-skills:svg-diagram` | Hand-laid-out SVG diagrams (architecture, flow, sequence) with a Python helper kit, geometry check and visual review |
| `/agent-skills:tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |
| `/agent-skills:update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `/agent-skills:youtube-summary` | Structured Markdown summary of a YouTube video |

## Install

### From the VS Code extension (UI)

Install through the in-editor plugin manager — no terminal commands required.

1. **Open the plugin manager.** In the Claude chat input, type `/plugin` and submit (or use **Customize → Manage plugins**).

   ![Type /plugin in the Claude chat input](assets/screenshots/01-open-plugin-manager.png)

2. **Add the marketplace.** Switch to the **Marketplaces** tab, paste `hernanrosido/agent-skills` into the **GitHub repo, URL, or path…** field, then click **Add**. It registers as **hernanrosido**.

   ![Add hernanrosido/agent-skills on the Marketplaces tab](assets/screenshots/02-add-marketplace.png)

3. **Install the plugin.** Switch to the **Plugins** tab. Under **AVAILABLE**, find **agent-skills** and click **Install**.

   ![Install agent-skills from the Plugins tab](assets/screenshots/03-install-plugin.png)

4. **Choose a scope.** Review the trust notice, then pick where to install:

   ![Trust notice and install scope options](assets/screenshots/04-choose-scope.png)

   | Option | Effect |
   |--------|--------|
   | **Install for you** | Available across all your projects |
   | **Install for this project** | Shared with collaborators via `.claude/settings.json` |
   | **Install locally** | Personal, project-specific, gitignored |

5. **Restart Claude.** When prompted with *Restart Claude to apply plugin changes*, click **Restart**. The plugin then appears under **INSTALLED** as **agent-skills@hernanrosido**, with a toggle to enable or disable it.

   ![Restart Claude to apply, plugin shows under Installed](assets/screenshots/05-restart.png)

### From this GitHub marketplace

```bash
/plugin marketplace add hernanrosido/agent-skills
/plugin install agent-skills@hernanrosido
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
/plugin install agent-skills@hernanrosido --scope project
```

### Manual install (local directory)

```bash
/plugin marketplace add /path/to/tools
/plugin install agent-skills@hernanrosido
```

## Test locally

Load the plugin directly without installing (useful for development):

```bash
claude --plugin-dir ./agent-plugins/claude/agent-skills
```

Then invoke skills:

```
/agent-skills:commit-push
/agent-skills:update-readme
```

Reload after making changes:

```
/reload-plugins
```

## Uninstall

```bash
/plugin uninstall agent-skills@hernanrosido
```

Add `--scope <scope>` if you installed to a specific scope:

```bash
/plugin uninstall agent-skills@hernanrosido --scope project
```

## References

- [Claude Code Plugins — Create](https://code.claude.com/docs/en/plugins)
- [Claude Code Plugins — Reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude Code Plugins — Discover & Install](https://code.claude.com/docs/en/discover-plugins)
- [Claude Code Plugin Marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
