---
name: create-repo-from-folder
description: Initialize a local folder as a Git repository, create a GitHub repository with the current folder name using GitHub CLI, and push the first commit. Use when asked to publish the current folder quickly or bootstrap a new repo with gh.
disable-model-invocation: true
user-invokable: true
allowed-tools: Bash(git rev-parse:*), Bash(git init:*), Bash(git status:*), Bash(git ls-files:*), Bash(git add:*), Bash(git restore --staged:*), Bash(git commit:*), Bash(git branch:*), Bash(git diff:*), Bash(gh auth status:*), Bash(gh repo create:*), Bash(basename:*), Bash(gitleaks:*)
---

# Create GitHub Repo From Current Folder


Run each command below as its own shell call: do not chain them with `&&`, `;` or `|`, and do not wrap them in `if` blocks. The permission rules match single commands, so a chain gets blocked.

## Purpose

Turn the current directory into a publish-ready repository by:
- Ensuring Git is initialized
- Ensuring branch naming is modern (`main`)
- Ensuring a first commit exists
- Creating a GitHub repository named after the current folder
- Setting `origin` and pushing

## When To Use

Use this workflow for prompts like:
- create a repo with gh cli and current folder name
- publish this folder to github
- initialize and push this project quickly
- make this directory a github repo

## When Not To Use

Do not use this workflow when:
- The user requests a specific repository name different from the folder name
- The user needs organization policies such as templates, branch protections, or required labels applied automatically
- The user needs monorepo setup or multi-remote Git topology

## Preconditions

Validate the following before creating the remote:
- `gh` is installed and authenticated (`gh auth status`)
- Working directory is the project root
- User confirms desired visibility: `--private` or `--public`

## Workflow

### 1. Compute Repository Name From Current Folder

```bash
basename "$PWD"
```

Store this value and reuse it in commands as:

```bash
"$(basename "$PWD")"
```

### 2. Initialize Git If Needed

```bash
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || git init
```

### 3. Set Main Branch

```bash
git branch -M main
```

### 4. Ensure There Is Content To Commit

If no tracked files exist yet, create a minimal README:

```bash
echo "# $(basename "$PWD")" > README.md
```

Optionally include a one-line intent directly under the title.

### 5. Stage, Check For Secrets, Then Commit (Required For --push)

Everything staged here is published, so check it before the first commit:

```bash
[ -f .gitignore ] || echo "WARNING: no .gitignore"
git add -A
git status --porcelain
```

1. **No `.gitignore`:** tell the user and offer to create one for the project's language before going further.
2. **Sensitive file names.** If any staged path matches `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `*.tfstate*`, `*.tfvars` (except `*.tfvars.example`), `credentials*`, `secrets.*` or `.npmrc`/`.pypirc`, unstage it with `git restore --staged <file>`, suggest adding it to `.gitignore`, and tell the user.
3. **Secret scan.** If `gitleaks` is installed, run `gitleaks git --staged --no-banner --redact`. Otherwise search the staged content yourself (`git diff --cached`) for private key blocks (`-----BEGIN ... PRIVATE KEY-----`), cloud keys (`AKIA[0-9A-Z]{16}`), tokens (`ghp_`, `github_pat_`, `xox[bp]-`, `sk-`, `glpat-`), connection strings with passwords, and `password=`/`secret=`/`token=` assignments with literal values.
4. **If anything is found, stop.** Do not commit or create the repository. Show the user the file and line (with the value masked) and ask how to proceed.

Only when the check is clean:

```bash
git commit -m "chore: initial commit" || echo "No new changes to commit"
```

### 6. Create Remote Repo And Push

Private repo:

```bash
gh repo create "$(basename "$PWD")" --source=. --remote=origin --push --private
```

Public repo:

```bash
gh repo create "$(basename "$PWD")" --source=. --remote=origin --push --public
```

## Common Failures And Fixes

### Error: current directory is not a git repository

Fix:

```bash
git init
git branch -M main
```

### Error: --push enabled but no commits found

Fix: run step 5 (stage, check for secrets, then commit).

If repository is empty:

```bash
echo "# $(basename "$PWD")" > README.md
git add README.md
git commit -m "chore: initial commit"
```

### Error: not logged in to GitHub CLI

Fix:

```bash
gh auth login
gh auth status
```

## Safe Defaults

- Prefer `--private` unless user explicitly asks for public visibility
- Never skip the secret check in step 5, even on the fast path
- Use `main` as default branch
- Use concise conventional commit message for initial commit

## Fast Path Commands

Use this compact sequence for fresh folders:

```bash
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || git init
git branch -M main
[ -f README.md ] || echo "# $(basename "$PWD")" > README.md
git add -A
# stop here and run the step 5 checks; continue only if they are clean
git commit -m "chore: initial commit" || true
gh repo create "$(basename "$PWD")" --source=. --remote=origin --push --private
```
