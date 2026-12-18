# Cursor Plugin

**Agent Skills** — agentic DevOps skills:
 * Git workflows: conventional commits, PRs, repo bootstrap.
 * Documentation: README maintenance, tech specs, release notes, architecture diagrams.
 * Summaries: YouTube videos and reports.

## Plugin structure

```
agent-plugins/cursor/agent-skills/
├── .cursor-plugin/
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
| `arch-diagram` | Architecture diagrams from a description with the Python `diagrams` library |
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `create-repo-from-folder` | Bootstrap a GitHub repo from the current folder with the GitHub CLI |
| `pr-create` | Open a PR with a conventional-commit title and a description built from its commit history |
| `pr-merge` | Merge a PR, delete its head branch (unless the repo does it on merge) and switch to the base branch |
| `release-notes-generator` | Generate a release notes document from PR commit history |
| `report-summary` | Structured Markdown summary of a report (PDF, DOCX, PPTX, XLSX, HTML) via the markitdown MCP server |
| `svg-diagram` | Hand-laid-out SVG diagrams (architecture, flow, sequence) with a Python helper kit, geometry check and visual review |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `youtube-summary` | Structured Markdown summary of a YouTube video |

## Install

### From a team marketplace (Teams / Enterprise)

If your organization has a team marketplace, an admin can import the plugin from GitHub:

1. Go to **Dashboard → Settings → Plugins → Import**
2. Paste the repository URL: `https://github.com/hernanrosido/agent-skills`
3. The plugin will be available for team members to install (or auto-installed if marked as required)

### Manual install (local directory)

Cursor does not have a built-in "load from local directory" option, but you can manually register a plugin by copying it into Cursor's plugin directory:

1. Clone this repository (or download the `agent-plugins/cursor/agent-skills/` directory):

   ```bash
   git clone https://github.com/hernanrosido/agent-skills.git
   ```

2. Copy the plugin into Cursor's local plugin directory:

   ```bash
   mkdir -p ~/.cursor/plugins
   cp -r tools/agent-plugins/cursor/agent-skills ~/.cursor/plugins/agent-skills
   ```

3. **Restart Cursor** (a full restart, not just Reload Window) for the plugin to be loaded.

4. Verify the plugin is active by typing `/agent-skills:` in the Cursor chat — the available skills should appear.


## Uninstall

### Team marketplace install

An admin can remove the plugin from **Dashboard → Settings → Plugins**.

### Manual install

```bash
rm -rf ~/.cursor/plugins/agent-skills
```

Restart Cursor for the change to take effect.

## References

- [Cursor Plugin Reference](https://cursor.com/docs/reference/plugins)
- [Cursor Plugin Template](https://github.com/cursor/plugin-template)
