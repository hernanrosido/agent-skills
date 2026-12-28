---
name: update-readme
description: "Use whenever a README.md is created or changed: new sections, new components or pipelines, updated setup steps, or any request to \"update the README\" or \"update the docs\". Run it AFTER the content edits, as the finishing pass: it fixes grammar and typos, rewords unclear sentences, makes sure the README opens with an Overview, and creates or refreshes the Table of Contents so every ## and ### heading is linked. Also use it to create a README for a folder that has none."
disable-model-invocation: false
user-invokable: true
argument-hint: "[readme-path]"
allowed-tools: Read, Write, Edit, Glob, Grep
---

Review the README.md file and apply the following changes:

- Fix any grammar, syntax, or typo errors.
- Reword any sentences that are unclear or awkwardly phrased.
- If a Table of Contents (TOC) is missing, create one.
- If a TOC is present, update it to include any missing entries.

## TOC requirements

- Must include a first section called "Overview" with a brief summary of the README content.
- The TOC must be placed after the "Overview" section.
- If the README is empty, read the contents of the current folder and subfolders to understand the purpose of the project, then generate a suitable README with an Overview and TOC.
- Must use proper indentation for subsections (`###` headers indented under their parent `##` header).
- Must include all main sections (`##` and `###` headers).
- Must use markdown links to the corresponding sections.
- Must include a "References" section at the end of the TOC.

## Final action

Once edits are complete, summarize what changed and tell the user they can run `/agent-skills:commit-push` to commit and push it. Do not commit or push yourself.
