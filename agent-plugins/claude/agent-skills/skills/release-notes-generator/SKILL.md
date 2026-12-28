---
name: release-notes-generator
description: Generate a release notes document from PR commit history. Use when asked to write release notes, a changelog, or summarize changes for a release.
disable-model-invocation: false
user-invokable: true
argument-hint: "<pr-number-or-branch>"
allowed-tools: Read, Write, Edit, Bash(git log:*), Bash(git tag:*), Bash(git describe:*), Bash(gh pr view:*)
---

# Release Notes Generator

Generate a user-facing release notes document in Markdown from the commit history of a pull request or branch.

## 1. Gather commits

Use `$ARGUMENTS` as the PR number or branch name. Determine the commit range and collect all commit messages:

```bash
# If a PR number is provided, fetch its merge base and commits
gh pr view <pr-number> --json commits --jq '.commits[].messageHeadline'

# If a branch name is provided, compare against main
git log main..<branch> --oneline
```

If neither is provided, ask the user for a PR number or branch name.

## 2. Classify commits

Group each commit by its Conventional Commits type prefix. Map types to user-facing categories:

| Commit type | Release notes category |
|-------------|----------------------|
| `feat`      | **New Features** |
| `fix`       | **Bug Fixes** |
| `perf`      | **Performance Improvements** |
| `refactor`  | **Improvements** |
| `docs`      | **Documentation** |
| `ci`, `chore`, `test`, `build` | **Internal Changes** |

Discard merge commits, revert-then-redo pairs, and any commits that are pure noise (e.g. "wip", "temp", fixup commits already squashed).

## 3. Rewrite for readability

For each commit that survives filtering:

- Rewrite the message into a concise, user-facing sentence (drop scope prefixes, technical jargon, and internal references).
- Start each entry with a past-tense verb (e.g. "Added", "Fixed", "Improved").
- Preserve the original commit hash as a short reference.

## 4. Generate the document

Write a file called `RELEASE-NOTES.md` in the repository root with this structure:

```markdown
# Release Notes — <version-or-branch>

> Generated from PR #<number> (or branch `<name>`)

## New Features

- Added <description> (`<short-hash>`)

## Bug Fixes

- Fixed <description> (`<short-hash>`)

## Performance Improvements

- Improved <description> (`<short-hash>`)

## Improvements

- Refactored <description> (`<short-hash>`)

## Documentation

- Updated <description> (`<short-hash>`)

## Internal Changes

- <description> (`<short-hash>`)
```

### Rules

- Omit any category section that has zero entries.
- Sort entries within each section alphabetically.
- If a version tag exists on the PR head or branch tip, use it as the version in the title. Otherwise use the branch name.
- Keep the entire document concise — one line per change, no prose paragraphs.

## 5. Final action

Once the release notes are written, tell the user they can run `/agent-skills:commit-push` to commit and push them. Do not commit or push yourself.
