# Cursor Plugin

Agentic DevOps Tools:
 * Conventional Commit workflows.
 * README maintenance.
 * Technical spececification generation.
 * Release notes generation.

## Plugin structure

```
cursor-plugins/devtools/
├── .cursor-plugin/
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
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |
| `release-notes-generator` | Generate a release notes document from PR commit history |

## Install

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
   cp -r devtools/cursor-plugins/devtools ~/.cursor/plugins/devtools
   ```

3. **Restart Cursor** (a full restart, not just Reload Window) for the plugin to be loaded.

4. Verify the plugin is active by typing `/devtools:` in the Cursor chat — the available skills should appear.


## Uninstall

### Team marketplace install

An admin can remove the plugin from **Dashboard → Settings → Plugins**.

### Manual install

```bash
rm -rf ~/.cursor/plugins/devtools
```

Restart Cursor for the change to take effect.

## References

- [Cursor Plugin Reference](https://cursor.com/docs/reference/plugins)
- [Cursor Plugin Template](https://github.com/cursor/plugin-template)
