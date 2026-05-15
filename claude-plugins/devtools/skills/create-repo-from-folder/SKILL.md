---
name: create-repo-from-folder
description: Initialize a local folder as a Git repository, create a GitHub repository with the current folder name using GitHub CLI, and push the first commit. Use when asked to publish the current folder quickly or bootstrap a new repo with gh.
disable-model-invocation: false
user-invokable: true
allowed-tools: Bash
---

# Create GitHub Repo From Current Folder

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

### 5. Create The First Commit (Required For --push)

```bash
git add -A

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

Fix:

```bash
git add -A
git commit -m "chore: initial commit"
```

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
- Use `main` as default branch
- Use concise conventional commit message for initial commit

## Fast Path Commands

Use this compact sequence for fresh folders:

```bash
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || git init
git branch -M main
[ -f README.md ] || echo "# $(basename "$PWD")" > README.md
git add -A
git commit -m "chore: initial commit" || true
gh repo create "$(basename "$PWD")" --source=. --remote=origin --push --private
```
