# GitHub Copilot CLI Plugin

Agentic DevOps Tools:
 * Conventional Commit workflows.
 * README maintenance.
 * Technical spececification generation.
 * Release notes generation.

## Plugin structure

```
copilot-plugins/devtools/
├── plugin.json                          # Plugin manifest (at root)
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

### From this GitHub marketplace


```bash
copilot plugin marketplace add hernanrosido/agent-skills
copilot plugin install devtools@hernanrosido
```

### Verify

```bash
copilot plugin list
```

In an interactive session:

```
/skills list
```

### Manual install (local directory)

```bash
copilot plugin install ./copilot-plugins/devtools
```

## Using in VS Code Copilot Chat

Copilot CLI plugins are not directly available in regular VS Code Copilot Chat sessions. To use the skills in VS Code, copy them into your local Copilot configuration:

1. Set the scope: User or Project (your repo), pick one of these:

   User Scope
   ```bash
   copilot_scope=~/.copilot
   ```

   Project scope
   ```bash
   repo_path=<your-repo-path>
   ```
   ```bash
   copilot_scope=$repo_path/.github
   ```
2. Sparse-checkout only the plugin folder from this repository:

   ```bash
   tmp_dir=$(mktemp -d)
   git clone --filter=blob:none --no-checkout https://github.com/hernanrosido/agent-skills.git "$tmp_dir/devtools"
   cd "$tmp_dir/devtools"
   git sparse-checkout init --cone
   git sparse-checkout set copilot-plugins/devtools
   git checkout main
   ```

3. Copy the plugin skills into the Copilot skills directory:

   ```bash
   mkdir -p "$copilot_scope/skills"
   cp -rf "$tmp_dir/devtools/copilot-plugins/devtools/skills/." "$copilot_scope/skills/"
   ```

4. Clean up the temporary directory:

   ```bash
   rm -rf "$tmp_dir"
   ```

5. Verify the plugin is active by typing `/commit-push` in the VS Code chat — the available skills should appear.


This places the skill files under `~/.copilot/skills/`, making them available as reusable prompts in VS Code Copilot Chat.


## Uninstall

### Marketplace install

```bash
copilot plugin uninstall devtools
```

### Manual install (VS Code)

```bash
rm -rf $copilot_scope$/.copilot/skills/commit-push $copilot_scope/.copilot/skills/update-readme $copilot_scope/.copilot/skills/tech-spec-builder
```

## References

- [Copilot CLI — Creating Plugins](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating)
- [Copilot CLI — Plugin Reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
