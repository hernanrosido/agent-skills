---
name: arch-diagram
description: Create architecture diagrams from a description using the Python `diagrams` library. Generates a Python script and PNG image, and sets up a hook to auto-rebuild on edits. Use when asked to create, draw, or visualize an architecture or system diagram.
disable-model-invocation: false
user-invokable: true
argument-hint: "[img-folder]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# Architecture Diagram Builder

Generate an architecture diagram as a Python script using the `diagrams` library, then render it to PNG.

## Arguments

Argument (via `$ARGUMENTS`) — optional. Either:
- A target directory path (overrides the default `img/` location)
- A short description hint to complement the user's last message

If omitted, save to `img/` at the repository root and use the user's conversation message as the description.

## Workflow

### 0. Default Output Contract (Simple Infra Mode)

Unless the user explicitly asks for detailed or expanded coverage, start in **simple infra mode**.

Simple infra mode hard limits:
- Maximum 10 nodes
- Maximum 8 edges
- No secondary/supporting flows (including dashed edges) unless explicitly requested
- Focus only on first-class infra and delivery elements

If the architecture includes both bootstrap and CI/CD behavior, keep both but simplify each lane to its core entities.

### 1. Understand the Architecture

Read the user's description carefully. If it refers to existing code or is vague, explore the codebase to gather enough detail about:
- Components and services involved
- Data flow and dependencies
- Logical groupings (clusters / sub-systems)
- Cloud provider(s) in use (AWS, Azure, GCP, on-prem)

When bootstrap/setup activity and recurring automation are both present, explicitly classify each component as:
- One-time bootstrap/setup ownership
- Recurring CI/CD or runtime flow

Do not let recurring automation appear to create bootstrap-owned identity or foundational resources unless the user explicitly states that behavior.

### 2. Map to `diagrams` Icons

Pick icons from the appropriate `diagrams` sub-module:

| Provider | Module prefix |
|----------|--------------|
| AWS | `diagrams.aws.*` |
| Azure | `diagrams.azure.*` |
| GCP | `diagrams.gcp.*` |
| On-prem / generic | `diagrams.onprem.*`, `diagrams.generic.*` |

Common sub-modules to import from:

```
diagrams.aws.compute       — Lambda, EC2, ECR, ECS, EKS
diagrams.aws.network       — Route53, ELB, VPC, CloudFront
diagrams.aws.security      — IAM, ACM, SecretsManager, KMS
diagrams.aws.storage       — S3, EBS, EFS
diagrams.aws.database      — RDS, Dynamodb, ElastiCache
diagrams.aws.integration   — SQS, SNS, Eventbridge, StepFunctions
diagrams.aws.management    — Cloudformation, Cloudwatch, SSM
diagrams.azure.compute     — FunctionApps, VM, AKS
diagrams.azure.security    — KeyVaults
diagrams.azure.network     — DNSZones, LoadBalancers
diagrams.azure.monitor     — ApplicationInsights, LogAnalyticsWorkspaces
diagrams.onprem.ci         — GithubActions, Jenkins
diagrams.onprem.vcs        — Github, Gitlab
diagrams.onprem.compute    — Server
```

Do not use text-only placeholders for first-class operational nodes. Use icon-backed nodes for at least:
- Bootstrap/setup operation
- Deploy workflow/action runner
- Identity/security principal
- State/backend storage
- Core platform resources

### 3. Write the Python Script

**Output directory**: `img/` at the repo root by default; use the path from Argument (via `$ARGUMENTS`) or the user's message if specified. Create the directory if it does not exist.

**File name**: snake_case based on the diagram subject (e.g. `arch.py`, `arch_cicd.py`, `arch_azure.py`).

Write the script following this exact template — do not deviate from the `OUT` path pattern or `graph_attr` keys:

```python
#!/usr/bin/env python3
"""
Generates <name>.png — <one-line description>.

    pip install diagrams
    apt install graphviz   # or: brew install graphviz
    python <relative-path-to-script>.py
"""
from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.<provider>.<module> import <Node>, ...

OUT = str(Path(__file__).parent / "<name>")

with Diagram(
    "<Descriptive Title>",
    filename=OUT,
    outformat="png",
    graph_attr={
        "fontsize": "16",
        "pad": "0.75",
        "ranksep": "2.0",
        "nodesep": "0.5",
        "size": "16,9",
        "ratio": "fill",
        "dpi": "120",
        "label": "Powered by Hernan Rosido Tech",
        "labelloc": "b",
        "labeljust": "r",
    },
    node_attr={"fontsize": "10"},
    edge_attr={"fontsize": "9"},
    show=False,
    direction="LR",
):
    # Clusters and nodes
    with Cluster("..."):
        node_a = NodeClass("label\nsecond line")

    # Edges
    node_a >> Edge(label="action") >> node_b
    node_a >> Edge(label="secondary", style="dashed", color="gray") >> node_c
```

**Layout rules:**
- `direction="LR"` — left-to-right flow unless the user requests otherwise
- Use `Cluster(...)` to group logically related nodes with a shared bounding box
- Chain `>>` edges to control column ordering; parallel `>> [B, C]` puts B and C in the same rank
- `Edge(style="dashed", color="gray")` for supporting / read-only flows
- Multi-line node labels use `\n`
- `constraint="false"` on an edge keeps rank intact when cross-connecting distant nodes

**Lane rules (default when bootstrap + recurring both exist):**
- Model two explicit lanes/clusters:
  - One-time setup lane
  - Recurring deploy/runtime lane
- Keep ownership boundaries unambiguous.
- Do not draw edges that imply recurring automation provisions bootstrap-owned identity/resources unless explicitly requested.

**Simplification pass (required before first output):**
- Remove non-core relations first (optional observers, tertiary read flows, decorative cross-links)
- Minimize bends and crossings by reducing edge count before changing spacing
- Tune spacing only after relation pruning

### 4. Readability QA Gate (Mandatory)

Before presenting any revision, verify:
- No text or icon sits outside cluster boundaries
- No clipped labels or truncated node text
- No obvious edge-label overlap
- Diagram remains legible at default image size

If any check fails, adjust layout and re-render before delivery.

### 5. Ensure the Hook is Set Up

Check whether `.claude/hooks/build-arch-diagram.py` exists at the project root.

**If missing**, create it with exactly this content:

```python
#!/usr/bin/env python3
"""PostToolUse hook: rebuild PNG when any img/*.py diagram script is written or edited."""
import json
import re
import subprocess
import sys

data = json.load(sys.stdin)
file_path = data.get("tool_input", {}).get("file_path", "")

if not re.search(r"img/[^/]+\.py$", file_path):
    sys.exit(0)

result = subprocess.run([sys.executable, file_path], capture_output=True, text=True)

if result.returncode != 0:
    print(result.stderr or result.stdout, file=sys.stderr)
    sys.exit(2)
```

**Then** check `.claude/settings.json`. If it does not already contain a `PostToolUse` hook that invokes `build-arch-diagram.py`, add this entry (merging into any existing `PostToolUse` array rather than overwriting):

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/build-arch-diagram.py",
            "timeout": 60,
            "statusMessage": "Building architecture diagram..."
          }
        ]
      }
    ]
  }
}
```

Skip this step if the hook entry is already present.

Hook robustness guidance:
- Prefer `${CLAUDE_PROJECT_DIR}` when available.
- If `${CLAUDE_PROJECT_DIR}` is unavailable in this environment, resolve the hook path from the workspace root.
- If neither path is resolvable, fail gracefully with a single clear warning and continue without repeated noisy errors.

### 6. Verify Dependencies

Run:

```bash
python3 -c "import diagrams" 2>/dev/null && echo "diagrams OK" || echo "MISSING: pip install diagrams"
which dot >/dev/null 2>&1 && echo "graphviz OK" || echo "MISSING: apt install graphviz  # macOS: brew install graphviz"
```

If `diagrams` is missing:
- Ask the user for confirmation before installing dependencies.
- Install Python dependencies in the active virtual environment only (never system-wide), for example:

```bash
python3 -m pip install diagrams
```

- Re-run the dependency check after installation.

If `graphviz` (`dot`) is missing:
- Ask the user for confirmation before installing it with the appropriate system package manager (`apt` on Linux, `brew` on macOS).
- Continue only after installation succeeds.

Do not silently stop when dependencies are missing. Always ask for confirmation and proceed with installation when approved.

### 7. Run the Script

The PostToolUse hook fires automatically after the Write/Edit that saved the script. On first run (hook not yet active), invoke manually:

```bash
python3 <path-to-script>.py
```

Confirm the PNG exists at the expected path. If generation failed, show the full error output and diagnose — common causes are wrong import paths (check the icon name against `python3 -c "from diagrams.aws.compute import <Name>"`), missing dependencies, or a layout constraint that produces an empty graph.
