"""One local MCP server per project. No network listener."""
import argparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path
from threading import Lock
from uuid import uuid4

try:
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError as exc:
    if exc.name != "mcp":
        raise
    raise SystemExit('Install MCP support from the repository: python -m pip install ".[mcp]"') from exc

if __package__:
    from .bridge import dispatch
else:
    from bridge import dispatch

server = FastMCP("codex-bridge")
pool = ThreadPoolExecutor(max_workers=1)
lock = Lock()
jobs = {}
sessions = {}


@server.tool()
def codex_check() -> dict[str, object]:
    """Report local CLI version and server write capability. Does not test login."""
    return dict(dispatch("check", root), workspace=str(root), allow_write=args.allow_write)


@server.tool()
def codex_run(task: str, write: bool = False, session_id: str = "") -> dict[str, object]:
    """Run a task, optionally continuing a session from this server with unchanged permission.
    If pending, use codex_status with the job_id. Never resubmit to poll."""
    if not task.strip():
        return {"ok": False, "error": "Empty task"}
    if write and not args.allow_write:
        return {"ok": False, "error": "Server is read-only"}
    with lock:
        if session_id and sessions.get(session_id) != write:
            return {"ok": False, "error": "Unknown session or permission change"}
    return submit("resume" if session_id else "exec", write, prompt=task, session=session_id or None)


@server.tool()
def codex_review(commit: str = "", base: str = "") -> dict[str, object]:
    """Read-only Git review. Defaults to uncommitted changes. Choose at most one target."""
    if commit and base:
        return {"ok": False, "error": "Choose commit or base"}
    return submit("review", False, commit=commit, base=base)


def submit(mode, write, **kwargs):
    with lock:
        if any(not f.done() for f, _ in jobs.values()):
            return {"ok": False, "error": "Busy. Wait for current job."}
        if len(jobs) >= 32:
            del jobs[next(iter(jobs))]
        key = uuid4().hex
        jobs[key] = (pool.submit(dispatch, mode, root, write=write, timeout=args.timeout,
                                 non_git=args.non_git and mode != "review", **kwargs), write)
    return codex_status(key, 5)


@server.tool()
def codex_status(job_id: str, wait_seconds: int = 15) -> dict[str, object]:
    """Get current or completed result. Wait 0-25 seconds. Jobs live in this server only."""
    with lock:
        if job_id not in jobs:
            return {"ok": False, "error": "Unknown or expired job"}
        future, write = jobs[job_id]
    try:
        result = future.result(timeout=max(0, min(25, wait_seconds)))
    except TimeoutError:
        return {"pending": True, "job_id": job_id}
    if result.get("ok") and result.get("session_id"):
        with lock:
            sessions[result["session_id"]] = write
    return dict(result, pending=False, job_id=job_id)


def main():
    global args, root
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--allow-write", action="store_true")
    parser.add_argument("--non-git", action="store_true")
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    root = args.workspace.resolve(strict=True)
    if not root.is_dir() or args.timeout <= 0:
        parser.error("Invalid workspace or timeout")
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
