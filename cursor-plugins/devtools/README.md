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

Search for **hernanrosido** in the Cursor plugin marketplace, or run `/add-plugin` in the Cursor chat and browse for it.

### From a team marketplace (Teams / Enterprise)

If your organization has a team marketplace, an admin can import the plugin from GitHub:

1. Go to **Dashboard → Settings → Plugins → Import**
2. Paste the repository URL: `https://github.com/hernanrosido/agent-skills`
3. The plugin will be available for team members to install (or auto-installed if marked as required)

### Manual install (local directory)

Cursor does not have a built-in "load from local directory" option, but you can manually register a plugin by copying it into Cursor's plugin directory:

1. Clone this repository (or download the `cursor-plugins/devtools/` directory):

   ```bash
   git clone https://github.com/hernanrosido/agent-skills.git
   ```

2. Copy the plugin into Cursor's local plugin directory:

   ```bash
   mkdir -p ~/.cursor/plugins
   cp -r devtools/cursor-plugins/devtools ~/.cursor/plugins/hernanrosido
   ```

3. **Restart Cursor** (a full restart, not just Reload Window) for the plugin to be loaded.

4. Verify the plugin is active by typing `/hernanrosido:` in the Cursor chat — the available skills should appear.

> **Note:** This method requires re-copying files after each update. For active development, consider using the Claude Code CLI with `--plugin-dir` for faster iteration (see [Local development](#local-development) below).

### Local development

For developing and testing plugin changes without publishing:

```bash
# Using Claude Code CLI (fastest iteration cycle)
claude --plugin-dir ./cursor-plugins/devtools
```

Then invoke skills with `/hernanrosido:<skill-name>` (e.g., `/hernanrosido:commit-push`).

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
