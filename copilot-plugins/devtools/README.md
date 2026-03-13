# GitHub Copilot CLI Plugin

Agentic DevOps Tools:
 * Conventional Commit workflows.
 * README maintenance.
 * Technical spececification generation.

## Plugin structure

```
copilot-plugins/devtools/
├── plugin.json                          # Plugin manifest (at root)
└── skills/
    ├── commit-push/SKILL.md
    ├── update-readme/SKILL.md
    └── tech-spec-builder/SKILL.md
```


## Skills

| Skill | Description |
|-------|-------------|
| `commit-push` | Commit and push changes using conventional commits with hyper-summarized messages |
| `update-readme` | Review and update a README.md — fix grammar/typos, reword unclear sentences, create or update the Table of Contents |
| `tech-spec-builder` | Generate a Functional Spec document for an existing application with Mermaid diagrams |

## Install

### From this GitHub marketplace


```bash
copilot plugin marketplace add hernanrosido/agent-skills
copilot plugin install hernanrosido@hernanrosido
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

1. Clone this repository (or download the `cursor-plugins/devtools/` directory):

   ```bash
   git clone https://github.com/hernanrosido/agent-skills.git
   ```

2. Copy the plugin into Copilot's local skill's  directory:

   ```bash
   mkdir -p ~/.copilot/skilss
   cp -rf devtools/copilot-plugins/devtools/skills ~/.copilot

   ```

3. Verify the plugin is active by typing `/commit-push` in the VSC chat — the available skills should appear.


This places the skill files under `~/.copilot/skills/`, making them available as reusable prompts in VS Code Copilot Chat.


## Uninstall

### Marketplace install

```bash
copilot plugin uninstall hernanrosido
```

### Manual install (VS Code)

```bash
rm -rf ~/.copilot/skills/commit-push ~/.copilot/skills/update-readme ~/.copilot/skills/tech-spec-builder
```

## References

- [Copilot CLI — Creating Plugins](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating)
- [Copilot CLI — Plugin Reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
