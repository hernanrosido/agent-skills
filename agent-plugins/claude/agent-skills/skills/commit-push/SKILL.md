---
name: commit-push
description: Commit and push changes using conventional commits with hyper-summarized messages. Use when asked to commit, push or save changes to git.
disable-model-invocation: false
user-invokable: true
allowed-tools: Bash
---

# Git Commit & Push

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

## 3. Execute Commit

Use HEREDOC for multi-line commits:

```bash
git add -A && git commit -m "$(cat <<'EOF'
feat(scope): short description

- Clarifying comment 1
- Clarifying comment 2
EOF
)"
```

For single-line commits:

```bash
git add -A && git commit -m "fix(scope): short description"
```

## 4. Confirm

Show the committed changes:

```bash
git log -1 --stat
```

## 5. Push to Remote

```bash
git push origin HEAD
```
