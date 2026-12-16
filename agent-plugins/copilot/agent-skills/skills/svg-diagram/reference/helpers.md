# svgkit reference

## Contents
- Setup
- Palette `C`
- `Diagram`: canvas and output
- Primitives: text, lines, rect, box, note, arrow, curve, path, label, band, code, raw
- `sequence()`
- `lane()`
- `flow()`
- Layout helpers: `text_width`, `max_chars`
- Patterns: fan-out, lanes, before/after, code to structure, phases

## Setup

```python
import sys; sys.path.insert(0, "<skill dir>/scripts")   # the folder that holds SKILL.md
from svgkit import Diagram, sequence, lane, flow, C, max_chars, text_width
```

All methods return `self` (except `note` and `code`, which return their height), so calls can be chained:
`d.box(...).arrow(...)`. Coordinates are in px on the `viewBox`; y grows downwards; text `y` is the baseline.

## Palette `C`

| Pair | Use |
| --- | --- |
| `C.blue` / `C.blue_bg` | the main subject, Azure, "your" component |
| `C.green` / `C.green_bg` | results, success, workers, "after" |
| `C.amber` / `C.amber_bg` | inputs, sources of truth, notes, warnings |
| `C.purple` / `C.purple_bg` | external services, human steps (manual check) |
| `C.red` / `C.red_bg` | failures, "before", security boundaries |
| `C.cyan` / `C.cyan_bg` | a second technology or tool |
| `C.slate` | neutral arrows and borders |
| `C.grey` | ghost elements ("same as above", second instance) with `dash=True` |
| `C.muted` | secondary notes |
| `C.ink`, `C.text`, `C.bg` | title, body text, canvas |
| `C.code_bg`, `C.code_fg` | dark code panel |

One colour per meaning across the whole document. Never rely on colour alone: label the element too.

## Diagram

```python
d = Diagram(id, width=780, height=400, title=None, aria=None, caption=None, background=True)
```
- `id`: unique per page (letters, digits, `-`, `_`); prefixes marker ids, so several SVGs can share a page.
- `title`: drawn centred at y=22, 13.5 px bold. Start content at y≥34.
- `aria`: accessible name (defaults to the title). `caption`: used by `figure()`.
- Output: `d.svg(standalone=False)`, `d.figure(cls="mmd")`, `d.save(path)` (validates XML first).

## Primitives

| Call | Draws |
| --- | --- |
| `text(x, y, s, color=C.text, size=10.5, anchor="start", bold=False, mono=False, italic=False)` | one line; `anchor` is `start`, `middle` or `end`; `mono=True` keeps spaces |
| `lines(x, y, ["a", "b"], color, size, anchor, step=None)` | stacked lines, step 1.35 em by default |
| `rect(x, y, w, h, stroke, fill, rx=7, dash=False, width=1.4, opacity=None)` | plain rectangle; `opacity<1` marks a highlight region (the checker ignores it as a container) |
| `box(x, y, w, h, title, lines=(), color, fill, dash=False, title_size=12, size=10.5, align="middle")` | rounded box: bold title at y+19, lines from y+36 every 14 px; a title-only box is centred vertically |
| `note(cx, y, w, ["line"], color=C.amber)` | sticky note centred on `cx`; returns its height (8 + 14 per line) |
| `arrow([(x1,y1), (x2,y2), ...], color=C.slate, dash=False, width=1.6, head=True)` | straight segments; the head is on the last point; use 3 points for an elbow |
| `curve(start, c1, c2, end, ...)` | cubic Bezier, to route around boxes and labels |
| `path(d, ...)` | any SVG path data with the arrowhead |
| `label(x, y, "line1\nline2", color, size=10.5, anchor="middle")` | text on an arrow; extra lines stack upwards from `y` (1.3 em apart) |
| `band(y, "phase")` | full-width separator with a small-caps caption on a background, so lifelines don't cut through it |
| `code(x, y, w, rows, size=11.5, step=17)` | dark panel; `rows` = strings or `(text, colour)`; returns its height |
| `raw("<svg markup>")` | escape hatch for anything else |

Arrowheads stop exactly on the given point: end arrows 2 px before a box edge (`y_top - 2`) so the head isn't hidden under the border.

## sequence()

```python
d = sequence(id, title, participants, steps, height, width=780, caption=None)
participants = [(key, x, name, subtitle, colour, box_width), ...]
steps = [
  ("msg",  y, from_key, to_key, "label\nsecond line", colour, dashed),  # dashed=True for replies
  ("self", y, key, "label", colour),
  ("note", y, key, width, ["line 1", "line 2"], colour),
  ("band", y, "PHASE"),
  ("raw",  "<svg markup>"),   # e.g. a translucent boundary: <rect ... opacity=".55"/>
]
```
- Participant boxes sit at y=34-76; lifelines run to `height-14`. First message at y≈104.
- Spacing: ≥34 px between messages, +14 px per extra label line, and ≥14 px between a note's bottom (y + 8 + 14·lines) and the next label's top line.
- Put participants far enough apart that each label fits its span: `text_width(label, 10.8) < |x2 - x1| - 20`; otherwise split the label with `\n` or move the participants.
- 2-5 participants on 780 px. More than 5: split the diagram.

## lane()

```python
bottom = lane(d, y, "LANE TITLE", [(title, [lines], colour, fill), ...], color=C.blue, x0=15, w=142, gap=10, h=70)
```
Draws the lane title at `y` and a row of boxes joined by arrows at `y+10`. Five boxes of 142 px with 10 px gaps fill 780 px. Leave ~40 px between lanes for side inputs (`box` + `arrow` up into the first step).

## flow()

```python
d = flow(id, title, items, caption=None, width=780, top=40)
items = [
  dict(kind="start", title="Input: version", lines=["default 1.10.1"]),
  dict(kind="dec", title="Runner is Linux X64?", lines=["RUNNER_OS / RUNNER_ARCH"], down="yes",
       branch=("right", "fail", "no", "exit 1", ["unsupported runner"])),
  dict(kind="proc", title="Download", lines=["curl -f"]),
  dict(kind="ok", title="Installed", lines=["output: version"]),
]
d.save("diagrams/install.svg")
```
A flowchart laid out for you: one main column (x 226-526) top to bottom, boxes sized from their line count, arrows between them. No coordinates.

| Key | Meaning |
| --- | --- |
| `kind` | `start` (slate), `proc` (blue), `dec` (amber decision), `ok` (green), `warn` (amber), `fail` (red) |
| `title`, `lines` | box title and up to ~5 lines; keep lines within `max_chars(300)` |
| `down` | label on the arrow to the next step (`"yes"`, `"no"`) |
| `branch` | `(side, kind, label, title, lines[, rejoin])`: a side box beside the step. `"right"` for failures (`exit 1`), `"left"` for other outcomes. `rejoin=True` draws a dashed path from the side box into the **next** step, so use it only when the flow really continues there |

Right boxes are 166 px wide, left boxes 170 px: keep their lines short (~25 characters). `flow()` returns the `Diagram`, so extra elements can be added before `save()`. For layouts that don't fit one column (parallel paths, loops), use `box` and `arrow` directly.

## Layout helpers

- `text_width(s, size, mono=False, bold=False)`: estimated px width (0.56 em per char, 0.62 bold, 0.61 mono).
- `max_chars(width, size=10.5, pad=16, bold=False)`: characters that fit on one line of a box. Box titles are bold: size them with `max_chars(w, 12, bold=True)`.

They are estimates (fonts differ by OS): keep ~15% slack and let `check_svg.py` measure the real thing.

## Patterns

**Fan-out (architecture):** source box on top, children in a row below, one arrow per child from the parent's bottom edge; ghost copy (`C.grey`, `dash=True`) for "the same again". Labels for arrows go beside the arrow, never between two diverging arrows. See `examples/flow_architecture.py`.

**Lanes (report → check → fix):**
```python
lane(d, 46, "TAGS: ...", [("1 Report pipeline", ["Resource Graph"], C.blue, C.white),
                          ("2 Report", ["wrong tags"], C.blue, C.white),
                          ("3 Manual check", ["engineer"], C.purple, C.purple_bg),
                          ("4 Remediation", ["PowerShell"], C.green, C.green_bg),
                          ("5 Evidence", ["on the ticket"], C.green, C.green_bg)])
d.box(15, 142, 294, 30, "compared with ServiceNow", [], C.amber, C.amber_bg)
d.arrow([(86, 142), (86, 128)], C.amber)
```

**Before / after:** two panels of equal size (`rect` at x=10 and x=395, width 375), identical layout inside, only the differing part changes colour (red before, green after). Same element = same coordinates in both panels.

**Code to structure:** `code()` panel on the left (≤ 50 % width), boxes on the right, one arrow per mapping from the code line's y to the box. Keep code rows ≤ 45 characters at 11.5 px in a 380 px panel.

**Phases:** `band()` at the top of each phase; elements of a phase stay between its band and the next.
