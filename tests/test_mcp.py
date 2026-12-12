"""MCP stdio smoke test. Only checks the actual CLI version. No model request."""
import asyncio
import os
from pathlib import Path
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server = Path(__file__).resolve().parents[1] / "codex-bridge/scripts/server.py"
    with tempfile.TemporaryDirectory() as root:
        params = StdioServerParameters(command=sys.executable,
            env={k:os.environ[k] for k in ("PYTHONPATH","CODEX_BIN") if k in os.environ},
            args=["-B", str(server), "--workspace", root])
        async with stdio_client(params) as streams, ClientSession(*streams) as session:
            await session.initialize()
            names = {tool.name for tool in (await session.list_tools()).tools}
            assert names == {"codex_check","codex_run","codex_review","codex_status"}, names
            for name, args, ok in [("codex_check", {}, True),
                                   ("codex_run", {"task":"test","write":True}, False),
                                   ("codex_run", {"task":"test","session_id":"other"}, False),
                                   ("codex_status", {"job_id":"other"}, False)]:
                r = await session.call_tool(name, args)
                print(name, r.structuredContent)
                assert not r.isError and r.structuredContent["ok"] == ok

if __name__ == "__main__":
    asyncio.run(main())
