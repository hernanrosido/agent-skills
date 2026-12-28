---
name: pr-create
description: Open a pull request for the current branch with a conventional-commit title and a description built from its commit history (summary, changes grouped by type, test plan). Pushes the branch if needed and reuses an open PR instead of duplicating it. Use when asked to open, create or raise a PR. Does not merge it.
disable-model-invocation: true
user-invokable: true
argument-hint: "[base-branch]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git fetch:*), Bash(git log:*), Bash(git push:*), Bash(gh repo view:*), Bash(gh pr view:*), Bash(gh pr create:*)
---

# PR Create

Open a pull request for the current branch, with a title and description built from its conventional-commit history. This skill only opens the PR: it never merges it. To merge it later, use `/agent-skills:pr-merge`.


Run each command below as its own shell call: do not chain them with `&&`, `;` or `|`, and do not wrap them in `if` blocks. The permission rules match single commands, so a chain gets blocked.

## 1. Determine Branches

```bash
# Current (head) branch
git branch --show-current

# Uncommitted changes
git status --short
```

Use `$ARGUMENTS` as the base branch, if one was given. Otherwise use the repository's default branch:

```bash
gh repo view --json defaultBranchRef --jq .defaultBranchRef.name
```

Stop and tell the user if:
- The current branch **is** the base branch — there is nothing to open a PR from. Suggest creating a feature branch first.
- There are uncommitted changes — ask whether to commit them first with `/agent-skills:commit-push`, or to open the PR with only what is committed.

## 2. Check for an Existing PR

```bash
gh pr view --json number,url,state
```

If an **open** PR already exists for this branch, do not create another one: push any new commits (`git push`), report the existing PR URL, and stop. If the existing PR is merged or closed, continue and open a new one.

## 3. Collect the Commit History

```bash
git fetch origin <base-branch>
git log origin/<base-branch>..HEAD --reverse --format='%h %s%n%b'
```

If the range is empty, stop and tell the user the branch has no commits ahead of the base.

## 4. Build the PR Title and Body

### Title

The title must be a conventional commit (`<type>(<scope>): <description>`), because a squash merge uses it as the commit subject on the base branch. Apply the commit-push rules: lowercase imperative verb, 5-10 words after the prefix, no trailing period.

- **One commit** — use its subject as is.
- **Several commits** — write one subject that covers them all. Use the type of the most significant change (`feat` > `fix` > `refactor` > `perf` > `docs` > `test` > `ci` > `chore`), and the shared scope, or no scope if they span several.

### Body

```markdown
## Summary

<1-3 sentences: what the PR does and why>

## Changes

### Features
- <one bullet per feat commit>

### Fixes
- <one bullet per fix commit>

<…one group per commit type present, in the order above; drop empty groups>

## Test plan

- [ ] <how to verify the main change>
- [ ] <regressions to check in related areas>
```

- Derive the bullets from the commit subjects and bodies, merging commits that describe the same change. Skip pure noise such as `fix typo` or `address review` unless it is the only change.
- Keep each bullet to one sentence, imperative mood, lowercase first word.
- With a single commit and a single type, drop the `Changes` section and put its bullets under `Summary`.

## 5. Push and Create the PR

Make sure the branch is on the remote and up to date:

```bash
git push -u origin HEAD
```

```bash
gh pr create \
  --base <base-branch> \
  --title "<generated title>" \
  --body "$(cat <<'EOF'
<generated body>
EOF
)"
```

## 6. Confirm

Report the PR URL and title to the user. Do not enable auto-merge or merge the PR; mention that `/agent-skills:pr-merge` merges it when it is ready.
