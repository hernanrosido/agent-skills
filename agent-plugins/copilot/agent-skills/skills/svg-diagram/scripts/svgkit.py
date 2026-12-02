"""svgkit: small helpers that write hand-laid-out SVG diagrams.

Every element is placed on explicit coordinates, so the result is deterministic,
diffable and editable. Text is escaped automatically: write plain '<', '&'.

Usage (one script per diagram, kept next to the output so it can be edited later):

    import sys; sys.path.insert(0, "<skill dir>/scripts")
    from svgkit import Diagram, sequence, C
    d = Diagram("vnet-arch", 780, 430, title="Two levels of fan-out",
                caption="One sentence that says what the reader should notice.")
    d.box(200, 120, 230, 52, "Stage 1: Discovery", ["job query"], C.blue, C.blue_bg)
    d.arrow([(315, 172), (315, 218)])
    d.save("diagrams/vnet-arch.svg")          # standalone file (Markdown, GitHub)
    html = d.figure()                          # inline <figure> for an HTML page
"""
from __future__ import annotations
import html
import re
import xml.etree.ElementTree as ET


class C:
    """Palette: a strong colour for strokes and titles, a pale one for fills.
    Body text is always `text`; titles use the box colour."""
    blue, blue_bg = "#1d4ed8", "#eff6ff"
    green, green_bg = "#15803d", "#f0fdf4"
    amber, amber_bg = "#b45309", "#fffbeb"
    purple, purple_bg = "#7c3aed", "#f5f3ff"
    red, red_bg = "#b91c1c", "#fef2f2"
    cyan, cyan_bg = "#0e7490", "#ecfeff"
    slate = "#475569"      # neutral arrows and borders
    grey = "#94a3b8"       # ghost / "same as before" elements
    muted = "#64748b"      # secondary notes
    ink = "#0f172a"        # diagram title
    text = "#334155"       # body text
    bg = "#f8fafc"         # canvas
    white = "#ffffff"
    code_bg = "#0f172a"    # dark code panel
    code_fg = "#e2e8f0"


# Average glyph width of system-ui sans at 1px font size. Measured roughly on
# Segoe UI / Inter / SF; real widths vary by OS, so leave ~15% slack.
CHAR_W = 0.56
MONO_W = 0.61
BOLD_W = 0.62   # bold is ~12% wider (DejaVu Sans Bold measures 0.61): box titles are bold


def text_width(s: str, size: float, mono: bool = False, bold: bool = False) -> float:
    """Estimated rendered width in px (used for layout, not for checking)."""
    return len(s) * size * (MONO_W if mono else BOLD_W if bold else CHAR_W)


def max_chars(width: float, size: float = 10.5, pad: float = 16, bold: bool = False) -> int:
    """How many characters fit on one line of a box of this width (bold=True for box titles)."""
    return int((width - pad) / (size * (BOLD_W if bold else CHAR_W)))


def esc(s) -> str:
    return html.escape(str(s), quote=True)


class Diagram:
    def __init__(self, id: str, width: int = 780, height: int = 400, title: str | None = None,
                 aria: str | None = None, caption: str | None = None, background: bool = True,
                 font: str = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"):
        if not re.fullmatch(r"[A-Za-z][\w-]*", id):
            raise ValueError("id must be a valid XML id: letters, digits, '-' or '_'")
        self.id, self.w, self.h = id, width, height
        self.title, self.caption, self.font = title, caption, font
        self.aria = aria or title or id
        self.parts: list[str] = []
        self.markers: set[str] = set()
        if background:
            self.parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="{C.bg}" rx="8"/>')
        if title:
            self.text(width / 2, 22, title, C.ink, 13.5, "middle", bold=True)

    # ---------------------------------------------------------------- primitives
    def text(self, x, y, s, color=C.text, size=10.5, anchor="start", bold=False, mono=False, italic=False):
        attrs = f'x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{color}"'
        if anchor != "start":
            attrs += f' text-anchor="{anchor}"'
        if bold:
            attrs += ' font-weight="700"'
        if italic:
            attrs += ' font-style="italic"'
        if mono:  # SVG collapses spaces unless told otherwise: needed for code indentation
            attrs += ' font-family="ui-monospace, Consolas, Menlo, monospace" xml:space="preserve" style="white-space:pre"'
        self.parts.append(f"<text {attrs}>{esc(s)}</text>")
        return self

    def lines(self, x, y, lines, color=C.text, size=10.5, anchor="start", step=None, **kw):
        """Several lines of text; step defaults to 1.35 x font size."""
        step = step or round(size * 1.35, 1)
        for i, line in enumerate(lines):
            self.text(x, y + i * step, line, color, size, anchor, **kw)
        return self

    def rect(self, x, y, w, h, stroke=C.slate, fill=C.white, rx=7, dash=False, width=1.4, opacity=None):
        d = ' stroke-dasharray="5 4"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{d}{o}/>')
        return self

    def box(self, x, y, w, h, title, lines=(), color=C.slate, fill=C.white, dash=False,
            title_size=12, size=10.5, align="middle"):
        """Rounded box: bold coloured title + body lines. align='middle' or 'start'."""
        self.rect(x, y, w, h, color, fill, dash=dash)
        tx = x + w / 2 if align == "middle" else x + 12
        if not lines:   # title only: centre it vertically (0.35 em ~ half the cap height)
            self.text(tx, y + h / 2 + title_size * 0.35, title, color, title_size, align, bold=True)
            return self
        self.text(tx, y + 19, title, color, title_size, align, bold=True)
        self.lines(tx, y + 36, lines, C.text, size, align, step=14)
        return self

    def note(self, cx, y, w, lines, color=C.amber, size=10.5):
        """Yellow sticky note centred on cx (sequence diagrams, call-outs)."""
        h = 8 + 14 * len(lines)
        self.rect(cx - w / 2, y, w, h, color, C.amber_bg, rx=5, width=1)
        self.lines(cx, y + 16, lines, C.text, size, "middle", step=14)
        return h

    def _marker(self, color):
        key = color.lstrip("#")
        self.markers.add(key)
        return f"url(#{self.id}-arr-{key})"

    def arrow(self, points, color=C.slate, dash=False, width=1.6, head=True):
        """Straight segments through points [(x, y), ...]. The arrowhead sits on the last point."""
        d = "M" + " L".join(f"{x:g},{y:g}" for x, y in points)
        return self.path(d, color, dash, width, head)

    def curve(self, start, c1, c2, end, color=C.slate, dash=False, width=1.6, head=True):
        """Cubic Bezier: use it to route around boxes instead of crossing them."""
        d = f"M{start[0]:g},{start[1]:g} C{c1[0]:g},{c1[1]:g} {c2[0]:g},{c2[1]:g} {end[0]:g},{end[1]:g}"
        return self.path(d, color, dash, width, head)

    def path(self, d, color=C.slate, dash=False, width=1.6, head=True):
        da = ' stroke-dasharray="5 4"' if dash else ""
        mk = f' marker-end="{self._marker(color)}"' if head else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da}{mk}/>')
        return self

    def label(self, x, y, s, color=C.text, size=10.5, anchor="middle", bold=False, bg=None):
        """Text on an arrow; multi-line with '\\n' (lines stack upwards from y).
        bg: fill colour painted behind each line, so lines it crosses (lifelines) don't cut the text."""
        rows = s.split("\n")
        step = round(size * 1.3, 1)   # tighter than this and the glyph boxes touch
        for i, r in enumerate(rows):
            yy = y - step * (len(rows) - 1 - i)
            if bg:
                w = text_width(r, size) + 8
                x0 = x - w / 2 if anchor == "middle" else (x - w + 4 if anchor == "end" else x - 4)
                # opacity < 1 marks it as decoration, so check_svg doesn't treat it as a box
                self.parts.append(f'<rect x="{x0:.1f}" y="{yy - size * 0.95:.1f}" width="{w:.1f}" '
                                  f'height="{size * 1.25:.1f}" fill="{bg}" opacity="0.95"/>')
            self.text(x, yy, r, color, size, anchor, bold)
        return self

    def band(self, y, label, color=C.muted):
        """Horizontal separator with a small caps caption (phases of a flow).
        The caption gets a background so lifelines drawn earlier don't cut through it."""
        label = label.upper()
        self.parts.append(f'<line x1="10" y1="{y}" x2="{self.w - 10}" y2="{y}" stroke="#cbd5e1"/>')
        w = text_width(label, 10.5, bold=True) + 8
        # opacity < 1 marks it as decoration, so check_svg doesn't treat it as a box
        self.parts.append(f'<rect x="10" y="{y + 3}" width="{w:.1f}" height="14" fill="{C.bg}" opacity="0.95"/>')
        self.text(14, y + 13, label, color, 10.5, bold=True)
        return self

    def code(self, x, y, w, rows, size=11.5, step=17, pad=14):
        """Dark code panel. rows = [(text, colour) or text]. Indentation is preserved."""
        h = pad * 2 + step * len(rows) - step + size
        self.rect(x, y, w, h, C.code_bg, C.code_bg, rx=7, width=0)
        for i, r in enumerate(rows):
            t, col = (r, C.code_fg) if isinstance(r, str) else r
            self.text(x + pad, y + pad + size + i * step, t, col, size, mono=True)
        return h

    def raw(self, svg_fragment: str):
        """Escape hatch for anything else (already-valid SVG markup)."""
        self.parts.append(svg_fragment)
        return self

    # ------------------------------------------------------------------- output
    def _defs(self):
        m = "".join(
            f'<marker id="{self.id}-arr-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#{k}"/></marker>'
            for k in sorted(self.markers))
        return f"<defs>{m}</defs>" if m else ""

    def svg(self, standalone=False) -> str:
        if standalone:
            size = f'width="{self.w}" height="{self.h}" font-family="{esc(self.font)}"'
        else:
            size = f'style="max-width:{self.w}px;width:100%;font-family:{esc(self.font)}"'
        return (f'<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-label="{esc(self.aria)}" {size}>' + self._defs() + "".join(self.parts) + "</svg>")

    def figure(self, cls="mmd") -> str:
        """Inline HTML: <figure> with the SVG and a caption."""
        cap = f"<figcaption>{esc(self.caption)}</figcaption>" if self.caption else ""
        return f'<figure class="{cls}">{self.svg()}{cap}</figure>'

    def save(self, path: str) -> str:
        """Standalone .svg (validated as XML before writing)."""
        out = '<?xml version="1.0" encoding="UTF-8"?>\n' + self.svg(standalone=True) + "\n"
        ET.fromstring(out.encode("utf-8"))  # raises on malformed markup
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
        return path


# ------------------------------------------------------------- sequence diagrams
def sequence(id, title, participants, steps, height, width=780, caption=None, aria=None):
    """Sequence diagram.

    participants: [(key, x, name, subtitle, colour, box_width), ...]
    steps (time runs downwards; y is absolute):
      ("msg",  y, from_key, to_key, "label\\nsecond line", colour, dashed)   # dashed = reply
      ("self", y, key, "label", colour)                                      # call to itself
      ("note", y, key, width, ["line 1", "line 2"], colour)
      ("band", y, "PHASE NAME")
      ("raw",  "<svg markup>")
    Leave >= 34 px between messages; add 14 px per extra label line.
    """
    d = Diagram(id, width, height, title=title, caption=caption, aria=aria)
    xs = {}
    for key, x, name, sub, col, bw in participants:
        xs[key] = x
        d.rect(x - bw / 2, 34, bw, 42, col, C.white)
        d.text(x, 52, name, col, 12, "middle", bold=True)
        if sub:
            d.text(x, 68, sub, C.muted, 10.5, "middle")
        d.raw(f'<line x1="{x}" y1="76" x2="{x}" y2="{height - 14}" stroke="{C.grey}" stroke-dasharray="4 4"/>')
    for st in steps:
        kind = st[0]
        if kind == "msg":
            _, y, a, b, lab, col, dashed = st
            x1, x2 = xs[a], xs[b]
            tip = x2 - 4 if x2 > x1 else x2 + 4   # stop short of the lifeline so the head shows
            d.arrow([(x1, y), (tip, y)], col, dash=dashed, width=1.7)
            d.label((x1 + x2) / 2, y - 6, lab, col, 10.8, bg=C.bg)   # background hides lifelines it crosses
        elif kind == "self":
            _, y, k, lab, col = st
            x = xs[k]
            d.path(f"M{x},{y} h34 v18 h-30", col, width=1.6)
            d.text(x + 40, y + 12, lab, col, 10.8)
        elif kind == "note":
            _, y, k, w, lines, col = st
            d.note(xs[k], y, w, lines, col)
        elif kind == "band":
            d.band(st[1], st[2])
        elif kind == "raw":
            d.raw(st[1])
        else:
            raise ValueError(f"unknown step kind: {kind}")
    return d


# ------------------------------------------------------------------ flow lanes
def lane(d: Diagram, y, title, steps, color=C.blue, x0=15, w=142, gap=10, h=70, title_color=None):
    """One horizontal lane of a pipeline: title, then boxes joined by arrows.
    steps: [(box_title, [lines], colour, fill), ...]. Returns the lane's bottom y."""
    d.text(x0, y, title, title_color or color, 11, bold=True)
    for i, (t, ls, col, fill) in enumerate(steps):
        x = x0 + i * (w + gap)
        d.box(x, y + 10, w, h, t, ls, col, fill)
        if i:
            d.arrow([(x - gap, y + 10 + h / 2), (x - 2, y + 10 + h / 2)])
    return y + 10 + h
