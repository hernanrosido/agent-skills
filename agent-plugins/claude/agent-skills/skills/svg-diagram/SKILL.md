---
name: svg-diagram
description: Draw architecture, flow, pipeline, before/after and sequence diagrams as hand-laid-out SVG with a small Python helper library, then validate the file, render it to PNG and inspect the image to fix overlapping or clipped labels. Use when asked for a diagram, flowchart, sequence diagram, or architecture or pipeline drawing as SVG (for an HTML page, a README or documentation), or to fix glitches in an existing SVG diagram.
disable-model-invocation: false
user-invokable: true
argument-hint: "[what to draw] [output path]"
allowed-tools: Read, Write, Edit, Bash(python3:*), Bash(mkdir:*)
---

# Drawing SVG diagrams

Diagrams are written as SVG with explicit coordinates: every box, arrow and label is placed by a short Python script that uses `scripts/svgkit.py`. The script is the source; the `.svg` is the output. This gives sharp, small, diffable diagrams whose text is real text, and the script can be edited later.

Never deliver a diagram you haven't rendered and looked at. Most defects (labels crossing arrows, text overflowing a box, a note touching a label) are invisible in the code and obvious in the image.

## Workflow

Copy this checklist and tick it off:

```
- [ ] 1. Plan: message, diagram type, elements, canvas
- [ ] 2. Write the generator script with svgkit
- [ ] 3. Generate the SVG
- [ ] 4. Run check_svg.py (validation + geometry + PNG)
- [ ] 5. Open the PNG and review it
- [ ] 6. Fix and repeat 3-5 until clean (max 3 rounds)
- [ ] 7. Deliver: standalone .svg, inline <figure>, or Markdown link
```

### 1. Plan

- Write the one sentence the reader should take away; it becomes the caption. One diagram, one idea.
- Pick the type and its helpers (table below). List every element (boxes, participants, messages) before drawing.
- Canvas: 780 px wide (fits a content column; scales down with `viewBox`). Height = whatever the content needs.
- Lay out on a grid: columns at fixed x, rows at fixed y, 10-16 px gaps. Main flow top-to-bottom or left-to-right; time always runs downwards in sequence diagrams.
- Size boxes from their text: `max_chars(width, size)` tells how many characters fit; split longer text into lines instead of shrinking the font.

### 2-3. Write and generate

Put the script next to the output (for example `diagrams/src/<name>.py` → `diagrams/<name>.svg`) and import the kit:

```python
import sys; sys.path.insert(0, "${CLAUDE_SKILL_DIR}/scripts")
from svgkit import Diagram, sequence, lane, flow, C
```

**Scripts committed to a repository** must not hard-code that path: it contains the plugin's version folder, which changes on every update. Read it from `SVGKIT_DIR` instead, and set the variable when you run the script:

```python
import os, sys
sys.path.insert(0, os.environ.get("SVGKIT_DIR") or sys.exit("Set SVGKIT_DIR to the svg-diagram skill's scripts folder"))
from svgkit import flow, C
```

```bash
SVGKIT_DIR="${CLAUDE_SKILL_DIR}/scripts" python3 diagrams/src/<name>.py
```

Never copy `svgkit.py` or a layout helper into the project: if a diagram type needs a reusable layout, it belongs in `svgkit.py`.


| Diagram type | Helpers | Example |
| --- | --- | --- |
| Architecture, fan-out, components | `Diagram.box`, `arrow`, `curve`, `lines`, `label` | `examples/flow_architecture.py` |
| Flowchart: steps, decisions, exits (an action's or script's logic) | `flow()` with a list of steps: no coordinates, side branches for failures | `examples/flowchart_install.py` |
| Pipeline with stages / swim lanes | `lane()` per lane, `box` for side inputs | see reference/helpers.md |
| Sequence (who calls whom, in order) | `sequence()` with `msg`, `note`, `self`, `band` steps | `examples/sequence_agent.py` |
| Before / after, two options | two panels with `rect` + `box`, same layout in both | see reference/helpers.md |
| Data or code becoming structure | `code()` panel + arrows to boxes | see reference/helpers.md |
| Phases of a process | `band()` separators + boxes/messages | see reference/helpers.md |

Full API, colours and patterns: [reference/helpers.md](reference/helpers.md).
Layout numbers and the catalogue of glitches with fixes: [reference/layout-and-glitches.md](reference/layout-and-glitches.md).

Rules the kit already enforces: unique marker ids per diagram (`Diagram(id=...)` prefixes them), escaped text, whitespace preserved in code text, centred titles in title-only boxes, XML validated on `save()`.

### 4. Validate and render

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/check_svg.py diagrams/<name>.svg --png diagrams/<name>.png
# a diagram inline in an HTML page:
python3 ${CLAUDE_SKILL_DIR}/scripts/check_svg.py page.html --aria "<aria-label of the svg>"
```

It reports: malformed XML, duplicate ids, missing markers, no `viewBox`, glyphs that render badly (circled numbers above 9), collapsed spaces; and, with Playwright, real text geometry from `getBBox()`: text outside the canvas, text overflowing or touching its box border, text crossing another box's border, text overlapping text, boxes touching the border of the panel around them. Exit code 1 means issues. Then it writes a 2x PNG.

If Playwright is missing it falls back to a Chrome binary, `cairosvg` or `rsvg-convert` for the PNG (no geometry). To get the full check: `pip install playwright==1.66.1 && playwright install chromium`. On Linux, if Chromium fails with a missing `libnss3.so` or `libnspr4.so`, run `playwright install-deps chromium` (needs sudo) or ask the user to.

### 5. Visual review

Open the PNG with the Read tool (it displays images) and look at what was actually rendered. Check, in this order:

1. **Arrows crossing text or boxes**: the geometry check can't see this one. Re-route with `curve()` or an elbow `arrow()`, or move the label.
2. **Text**: nothing overflows, clips at the edge, or touches another label, note or box border.
3. **Arrowheads** visible and pointing at the right element; replies dashed in sequence diagrams.
4. **Alignment**: boxes in a row share y; columns share x; equal gaps; titles centred.
5. **Reading order**: the eye follows the numbers (①②③) and the main flow without jumping.
6. **Consistency**: names, numbers and colours match the surrounding text and other diagrams.
7. **Glyphs**: no tofu boxes or tiny symbols.

Describe each defect precisely ("label ③ touches the note above it by ~2 px") before fixing it.

### 6. Fix and repeat

Change coordinates in the script, never the generated SVG. Regenerate, re-run the check, look again. Stop after 3 rounds and tell the user what is still imperfect.

### 7. Deliver

- **Standalone file**: `d.save(path)` (explicit width/height, XML declaration). Works in browsers, image viewers, and Markdown as an image link.
- **Inline in HTML**: `d.figure()` returns `<figure>` + `<svg role="img" aria-label>` + `<figcaption>`; the SVG scales with `width:100%`.
- **Markdown on GitHub/GitLab**: inline `<svg>` is stripped from Markdown; save the file and link it: `![Alt text](diagrams/name.svg)`. If the user wants diagrams they can edit as text in the repo, offer Mermaid instead (`sequenceDiagram`, `flowchart`).
- Give the source script path along with the diagram, so later edits start from it.

## Files

- `scripts/svgkit.py`: the helper library (import it; don't copy it into the project unless asked).
- `scripts/check_svg.py`: validation, geometry check and PNG render (run it).
- `examples/flow_architecture.py`, `examples/sequence_agent.py`, `examples/flowchart_install.py`: complete, checked examples to start from.
- `reference/helpers.md`: API reference and patterns per diagram type.
- `reference/layout-and-glitches.md`: spacing and typography numbers, colour meaning, glitch catalogue.
