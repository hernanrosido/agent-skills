---
name: pr-merge
description: Merge an existing pull request (squash by default), delete its head branch on the remote unless the repository already does it on merge, delete the local branch, and switch to the up-to-date base branch. Use when asked to merge a PR, land or ship a reviewed PR, or clean up after one was merged. Does not create PRs.
disable-model-invocation: true
user-invokable: true
argument-hint: "[pr-number-or-branch]"
allowed-tools: Bash(git status:*), Bash(git fetch:*), Bash(git checkout:*), Bash(git pull:*), Bash(git branch:*), Bash(git log:*), Bash(git push origin --delete:*), Bash(gh repo view:*), Bash(gh pr view:*), Bash(gh pr checks:*), Bash(gh pr merge:*)
---

# PR Merge

Merge an existing pull request, delete its head branch, and switch back to the base branch. This skill never creates a PR: to open one, use `/agent-skills:pr-create`.


Run each command below as its own shell call: do not chain them with `&&`, `;` or `|`, and do not wrap them in `if` blocks. The permission rules match single commands, so a chain gets blocked.

## 1. Identify the PR

Use `$ARGUMENTS` as the PR number, URL or head branch name, if one was given. Otherwise use the PR of the current branch. Read its state:

```bash
gh pr view [<pr>] --json number,url,title,state,isDraft,headRefName,baseRefName,isCrossRepository,mergeable,mergeStateStatus
```

If no PR is found, stop and tell the user (suggest `/agent-skills:pr-create` to open one).

Then act on `state`:
- `MERGED` — skip to step 5 and only clean up.
- `CLOSED` — stop and tell the user the PR was closed without merging.
- `OPEN` — continue.

## 2. Check It Can Be Merged

If `mergeable` is `UNKNOWN`, GitHub is still computing it: wait a few seconds and read the PR again.

Stop and report the reason instead of merging if:
- `isDraft` is `true` — ask the user to mark it ready first (`gh pr ready <pr>`).
- `mergeable` is `CONFLICTING` (`mergeStateStatus: DIRTY`) — the head branch must be updated from the base first.

If `mergeStateStatus` is anything but `CLEAN`, look at the checks:

```bash
gh pr checks <pr>
```

- **A required check failed, or a required review is missing** — stop and report it.
- **Checks are still running** — ask the user whether to wait for them or to queue an auto-merge (step 4).
- **`BEHIND`** — the base moved on and the repo requires up-to-date branches: offer to update the branch (`gh pr update-branch <pr>`) and then wait for the checks.

## 3. Read the Repository Settings

```bash
gh repo view --json deleteBranchOnMerge,squashMergeAllowed,mergeCommitAllowed,rebaseMergeAllowed
```

- **Merge method** — squash by default. Use another method only if the user asks for it or squash is not allowed (`squashMergeAllowed: false`); then pick the first allowed of merge commit, then rebase.
- **Remote branch** — if `deleteBranchOnMerge` is `true`, GitHub deletes the head branch on merge and this skill must not. If it is `false`, this skill deletes it in step 5.

## 4. Merge

```bash
gh pr merge <pr> --squash      # or --merge / --rebase from step 3
```

Do not pass `--delete-branch`: branch cleanup is done in step 5, so it respects the repository setting.

If required checks are still pending and the user chose to queue it, add `--auto`. The PR then merges later, on its own: report that it is queued, skip the cleanup, and tell the user to run this skill again after the merge to clean up.

Confirm the merge before cleaning up:

```bash
gh pr view <pr> --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid'
```

## 5. Delete the Head Branch and Switch to the Base

```bash
git checkout <base-branch>
git pull --ff-only
git fetch --prune
```

**Remote branch** — only when `deleteBranchOnMerge` is `false` and `isCrossRepository` is `false` (never delete a branch on someone else's fork):

```bash
git push origin --delete <head-branch>
```

Skip it if the branch is already gone from the remote.

**Local branch** — if it exists:

```bash
git branch -D <head-branch>
```

`-D` is needed because a squash or rebase merge leaves the branch's own commits unmerged in Git's eyes. Only delete it after step 4 confirmed the PR as `MERGED`.

## 6. Confirm

```bash
git log --oneline -5
```

Report the PR URL, the merge commit, which branches were deleted (local, remote, or remote by GitHub), and the branch now checked out.
