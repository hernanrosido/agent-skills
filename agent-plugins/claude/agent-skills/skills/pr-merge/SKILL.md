---
name: pr-merge
description: Create a PR with auto-generated description from commit history, enable auto squash-merge, delete the branch, and switch to the base branch. Use when asked to open a PR, merge a branch, or ship a feature branch.
disable-model-invocation: false
user-invokable: true
argument-hint: "[base-branch]"
allowed-tools: Bash
---

# PR Create & Auto-Merge

## 1. Determine Branches

```bash
# Current (source) branch
git branch --show-current

# Recent commits on this branch vs the base
git log --oneline -10
```

If a `[base-branch]` argument was provided, use it. Otherwise, detect the default base:

```bash
# Find the repo's default branch (main or master)
git remote show origin | grep "HEAD branch" | awk '{print $NF}'
```

## 2. Build PR Title and Body from Commit History

Get all commits ahead of the base branch:

```bash
git log <base-branch>..HEAD --oneline
```

### Title

Use the single most descriptive commit subject (usually the first or most recent). Strip the conventional-commit prefix for readability if there is only one logical change; keep it if the PR covers multiple scopes.

### Body

Generate a clean markdown body:

```markdown
## Summary

- <bullet per commit, derived from commit messages>

## Changes

<Grouped by type if multiple: feat / fix / refactor / docs / chore>

## Test plan

- [ ] Verify <primary feature or fix>
- [ ] Check no regressions in related areas
```

Keep bullets tight — one sentence each, imperative mood, lowercase first word (matching commit-push style).

## 3. Create the PR

```bash
gh pr create \
  --base <base-branch> \
  --title "<generated title>" \
  --body "$(cat <<'EOF'
<generated body>
EOF
)"
```

If `gh pr create` fails because the branch has no upstream, push first:

```bash
git push -u origin HEAD
```

Then retry the `gh pr create` command.

## 4. Enable Auto Squash-Merge and Delete Branch

```bash
gh pr merge --auto --squash --delete-branch
```

This queues the PR to squash-merge automatically once all required checks pass. If the repo has no branch protection rules, the merge happens immediately.

## 5. Switch to Base Branch and Sync

```bash
git checkout <base-branch> && git fetch && git pull
```

## 6. Confirm

Show the merged state:

```bash
git log --oneline -5
```

Report the PR URL and the squash-merged commit to the user.
