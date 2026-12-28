---
name: commit-push
description: Commit and push changes using conventional commits with hyper-summarized messages. Use when asked to commit, push or save changes to git.
disable-model-invocation: true
user-invokable: true
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git ls-files:*), Bash(git switch:*), Bash(git add:*), Bash(git restore --staged:*), Bash(git commit:*), Bash(git push:*), Bash(gitleaks:*)
---

# Git Commit & Push


Run each command below as its own shell call: do not chain them with `&&`, `;` or `|`, and do not wrap them in `if` blocks. The permission rules match single commands, so a chain gets blocked.

## 1. Analyze Changes

Run these git commands to understand the changes:

```bash
# Check current status
git status

# Get diff of staged/unstaged changes
git diff HEAD

# Get recent commit history for context
git log --oneline -5
```

If it's a new branch with no prior commits, summarize all changes made.

## 2. Generate Commit Message

### Format: Conventional Commits

```
<type>(<scope>): <short description>

<optional body with clarifying comments>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code restructuring
- `docs`: Documentation
- `chore`: Maintenance tasks
- `test`: Adding/updating tests
- `ci`: CI/CD changes
- `perf`: Performance improvement

### Rules
- **Subject line**: 5-10 words MAX (excluding the `type(scope):` prefix), hyper-summarized
- **Scope**: Module/component affected (e.g., `docker`, `orchestrator`, `plugins`, `iac`, `devops`, `ga-workflow`)
- **Description**: Start with a **lowercase** verb in **imperative mood** ("add", not "added" or "adds")
- **Body**: Add clarifying comments ONLY if the subject isn't self-explanatory
- **DO NOT** include co-authors
- **DO NOT** capitalize the first letter of the description
- **DO NOT** end the subject line with a period

### Examples

Good:
```
feat(orchestrator): add parallel phase execution support

- Enables concurrent agent builds across app and infra tracks
- Respects quality gate ordering between phases
```

```
fix(docker): correct build context for mcp python layer
```

```
refactor(iac): simplify terraform backend bootstrap logic
```

Bad:
```
feat(orchestrator): Added parallel phase execution support   ← past tense, capitalized
Fix: correct build context                                   ← missing scope, capitalized type
refactor(iac): simplify terraform backend bootstrap logic.   ← trailing period
```

## 3. Stage Files and Check for Secrets

Never stage with `git add -A` or `git add .`. Stage the files that belong to this change by name:

```bash
git status --porcelain
git add <file1> <file2> ...
git diff --cached --stat
```

Before committing, check what is staged:

1. **Sensitive file names.** If any staged path matches `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `*.tfstate*`, `*.tfvars` (except `*.tfvars.example`), `credentials*`, `secrets.*` or `.npmrc`/`.pypirc`, unstage it with `git restore --staged <file>` and tell the user.
2. **Secret scan.** If `gitleaks` is installed, run `gitleaks git --staged --no-banner --redact`. Otherwise search the staged diff yourself (`git diff --cached`) for private key blocks (`-----BEGIN ... PRIVATE KEY-----`), cloud keys (`AKIA[0-9A-Z]{16}`), tokens (`ghp_`, `github_pat_`, `xox[bp]-`, `sk-`, `glpat-`), connection strings with passwords, and `password=`/`secret=`/`token=` assignments with literal values.
3. **If anything is found, stop.** Do not commit or push. Show the user the file and line (with the value masked) and ask how to proceed.

## 4. Execute Commit

Use HEREDOC for multi-line commits:

```bash
git commit -m "$(cat <<'EOF'
feat(scope): short description

- Clarifying comment 1
- Clarifying comment 2
EOF
)"
```

For single-line commits:

```bash
git commit -m "fix(scope): short description"
```

## 5. Confirm

Show the committed changes:

```bash
git log -1 --stat
```

## 6. Push to Remote

```bash
git push origin HEAD
```
