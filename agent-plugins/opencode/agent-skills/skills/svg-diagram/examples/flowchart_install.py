"""Example: flowchart with flow() (install a pinned, checksum-verified binary).
Run: python3 flowchart_install.py  ->  flowchart_install.svg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from svgkit import flow

items = [
    dict(kind="start", title="Input: version", lines=["default 1.10.1"]),
    dict(kind="dec", title="Starts with a v?", lines=["v1.10.1 or 1.10.1"], down="no",
         branch=("left", "warn", "yes", "strip the v", ["v1.10.1 → 1.10.1"], True)),
    dict(kind="dec", title="Runner is Linux X64?", lines=["RUNNER_OS / RUNNER_ARCH"], down="yes",
         branch=("right", "fail", "no", "exit 1", ["unsupported runner"])),
    dict(kind="proc", title="Download the release (curl -f)",
         lines=["tool_<v>_linux_x64.tar.gz", "+ checksums.txt"],
         branch=("right", "fail", "error", "exit 1", ["download failed"])),
    dict(kind="dec", title="SHA-256 matches the checksums file?", lines=["grep <tarball> | sha256sum -c"],
         down="yes", branch=("right", "fail", "no", "exit 1", ["checksum mismatch"])),
    dict(kind="proc", title="Extract and install", lines=["sudo install -m 0755 → /usr/local/bin/tool"]),
    dict(kind="ok", title="tool version", lines=["output: version=<v>"]),
]
d = flow("flow-install", "install: a pinned, checksum-verified binary or nothing", items,
         caption="The binary is installed only after its SHA-256 matches the published checksums; "
                 "every other path stops the job.")
print(d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flowchart_install.svg")))
