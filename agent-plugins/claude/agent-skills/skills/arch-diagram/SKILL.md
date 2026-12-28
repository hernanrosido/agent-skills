---
name: arch-diagram
description: Create architecture diagrams from a description using the Python `diagrams` library. Generates a Python script plus PNG and SVG images, visually checks the rendered PNG before delivering, and sets up a hook to auto-rebuild on edits. Use when asked to create, draw, or visualize an architecture or system diagram.
disable-model-invocation: false
user-invokable: true
argument-hint: "[img-folder]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# Architecture Diagram Builder

Generate an architecture diagram as a Python script using the `diagrams` library, render it to PNG and SVG, then look at the rendered image and fix what is wrong before delivering it.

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

Write the script following this exact template. Copy everything above `with Diagram(` verbatim, plus the two closing calls, and change only `OUT`, the icon imports and (if the QA gate requires it) `ROUTING`. Do not set font sizes anywhere else:

```python
#!/usr/bin/env python3
"""
Generates <name>.png and <name>.svg — <one-line description>.

    pip install diagrams
    apt install graphviz   # or: brew install graphviz
    python <relative-path-to-script>.py
"""
import base64
import json
import re
import sys
from pathlib import Path

from diagrams import Cluster, Diagram, Edge, Node
from diagrams.<provider>.<module> import <Node>, ...

OUT = Path(__file__).parent / "<name>"

# Routing: "ortho" (elbow connectors, preferred) or "polyline" (straight segments, fallback).
ROUTING = "ortho"

# Every font size is a fixed proportion of the icon box (diagrams draws icons in a 1.4 in box).
ICON_PT = 1.4 * 72
FONT = {k: str(round(ICON_PT * r)) for k, r in
        {"node": 0.17, "edge": 0.15, "cluster": 0.19, "title": 0.28}.items()}
CLUSTER = {"fontsize": FONT["cluster"], "margin": "24", "labelloc": "b"}
LINE_IN = int(FONT["node"]) * 1.2 / 72  # height of one node-label line, in inches

_node_init = Node.__init__


def _fit_label(self, label="", *, nodeid=None, **attrs):
    """Size icon nodes to icon + label lines (the library assumes 13pt text)."""
    if self._icon:
        attrs.setdefault("height", str(round(1.4 + 0.1 + (label.count("\n") + 1) * LINE_IN, 2)))
    _node_init(self, label, nodeid=nodeid, **attrs)


Node.__init__ = _fit_label


class Frame(Cluster):
    """Invisible outer cluster that carries the signature bottom-right."""

    def __init__(self):
        super().__init__("Powered by Agent Skills · @hernanrosido", graph_attr={
            "pencolor": "transparent", "bgcolor": "transparent",
            "labelloc": "b", "labeljust": "r", "fontsize": FONT["node"], "margin": "4",
        })
        self.depth = -1  # keep the standard colours for the real clusters inside


def link(src, dst, label="", **attrs):
    """src -> dst (dst may be a list). With ortho routing the label becomes a text
    node on the line, so edges stay elbow-shaped and labels cannot drift."""
    targets = dst if isinstance(dst, list) else [dst]
    if ROUTING != "ortho" or not label:
        for t in targets:
            src >> Edge(label=label, **attrs) >> t
        return
    mid = Node(label, shape="plaintext", fixedsize="false", width="0", height="0",
               margin="0.06,0.03", fontsize=FONT["edge"])
    src >> Edge(arrowhead="none", **attrs) >> mid
    for t in targets:  # heavy weight: label lines up with its target, arrow enters straight
        mid >> Edge(weight="10", **attrs) >> t


def embed_svg_icons(svg_path: Path) -> None:
    """Inline icon PNGs as data URIs so the SVG renders outside this machine."""
    svg = svg_path.read_text()
    svg = re.sub(
        r'xlink:href="([^"]+\.png)"',
        lambda m: 'xlink:href="data:image/png;base64,'
        + base64.b64encode(Path(m.group(1)).read_bytes()).decode() + '"',
        svg,
    )
    svg_path.write_text(svg)


def check_layout(diagram, gap=int(FONT["edge"])) -> None:
    """Exit 1 if a connector runs along a cluster border (closer than `gap` pt),
    crosses a cluster title, or starts/ends on a node's label text.
    Uses Graphviz's own layout coordinates (points)."""
    layout = json.loads(diagram.dot.pipe(format="json", quiet=True))
    objs = layout["objects"]
    boxes = []
    for o in objs:
        if o["name"].startswith("cluster") and o.get("label") != "Powered by Agent Skills · @hernanrosido":
            x0, y0, x1, y1 = map(float, o["bb"].split(","))
            lx, ly = map(float, o["lp"].split(","))
            hw, hh = float(o["lwidth"]) * 36, float(o["lheight"]) * 36
            boxes.append((o["label"], (x0, y0, x1, y1), (lx - hw, ly - hh, lx + hw, ly + hh)))
    problems = set()
    for e in layout.get("edges", []):
        pts = [p for d in e.get("_draw_", []) if d["op"] in "bB" for p in d["points"]]
        name = f'{objs[e["tail"]]["label"]!r} -> {objs[e["head"]]["label"]!r}'.replace("\\n", " ")
        for (ex, ey), node in ((pts[0], objs[e["tail"]]), (pts[-1], objs[e["head"]])):
            if "_ldraw_" not in node or node.get("shape") == "plaintext":
                continue
            half = float(node["width"]) * 36
            size = 0
            for d in node["_ldraw_"]:
                size = d.get("size", size)
                if d["op"] == "T" and half - d["width"] / 2 < gap / 2 \
                        and d["pt"][1] - size * 0.3 <= ey <= d["pt"][1] + size * 0.9:
                    problems.add(f"{name} touches the label of {node['label']!r}".replace("\\n", " "))
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if abs(ax - bx) + abs(ay - by) < gap:  # endpoints / control points, not a run
                continue
            for cluster, (x0, y0, x1, y1), (tx0, ty0, tx1, ty1) in boxes:
                if abs(ay - by) < 1 and min(ax, bx) < x1 and max(ax, bx) > x0 \
                        and any(abs(ay - v) < gap for v in (y0, y1)):
                    problems.add(f"{name} runs along the border of cluster {cluster!r}")
                if abs(ax - bx) < 1 and min(ay, by) < y1 and max(ay, by) > y0 \
                        and any(abs(ax - v) < gap for v in (x0, x1)):
                    problems.add(f"{name} runs along the border of cluster {cluster!r}")
                if min(ax, bx) <= tx1 and max(ax, bx) >= tx0 and min(ay, by) <= ty1 and max(ay, by) >= ty0:
                    problems.add(f"{name} crosses the title of cluster {cluster!r}")
    if problems:
        print("Layout check failed:\n  " + "\n  ".join(sorted(problems)), file=sys.stderr)
        sys.exit(1)


with Diagram(
    "<Descriptive Title>",
    filename=str(OUT),
    outformat=["png", "svg"],
    graph_attr={
        "fontsize": FONT["title"],
        "labelloc": "t",
        "labeljust": "c",
        "splines": ROUTING,
        "pad": "0.5",
        "ranksep": "0.7" if ROUTING == "ortho" else "1.4",
        "nodesep": "0.8",
        "dpi": "150",
    },
    node_attr={"fontsize": FONT["node"], "imagepos": "tc"},
    edge_attr={"fontsize": FONT["edge"]},
    show=False,
    direction="LR",
) as diag, Frame():
    with Cluster("...", graph_attr=CLUSTER):
        node_a = NodeClass("Service\nshort name")
        node_b = NodeClass("Service\nshort name")
        link(node_a, node_b, "action")  # both ends in this cluster -> declare it here

    node_c = NodeClass("Service\nshort name")
    link(node_a, node_c, "secondary", style="dashed", color="gray")
    link(node_b, [node_c, node_d], "fan-out")  # one shared label, two elbows

embed_svg_icons(OUT.with_suffix(".svg"))
check_layout(diag)
```

What the template does (do not "fix" these back):
- **Title top-centre, signature bottom-right**: the diagram name is the graph label (`labelloc="t"`, `labeljust="c"`). Graphviz allows only one graph label, so the signature lives on the invisible `Frame` cluster that wraps everything. Every node and cluster goes inside `Frame()`.
- **Proportional fonts**: node, edge, cluster and title sizes are fixed ratios of the icon box (17 / 15 / 19 / 28 % of 1.4 in). Never edit a single size. If text looks small, the diagram is too large: prune it. Only if the user asks for different proportions, change the ratios together.
- **Icon on top, label below, no gap**: `imagepos="tc"` pins the icon to the top of its node, and `_fit_label` sizes each node to icon + label lines. The library's own sizing assumes 13pt text, so without it labels overlap icons or float far below them.
- **Elbow connectors with inline labels**: Graphviz `ortho` routing cannot place edge labels (they drift away or land on other lines). `link()` turns each label into a small text node on the line, so the connector stays elbow-shaped and the label sits inside it. The label → target segment is weighted so the label lines up with its target: the arrow enters straight, at the icon, and any elbow happens before the label. Fan-out (`dst` as a list) shares one label.
- **Automated layout check**: `check_layout()` reads Graphviz's own layout coordinates. It exits 1, listing each problem, when a connector runs along a cluster border (closer than the edge font size), crosses a cluster title, or starts/ends on a node's label text. The PostToolUse hook reports that exit as a failed build, so a defective layout never goes unnoticed.
- **No `size` / `ratio`**: they shrink the whole drawing, fonts included. The diagram takes its natural size; `dpi="150"` keeps it crisp.
- **Self-contained SVG**: Graphviz writes icons into the SVG as absolute paths to the local `diagrams` install. `embed_svg_icons` inlines them so the SVG works on documentation sites.

**Routing policy:**
1. Always start with `ROUTING = "ortho"` (elbow connectors).
2. Switch to `ROUTING = "polyline"` (straight segments, labels placed by Graphviz) only when ortho is not possible: Graphviz errors or hangs on it, or the visual QA gate still fails on routing after **2** ortho attempts (lines through icons or text, ambiguous overlapping segments). It is a one-line change; `link()` adapts.
3. Routing is global; Graphviz cannot mix elbow and straight edges in one diagram.

**Label rules:**
- Every edge goes through `link()`. Never write `>> Edge(...) >>` directly, and never use `xlabel=`.
- Declare a `link()` inside the `with Cluster(...)` block when **both** ends are in that cluster, so its label node stays inside the cluster. Otherwise declare it after the clusters.
- Node labels: at most **3 lines** of about **10 characters** each, so no line is wider than the icon. A line as wide as the icon is where connectors start or end on words, and `check_layout()` will flag it. Start with the service name (`Lambda`, `ECR`, `IAM role`) and keep the resource name short (`tlsacm`, not `otw-use1-prd-ldf-base-tlsacm`). If the full name matters, break it at hyphens, keeping each hyphen on the first line.
- Edge labels: 1–3 words; use `\n` instead of one long line.

**Layout rules:**
- `direction="LR"` — left-to-right flow unless the user requests otherwise
- Use `Cluster(..., graph_attr=CLUSTER)` to group logically related nodes with a shared bounding box
- `link(a, b)` puts b in the column after a; `link(a, [b, c])` puts b and c in the same column
- **Sequential steps inside one cluster** (CI jobs, pipeline stages) should be `link(step1, step2, constraint="false")`, without a label. This stacks them in one column in run order. Number the steps in their labels (`1. validate`). Chaining them left-to-right instead pushes every other cluster above or below.
- Several sources hitting the same target with the same meaning (e.g. every CI job assuming one role) become **one** edge with a qualifying label (`"OIDC\n(all jobs)"`), not N parallel edges
- `style="dashed", color="gray"` for supporting / read-only flows
- Node order within a column is decided by Graphviz to reduce crossings, so declaration order is only a hint. If a node lands in a confusing spot, remove a tertiary edge or put it in its own small cluster.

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

### 4. Ensure the Hook is Set Up

Check whether `.claude/hooks/build-arch-diagram.py` exists at the project root.

**If missing, or if it is the older version that matches scripts with a regex (no `DIAGRAM_DIRS` line)**, write it with exactly this content:

```python
#!/usr/bin/env python3
"""PostToolUse hook: re-render a diagram when a script in an allowed folder is written or edited.

Only runs scripts that sit directly inside one of DIAGRAM_DIRS (relative to the
project root, after resolving symlinks and ..) and that import the diagrams library.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

DIAGRAM_DIRS = ["img"]  # add custom output folders here, relative to the project root

data = json.load(sys.stdin)
file_path = data.get("tool_input", {}).get("file_path", "")
root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd", "")
if not file_path or not root:
    sys.exit(0)

root = Path(root).resolve()
script = Path(file_path)
if not script.is_absolute():
    script = root / script
script = script.resolve()

allowed = {(root / d).resolve() for d in DIAGRAM_DIRS}
if script.suffix != ".py" or script.parent not in allowed or not script.is_file():
    sys.exit(0)
if "from diagrams import" not in script.read_text(errors="ignore"):
    sys.exit(0)

try:
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=script.parent,
        capture_output=True,
        text=True,
        timeout=55,
    )
except subprocess.TimeoutExpired:
    print(f"Diagram build timed out: {script}", file=sys.stderr)
    sys.exit(2)

if result.returncode != 0:
    print(result.stderr or result.stdout, file=sys.stderr)
    sys.exit(2)
```

If the diagram is written somewhere other than `img/` at the repository root (a custom folder from Argument (via `$ARGUMENTS`) or the user), add that folder's path relative to the project root to `DIAGRAM_DIRS` (e.g. `["img", "services/api/img"]`). Do not widen the check in any other way — no wildcards, no parent folders, no regexes.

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

### 5. Verify Dependencies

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

### 6. Run the Script

The PostToolUse hook fires automatically after the Write/Edit that saved the script. On first run (hook not yet active), invoke manually:

```bash
python3 <path-to-script>.py
```

Confirm both `<name>.png` and `<name>.svg` exist at the expected path, and that the SVG has no local file references left:

```bash
grep -c 'xlink:href="/' <path-to-name>.svg   # must print 0
```

If the script exits with `Layout check failed:`, the images were still written, but the layout has defects. Do not deliver it: fix each listed problem using the table in step 7, re-run, and repeat until the check passes. That loop counts toward step 7's attempt limit.

For any other failure, show the full error output and diagnose — common causes are wrong import paths (check the icon name against `python3 -c "from diagrams.aws.compute import <Name>"`), missing dependencies, or a layout constraint that produces an empty graph.

### 7. Visual QA Gate (Mandatory — look at the image)

The script's `check_layout()` must pass first (step 6). It catches geometric defects a glance can miss, but it does not judge legibility or meaning, so the visual check is still mandatory.

Do not grade the diagram from the script. Open `<name>.png` with the Read tool — it displays images — and inspect what was actually rendered.

Check the rendered image against every item:

1. **Legibility**: node, edge and cluster text is readable at the size the image is shown, without zooming. If text looks small, the diagram is too large: prune edges or nodes. Do not change individual font sizes.
2. **Routing**: connectors are elbows (or straight segments in the polyline fallback). No line passes through an icon or across any text, no edge loops around the outside of the diagram, and crossings are few.
3. **Edge labels**: every edge label sits inline on its own connector; none overlaps another label or a cluster title.
4. **Arrowheads**: each arrowhead visibly ends at its target node, at the icon or the edge of its label block, never on top of label text.
5. **Cluster boundaries**: no node label, icon or edge label spills over a cluster border. No connector runs along a cluster border or title: a line close to a group's edge looks like it belongs to that group.
6. **No clipping**: no truncated node text, no label cut off at the image edge.
7. **Title and signature**: the title is centred at the top; "Powered by Agent Skills · @hernanrosido" is at the bottom right; neither is overlapped.

For each failed item, name the problem and its location, apply the matching fix, re-render, and look at the image again:

| Problem | Fix |
|---------|-----|
| `runs along the border of cluster` | Move the target node into its own small cluster, or declare the `link()` inside the cluster that holds both ends; if the edge is non-core, remove it |
| `crosses the title of cluster` | Same as above; a connector should cross a cluster border only where it enters or leaves that cluster |
| `touches the label of` | Shorten that node's label lines (≤ 10 chars) so no line is as wide as the icon |
| Text too small | Remove non-core nodes/edges; merge parallel edges; split into two diagrams |
| Edge label detached from its line | Make sure the edge uses `link()`; no `Edge(label=...)` or `xlabel=` |
| Arrowhead or line on label text | Shorten node labels to ≤ 12 chars × ≤ 3 lines; remove or merge the offending edge |
| Connector along a cluster title / through a cluster | Put the target node in its own small cluster; declare the `link()` inside the right cluster |
| Other clusters pushed above/below a long chain | Stack the chain's steps with `link(a, b, constraint="false")` |
| Nodes in a confusing order | Drop a tertiary edge (it pulls nodes toward its target); number sequential steps |
| Ortho still failing after 2 attempts | Switch to `ROUTING = "polyline"` (see Routing policy) |
| Label over a cluster border | Wrap the label; raise the cluster `margin` |

Repeat for at most **3** render-and-look cycles. If problems remain after that, deliver the diagram and list the remaining issues to the user — never claim it passed a check it did not pass.

When delivering, report both output paths (`.png` for READMEs and previews, `.svg` for documentation sites) and a one-line summary of what the visual check found and fixed.
