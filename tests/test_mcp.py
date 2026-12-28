"""MCP configs: generated from source/mcp.yaml for all four platforms."""
import json

import pytest

from conftest import run_build

FILES = {
    "claude": "agent-plugins/claude/agent-skills/.mcp.json",
    "copilot": "agent-plugins/copilot/agent-skills/.mcp.json",
    "cursor": "agent-plugins/cursor/agent-skills/mcp.json",
    "opencode": "agent-plugins/opencode/agent-skills/opencode.json",
}


def load(root, platform):
    return json.loads((root / FILES[platform]).read_text())


def servers(root, platform):
    data = load(root, platform)
    return data["mcp"] if platform == "opencode" else data["mcpServers"]


def test_every_platform_gets_every_server(built):
    names = {p: set(servers(built, p)) for p in FILES}
    assert len({frozenset(v) for v in names.values()}) == 1, names
    assert "markitdown" in names["claude"]


def test_platform_formats(built):
    md = {p: servers(built, p)["markitdown"] for p in FILES}
    assert md["claude"]["command"] == md["cursor"]["command"] == "uvx"
    assert md["copilot"]["type"] == "stdio" and md["copilot"]["tools"] == ["*"]
    assert md["opencode"]["type"] == "local" and md["opencode"]["enabled"] is True
    assert md["opencode"]["command"] == ["uvx", *md["claude"]["args"]]
    assert "args" not in md["opencode"]
    assert load(built, "opencode")["$schema"] == "https://opencode.ai/config.json"


def write_mcp(root, text):
    (root / "agent-plugins/source/mcp.yaml").write_text(text)
    return run_build(root, "-skills", "update-readme")


GOOD_PLATFORMS = """    platforms:
      copilot: {type: stdio, tools: ["*"]}
      opencode: {type: local, enabled: true}
"""


@pytest.mark.parametrize("text, error", [
    ("servers:\n  x:\n    common: {command: uvx}\n    platforms: {vscode: {}}\n", "unknown platform 'vscode'"),
    ("servers:\n  x:\n    common: {args: [a]}\n" + GOOD_PLATFORMS, "missing `command`"),
    ("servers:\n  x:\n    common: {command: uvx}\n    settings: {}\n", "unknown key(s) ['settings']"),
    ("mcpServers: {}\n", "unknown top-level key(s) ['mcpServers']"),
    ("servers:\n  x:\n    common: {command: uvx}\n    platforms:\n      copilot: {type: stdio, tools: ['*']}\n",
     "x/opencode: missing `type`, `enabled`"),
    ("servers:\n  x:\n    common: {command: uvx}\n    platforms:\n      copilot: {type: stdio}\n      opencode: {type: local, enabled: true}\n",
     "x/copilot: missing `tools`"),
])
def test_invalid_mcp_yaml_fails_and_writes_nothing(plugins_copy, text, error):
    before = {p: (plugins_copy / f).read_bytes() for p, f in FILES.items()}
    result = write_mcp(plugins_copy, text)
    assert result.returncode != 0
    assert error in result.stderr
    assert before == {p: (plugins_copy / f).read_bytes() for p, f in FILES.items()}


def test_claude_and_cursor_entries_are_optional(plugins_copy):
    result = write_mcp(plugins_copy, "servers:\n  x:\n    common: {command: npx, args: [pkg@1.0.0]}\n" + GOOD_PLATFORMS)
    assert result.returncode == 0, result.stderr
    assert servers(plugins_copy, "claude")["x"] == {"command": "npx", "args": ["pkg@1.0.0"]}
    assert servers(plugins_copy, "cursor")["x"] == {"command": "npx", "args": ["pkg@1.0.0"]}
