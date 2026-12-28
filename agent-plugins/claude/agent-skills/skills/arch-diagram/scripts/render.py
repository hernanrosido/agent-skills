#!/usr/bin/env python3
"""Render an architecture diagram script and check its output.

Usage: python3 render.py <path/to/diagram.py> [--timeout SECONDS]

Runs the script only if it is a .py file that imports the `diagrams` library,
with a timeout, from the script's own folder. Then checks that it wrote a PNG and
an SVG next to it and that the SVG has no local file references left (icons must
be embedded). Writes nothing outside the script's folder and installs nothing.

Exit codes: 0 rendered and checked; 1 layout check or output check failed
(images may still exist); 2 refused or crashed.
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("script", type=Path)
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()

    script = a.script.resolve()
    if script.suffix != ".py" or not script.is_file():
        print(f"Refused: {script} is not an existing .py file", file=sys.stderr)
        return 2
    source = script.read_text(errors="ignore")
    if not re.search(r"^\s*from diagrams(\.\w+)* import ", source, re.M):
        print(f"Refused: {script} does not import the diagrams library", file=sys.stderr)
        return 2

    started = time.time()
    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=script.parent,
            capture_output=True,
            text=True,
            timeout=a.timeout,
        )
    except subprocess.TimeoutExpired:
        print(f"Timed out after {a.timeout}s: {script} (try ROUTING = \"polyline\")", file=sys.stderr)
        return 2

    if result.stdout.strip():
        print(result.stdout.strip())
    if result.returncode != 0:
        print(result.stderr.strip() or f"Script exited with {result.returncode}", file=sys.stderr)
        return 1 if "Layout check failed" in result.stderr else 2

    fresh = {
        ext: sorted(
            (p for p in script.parent.glob(f"*.{ext}") if p.stat().st_mtime >= started - 1),
            key=lambda p: p.stat().st_mtime,
        )
        for ext in ("png", "svg")
    }
    missing = [ext for ext, files in fresh.items() if not files]
    if missing:
        print(f"Output check failed: no new {' or '.join(missing)} written in {script.parent}", file=sys.stderr)
        return 1

    problems = []
    for svg in fresh["svg"]:
        local = len(re.findall(r'xlink:href="/', svg.read_text(errors="ignore")))
        if local:
            problems.append(f"{svg.name}: {local} local file reference(s) left (icons not embedded)")
    if problems:
        print("Output check failed:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1

    for ext in ("png", "svg"):
        for p in fresh[ext]:
            print(f"OK {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
