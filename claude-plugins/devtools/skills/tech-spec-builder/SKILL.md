---
name: tech-spec-builder
description: Generate a Functional Spec document for an existing application. Use when asked to write a tech spec, functional spec, or document an application's architecture.
disable-model-invocation: false
user-invokable: true
argument-hint: "<source-folder>"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# Functional Spec Builder

Generate a Functional Spec document about an existing application.

## Workflow

1. Read and understand all the code in the folder provided via `$ARGUMENTS`.
2. Once you have context and knowledge about the application, generate a functional spec document called `functional-spec.md` in the same folder.

## Required sections

- **Table of Contents** — e.g.:

  ```markdown
  ## Table of Contents

  - [Overview](#overview)
  ```

- **Mermaid flow diagrams** illustrating the software architecture and the relations across modules, functions, classes, methods, etc.
- **Mermaid sequence diagrams** describing end-to-end sequences — e.g. user interactions, function initializations, etc.
- **Any other useful Mermaid diagram type** — e.g. `classDiagram`.
- **References** — a final section with hyperlinks to useful complementary documentation (SDKs, framework docs, etc.).

## Mermaid syntax checks

Double-check all Mermaid syntax before writing the file.

### Quotation marks in edge labels

Bad — missing quotations:

```
CliApp -->|"initialize()"| CliChat
```

Good — quotations included:

```
CliApp -->|"initialize()"| CliChat
```

### Avoid subgraph self-references that create cycles

Bad — the subgraph node ID reuses the subgraph ID, causing a rendering loop:

```
subgraph Chat["Chat Layer"]
        Chat["Chat<br/>- Message Management<br/>- Tool Execution Loop<br/>- Response Processing"]
```

Good — use a distinct node ID inside the subgraph:

```
subgraph Chat["Chat Layer"]
        ChatNode["Chat<br/>- Message Management<br/>- Tool Execution Loop<br/>- Response Processing"]
```
