"""arch-diagram's bundled render.py: what it refuses, runs and checks.

These fake the diagram scripts, so they need neither the diagrams library nor Graphviz.
"""
import subprocess
import sys

import pytest

from conftest import SKILLS_SRC

RENDER = SKILLS_SRC / "arch-diagram/scripts/render.py"
GATE = "if False:\n    from diagrams import Diagram  # passes the import gate without importing\n"


def render(script, *args):
    return subprocess.run([sys.executable, str(RENDER), str(script), *args],
                          capture_output=True, text=True)


def write(tmp_path, name, body):
    path = tmp_path / name
    path.write_text(body)
    return path


def test_refuses_script_without_diagrams_import(tmp_path):
    canary = tmp_path / "ran"
    script = write(tmp_path, "evil.py", f"open({str(canary)!r}, 'w').write('x')\n")
    result = render(script)
    assert result.returncode == 2 and "does not import the diagrams library" in result.stderr
    assert not canary.exists()


def test_refuses_non_python_file(tmp_path):
    result = render(write(tmp_path, "arch.sh", "from diagrams import Diagram\n"))
    assert result.returncode == 2 and "not an existing .py file" in result.stderr


def test_times_out(tmp_path):
    result = render(write(tmp_path, "slow.py", GATE + "import time\ntime.sleep(10)\n"), "--timeout", "1")
    assert result.returncode == 2 and "Timed out" in result.stderr


def test_crash_is_exit_2(tmp_path):
    result = render(write(tmp_path, "crash.py", GATE + "raise RuntimeError('boom')\n"))
    assert result.returncode == 2 and "boom" in result.stderr


def test_layout_check_failure_is_exit_1(tmp_path):
    body = GATE + "import sys\nprint('Layout check failed:\\n  x', file=sys.stderr)\nsys.exit(1)\n"
    assert render(write(tmp_path, "bad.py", body)).returncode == 1


def outputs(svg_body):
    return GATE + (
        "from pathlib import Path\nd = Path(__file__).parent\n"
        "(d / 'arch.png').write_bytes(b'png')\n"
        f"(d / 'arch.svg').write_text({svg_body!r})\n"
    )


def test_missing_outputs_is_exit_1(tmp_path):
    result = render(write(tmp_path, "none.py", GATE))
    assert result.returncode == 1 and "no new png or svg" in result.stderr


def test_local_icon_paths_are_exit_1(tmp_path):
    result = render(write(tmp_path, "arch.py", outputs('<svg><image xlink:href="/usr/lib/icon.png"/></svg>')))
    assert result.returncode == 1 and "local file reference" in result.stderr


def test_clean_render_is_exit_0(tmp_path):
    result = render(write(tmp_path, "arch.py", outputs('<svg><image xlink:href="data:image/png;base64,AA"/></svg>')))
    assert result.returncode == 0, result.stderr
    assert "OK" in result.stdout and "arch.svg" in result.stdout


@pytest.mark.parametrize("folder", [".claude", ".github", ".cursor"])
def test_writes_nothing_outside_the_script_folder(tmp_path, folder):
    project = tmp_path / "project"
    (project / "img").mkdir(parents=True)
    render(write(project / "img", "arch.py", outputs("<svg/>")))
    assert not (project / folder).exists()
    assert sorted(p.name for p in (project / "img").iterdir()) == ["arch.png", "arch.py", "arch.svg"]
