# Layout numbers and glitch catalogue

## Contents
- Canvas and grid
- Typography
- Spacing
- Glitch catalogue (symptom → cause → fix)
- When the checker is wrong

## Canvas and grid

- Width 780 px, `viewBox="0 0 780 H"`; content margin 14-20 px; diagram title at y=22, content from y=34.
- Column positions fixed per diagram (e.g. x = 15, 167, 319, 471, 623 for five 142 px boxes).
- Rows fixed: boxes in one row share y and height.
- Gaps: 10-16 px between boxes in a row, ≥ 40 px between rows that have arrows (room for a label).

## Typography

| Element | Size | Weight | Colour |
| --- | --- | --- | --- |
| Diagram title | 13.5 | 700 | `C.ink` |
| Box title | 12 | 700 | box colour |
| Body, labels | 10.5 (10.8 for sequence labels) | 400 | `C.text` or the arrow's colour |
| Notes | 10.5 | 400 | `C.text` |
| Code | 11.5 mono | 400 | `C.code_fg` or syntax colours |

Never below 10 px: split text into lines or widen the box instead. Line step 14 px at 10.5 px (1.35 em); label lines 1.3 em.

## Spacing

- Text to box border: ≥ 8 px horizontally (`max_chars` uses 16 px total padding).
- Arrow end: 2 px before the target border, so the head is visible.
- Arrow label: 6 px above the arrow line (`label(x, y_line - 6, ...)`).
- Sequence: ≥ 34 px between messages; +14 px per extra label line; ≥ 14 px between a note and the next label.

## Glitch catalogue

| # | Symptom in the PNG | Cause | Fix |
| --- | --- | --- | --- |
| 1 | Arrow cuts through a label | label placed between two diverging arrows, or on the arrow's path | move the label beside a straight arrow; re-route with an elbow `arrow([(a),(b),(c)])` or `curve()` |
| 2 | Label longer than its arrow, spilling over lifelines or boxes | label wider than the span between participants | split with `\n`; move participants apart; shorten the wording |
| 3 | Label touches the note or box above | not enough vertical gap after a note | add 14 px; the checker reports "crosses a box border" |
| 4 | Two lines of a label overlap | line step smaller than ~1.25 em | `label()` uses 1.3 em; for custom text use `lines(step=14)` |
| 5 | Code indentation lost; extra spaces collapsed | SVG collapses whitespace by default | `text(..., mono=True)` or `code()` (adds `xml:space="preserve"` + `white-space:pre`) |
| 6 | ⑩, ⑪… render as tiny symbols or boxes | circled numbers above 9 are missing in many system fonts | use `(10)`, `(11)`; ①-⑨ are safe |
| 7 | Arrowheads disappear or take another diagram's colour | duplicate marker ids when several SVGs share an HTML page | give each `Diagram` a unique `id` (the kit prefixes markers with it) |
| 8 | Title stuck to the top of a box with no body | title positioned for a box with lines | `box()` centres title-only boxes; pass body text through `lines=`, not separate `text()` calls |
| 9 | Text cut at the left or right edge | `anchor="end"` near x=0 or `start` near the right edge | anchor towards the inside; keep 14 px margins |
| 10 | Long text overflows a box | box sized by eye | size with `max_chars()`; split lines; widen the column |
| 11 | Crossing connectors make the flow unreadable | elements ordered differently from the flow | reorder columns/rows so arrows run one way; use a ghost element instead of long back-arrows |
| 12 | `&`, `<` break the file or vanish | unescaped text in raw markup | use the kit's text functions (they escape); in `raw()` write `&amp;`, `&lt;` |
| 13 | Layout fine on one machine, overflowing on another | font metrics differ (Segoe UI, SF, Inter) | keep ~15 % slack; re-check after any font change |
| 14 | Diagram missing on GitHub | inline `<svg>` stripped from Markdown | save `.svg` and link it as an image, or use Mermaid |
| 15 | Translucent highlight reported as a box the text overflows | checker treated a region as a container | give highlight regions `opacity < 1` (the checker skips them) |
| 16 | Box title touches both side borders | bold title sized with the regular-text estimate (bold is ~12 % wider) | `max_chars(w, 12, bold=True)`; widen the box or shorten the title; the checker reports "touches its box border" |
| 17 | Box sits on the border of the panel around it | panel height computed without a bottom margin | keep ≥ 10 px between a panel's border and the boxes inside it; the checker reports "touches the border of the panel" |
| 18 | Arrow runs into a ghost or "no equivalent" box and out again | column arrows drawn through every row | skip arrows into the ghost; route an elbow `arrow()` around it through the panel margin |

## When the checker is wrong

The geometry check is strict on purpose. Accept a reported issue only after looking at the PNG:
- A label that intentionally spans a lifeline in a sequence diagram is fine (lifelines are lines, not boxes).
- Text placed over a decorative shape that isn't a `rect` isn't checked at all: review it visually.
- Lines (lifelines, separators) are not boxes: text crossing one is never reported. `label(bg=...)` and `band()` paint a background behind their text for this reason.
- Arrows crossing text are never reported: always check them in the image.
If you keep a reported issue, say why in your summary to the user.
