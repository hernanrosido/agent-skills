# GitHub Copilot CLI Plugin

**Agent Skills** — agentic DevOps skills:
 * Git workflows: conventional commits, PRs, repo bootstrap.
 * Documentation: README maintenance, tech specs, release notes, architecture diagrams.
 * Summaries: YouTube videos and reports.

## Plugin structure

```
agent-plugins/copilot/agent-skills/
├── plugin.json                          # Plugin manifest (at root)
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

### From this GitHub marketplace


```bash
copilot plugin marketplace add hernanrosido/agent-skills
copilot plugin install agent-skills@hernanrosido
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
copilot plugin install ./agent-plugins/copilot/agent-skills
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
   git clone --filter=blob:none --no-checkout https://github.com/hernanrosido/agent-skills.git "$tmp_dir/agent-skills"
   cd "$tmp_dir/agent-skills"
   git sparse-checkout init --cone
   git sparse-checkout set agent-plugins/copilot/agent-skills
   git checkout main
   ```

3. Copy the plugin skills into the Copilot skills directory:

   ```bash
   mkdir -p "$copilot_scope/skills"
   cp -rf "$tmp_dir/agent-skills/agent-plugins/copilot/agent-skills/skills/." "$copilot_scope/skills/"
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
copilot plugin uninstall agent-skills
```

### Manual install (VS Code)

```bash
rm -rf $copilot_scope$/.copilot/skills/commit-push $copilot_scope/.copilot/skills/update-readme $copilot_scope/.copilot/skills/tech-spec-builder
```

## References

- [Copilot CLI — Creating Plugins](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating)
- [Copilot CLI — Plugin Reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
