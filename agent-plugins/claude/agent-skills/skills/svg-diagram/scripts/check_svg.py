#!/usr/bin/env python3
"""Validate an SVG diagram and render it to PNG for visual review.

    python3 check_svg.py diagram.svg [--png out.png] [--scale 2]
    python3 check_svg.py page.html --aria "Label of the figure" [--png out.png]

Checks (exit code 1 if any issue is found):
  1. Well-formed XML, duplicate ids, marker-end references that don't exist.
  2. With a browser (Playwright + Chromium, or a Chrome binary), real text geometry
     from getBBox(): text outside the canvas, text overflowing the box that
     contains it or touching its border, text crossing another box's border,
     text overlapping text, and a box touching the border of the panel around it.
  3. Glyphs that render poorly in common system fonts (circled numbers above 9).
Then it writes a PNG. Look at that PNG yourself (open it with an image viewer or your agent's file tool):
the geometry check can't see arrows crossing labels or a confusing layout.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"
BAD_GLYPHS = re.compile("[⑩-⑳⓫-⓴]")  # ⑩–⑳, ⓫–⓴: often missing or tiny


def extract_from_html(path, aria):
    s = open(path, encoding="utf-8").read()
    i = s.find(f'aria-label="{aria}"')
    if i < 0:
        sys.exit(f'No element with aria-label="{aria}" in {path}')
    a = s.rfind("<svg", 0, i)
    b = s.find("</svg>", i) + 6
    svg = s[a:b]
    # inline SVGs are sized with CSS; give the standalone copy explicit pixels
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if m and "width=" not in svg[:300]:
        svg = svg.replace("<svg", f'<svg width="{m.group(1)}" height="{m.group(2)}"', 1)
    if 'xmlns="http://www.w3.org/2000/svg"' not in svg[:400]:
        svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    out = os.path.join(tempfile.mkdtemp(), "extracted.svg")
    open(out, "w", encoding="utf-8").write(svg)
    return out


def static_checks(path):
    issues = []
    raw = open(path, encoding="utf-8").read()
    try:
        root = ET.fromstring(raw.encode("utf-8"))
    except ET.ParseError as e:
        return [f"XML is not well-formed: {e} (escape &, < and > in text)"], None
    ids = [el.get("id") for el in root.iter() if el.get("id")]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        issues.append(f"duplicate ids: {sorted(dup)}")
    for el in root.iter():
        ref = el.get("marker-end") or el.get("marker-start")
        if ref:
            mid = ref[5:-1] if ref.startswith("url(#") else ref
            if mid not in ids:
                issues.append(f"marker reference to missing id '{mid}'")
    if not root.get("viewBox"):
        issues.append("no viewBox: the diagram won't scale")
    for t in root.iter(SVG_NS + "text"):
        txt = "".join(t.itertext())
        if BAD_GLYPHS.search(txt):
            issues.append(f"glyph that renders badly in many fonts in '{txt[:40]}' (use (10), (11)…)")
        if "  " in txt and t.get("{http://www.w3.org/XML/1998/namespace}space") != "preserve":
            issues.append(f"repeated spaces will collapse in '{txt[:40]}' (add xml:space=\"preserve\")")
    return issues, root


GEOMETRY_JS = r"""
() => {
  const svg = document.querySelector('svg');
  const vb = svg.viewBox.baseVal;
  const canvasW = vb.width, canvasH = vb.height;
  // boxes only: skip the background and translucent regions (bands, highlights)
  const rects = [...svg.querySelectorAll('rect')].filter(r => {
    const op = parseFloat(r.getAttribute('opacity') ?? '1');
    return !(op < 1);
  }).map(r => {
    const b = r.getBBox(); return {x:b.x, y:b.y, w:b.width, h:b.height};
  }).filter(r => !(r.w >= canvasW - 1 && r.h >= canvasH - 1));
  const texts = [...svg.querySelectorAll('text')].map(t => {
    const b = t.getBBox();
    return {s:t.textContent.trim(), x:b.x, y:b.y, w:b.width, h:b.height,
            ax:parseFloat(t.getAttribute('x')), ay:parseFloat(t.getAttribute('y'))};
  }).filter(t => t.s.length);
  return {canvasW, canvasH, rects, texts};
}
"""


def geometry_issues(g, tol=1.0, pad=2.0):
    issues = []
    inside = lambda t, r: (t["x"] >= r["x"] - tol and t["y"] >= r["y"] - tol and
                           t["x"] + t["w"] <= r["x"] + r["w"] + tol and t["y"] + t["h"] <= r["y"] + r["h"] + tol)
    contains_pt = lambda r, x, y: r["x"] <= x <= r["x"] + r["w"] and r["y"] <= y <= r["y"] + r["h"]
    def inter(a, b):
        w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
        h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
        return w > tol and h > tol
    for t in g["texts"]:
        name = t["s"][:45]
        if t["x"] < -tol or t["y"] < -tol or t["x"] + t["w"] > g["canvasW"] + tol or t["y"] + t["h"] > g["canvasH"] + tol:
            issues.append(f"outside the canvas: '{name}'")
        holders = [r for r in g["rects"] if contains_pt(r, t["ax"], t["ay"] - 3)]
        own = min(holders, key=lambda r: r["w"] * r["h"]) if holders else None
        if own and not inside(t, own):
            over = max(own["x"] - t["x"], t["x"] + t["w"] - own["x"] - own["w"])
            issues.append(f"overflows its box by ~{over:.0f}px: '{name}'")
        elif own:
            # inside, but glyphs flush against the stroke read as clipped: horizontal gap only
            # (vertical bboxes include ascent/descent, so they sit close by design)
            gap = min(t["x"] - own["x"], own["x"] + own["w"] - t["x"] - t["w"])
            if gap < pad:
                issues.append(f"touches its box border (~{max(gap, 0):.0f}px gap): '{name}'")
        for r in g["rects"]:
            if r is own or (own and inside(own, r)):   # skip the box itself and panels around it
                continue
            if inter(t, r) and not inside(t, r) and not contains_pt(r, t["ax"], t["ay"] - 3):
                issues.append(f"crosses a box border: '{name}'")
                break
    rs = g["rects"]
    for a in rs:   # a box sitting on the border of the panel that contains it
        for b in rs:
            if a is b or not inside(a, b) or (abs(a["w"] - b["w"]) <= tol and abs(a["h"] - b["h"]) <= tol):
                continue
            gap = min(a["x"] - b["x"], a["y"] - b["y"], b["x"] + b["w"] - a["x"] - a["w"], b["y"] + b["h"] - a["y"] - a["h"])
            if gap < pad:
                issues.append(f"box at ({a['x']:.0f},{a['y']:.0f}) {a['w']:.0f}x{a['h']:.0f} touches the border of the panel around it")
    ts = g["texts"]
    for i in range(len(ts)):
        for j in range(i + 1, len(ts)):
            if inter(ts[i], ts[j]):
                issues.append(f"text overlaps text: '{ts[i]['s'][:30]}' / '{ts[j]['s'][:30]}'")
    return issues


def render_playwright(svg_path, png, scale):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        kw = {}
        for exe in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
            if os.path.exists(exe):
                kw["executable_path"] = exe
                break
        try:
            b = p.chromium.launch(args=["--no-sandbox"], **kw)
        except Exception:
            b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(device_scale_factor=scale)
        pg.goto("file://" + os.path.abspath(svg_path))
        pg.wait_for_timeout(300)
        g = pg.evaluate(GEOMETRY_JS)
        pg.set_viewport_size({"width": int(g["canvasW"]) + 2, "height": int(g["canvasH"]) + 2})
        pg.locator("svg").screenshot(path=png)
        b.close()
        return g


def render_fallback(svg_path, png, scale):
    """No Playwright: try a Chrome binary, then cairosvg, then rsvg-convert."""
    for exe in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        path = shutil.which(exe)
        if path:
            root = ET.parse(svg_path).getroot()
            _, _, w, h = (root.get("viewBox") or "0 0 800 600").split()
            subprocess.run([path, "--headless=new", "--disable-gpu", f"--screenshot={os.path.abspath(png)}",
                            f"--window-size={int(float(w))},{int(float(h))}", f"--force-device-scale-factor={scale}",
                            "file://" + os.path.abspath(svg_path)], check=True, capture_output=True, timeout=60)
            return "chrome"
    try:
        import cairosvg
        cairosvg.svg2png(url=svg_path, write_to=png, scale=scale)
        return "cairosvg"
    except ImportError:
        pass
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-z", str(scale), "-o", png, svg_path], check=True)
        return "rsvg-convert"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--aria", help="aria-label of the <svg> to check inside an HTML file")
    ap.add_argument("--png", help="output PNG (default: next to the input)")
    ap.add_argument("--scale", type=float, default=2)
    a = ap.parse_args()
    src = a.file
    if src.lower().endswith((".html", ".htm")):
        if not a.aria:
            sys.exit("--aria is required for HTML input")
        src = extract_from_html(src, a.aria)
    png = a.png or os.path.splitext(a.file)[0] + (("-" + re.sub(r"\W+", "-", a.aria).strip("-").lower()) if a.aria else "") + ".png"

    issues, root = static_checks(src)
    if root is None:
        print("FAIL\n- " + "\n- ".join(issues))
        sys.exit(1)
    try:
        g = render_playwright(src, png, a.scale)
        issues += geometry_issues(g)
        how = "playwright (geometry measured)"
    except Exception as e:
        how = render_fallback(src, png, a.scale)
        if how:
            how += " (no geometry check: install Playwright for it: pip install playwright && playwright install chromium)"
        else:
            how = None
            issues.append(f"could not render a PNG ({type(e).__name__}): install Playwright, Chrome, cairosvg or rsvg-convert")
    print(("OK" if not issues else "ISSUES") + f" — {a.file}")
    for i in dict.fromkeys(issues):
        print("- " + i)
    if how:
        print(f"PNG: {png}  [{how}]")
        print("Next: open the PNG and review it against the checklist in SKILL.md.")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
