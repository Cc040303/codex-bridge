"""Smoke-test installed commands without a Codex account or network request.

Use the Python executable as a local stand-in for 'codex --version'.
This verifies process wiring, not Codex login or a model response.
"""
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    command = shutil.which("cc-codex-bridge")
    server = shutil.which("cc-codex-bridge-mcp")
    assert command and server, 'Install the project first: python -m pip install ".[mcp]"'
    with tempfile.TemporaryDirectory(prefix="bridge demo ") as root:
        binary = str(Path(sys.executable).resolve())
        result = subprocess.run(
            [command, "check"], cwd=root, env=dict(os.environ, CODEX_BIN=binary),
            capture_output=True, encoding="utf-8", timeout=20, check=True,
        )
        check = json.loads(result.stdout)
        assert check["ok"] and check["version"].startswith("Python "), check
        params = StdioServerParameters(
            command=server, args=["--workspace", root], env={"CODEX_BIN": binary},
            cwd=root,
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            assert names == {"codex_check", "codex_run", "codex_review", "codex_status"}
            result = await session.call_tool("codex_check", {})
            info = result.structuredContent
            assert not result.isError and info and info["ok"], result
            assert info["version"] == check["version"]
            assert Path(info["workspace"]).samefile(root) and info["allow_write"] is False
    print("Installed CLI and MCP stdio passed with a version-only stand-in.")


if __name__ == "__main__":
    asyncio.run(main())
