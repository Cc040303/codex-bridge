"""Local Codex adapter. Python 3.10+, standard library."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess as sp
import sys
import tempfile
import time
import uuid

WIN = os.name == "nt"


def locate():
    pinned = os.getenv("CODEX_BIN")
    if pinned:
        path = Path(pinned)
        if not path.is_absolute() or not path.is_file():
            raise ValueError("CODEX_BIN must be an existing absolute path")
    else:
        paths = [p for p in os.get_exec_path() if Path(p).is_absolute()
                 and Path(p).resolve() != Path.cwd().resolve()]
        found = shutil.which("codex", path=os.pathsep.join(paths))
        if found:
            path = Path(found).absolute()
            if path.parent.resolve() == Path.cwd().resolve():
                raise ValueError("Set CODEX_BIN outside current directory")
        elif WIN and os.getenv("LOCALAPPDATA"):
            root = Path(os.environ["LOCALAPPDATA"]) / "OpenAI/Codex/bin"
            path = max(root.glob("*/codex.exe"), key=lambda p: p.stat().st_mtime, default=None)
        else:
            path = None
        if not path:
            raise ValueError("Codex unavailable. Set CODEX_BIN to its absolute path.")
    if WIN and path.suffix.lower() != ".exe":
        js = path.parent / "node_modules/@openai/codex/bin/codex.js"
        node = shutil.which("node.exe")
        if not js.is_file() or not node or Path(node).resolve().parent == Path.cwd().resolve():
            raise ValueError("Use CODEX_BIN pointing to codex.exe or install npm Codex with Node")
        return [node, str(js)]
    return [str(path)]


def stop(proc):
    if WIN:
        try:
            sp.run([str(Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"),
                    "/PID", str(proc.pid), "/T", "/F"], capture_output=True, timeout=5)
        except (OSError, sp.TimeoutExpired):
            pass
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=5)


def dispatch(mode, workspace=".", prompt="", write=False, timeout=900,
             session=None, commit=None, base=None, model=None, effort=None,
             tier=None, non_git=False, ephemeral=False, output=None, profile=None):
    start = time.monotonic()
    try:
        root = Path(workspace).resolve(strict=True)
        if not root.is_dir() or timeout <= 0 or mode not in ("check", "exec", "review", "resume"):
            raise ValueError("Invalid workspace, timeout or mode")
        cmd = locate()
        if mode == "check":
            p = sp.run(cmd + ["--version"], capture_output=True, timeout=10, stdin=sp.DEVNULL)
            return dict(ok=p.returncode == 0, cli=cmd, version=p.stdout.decode().strip(),
                        error=p.stderr.decode(errors="replace")[-500:] if p.returncode else None)
        if os.getenv("CODEX_BRIDGE_CHILD"):
            raise ValueError("Nested bridge calls disabled")
        if mode == "review":
            if write or prompt or non_git or (commit and base):
                raise ValueError("Review is read-only and requires one Git target")
        elif not prompt.strip() or commit or base:
            raise ValueError("Supply a nonempty task without review flags")
        if bool(session) != (mode == "resume") or (ephemeral and session):
            raise ValueError("Resume requires a persistent session UUID")
        if session:
            session = str(uuid.UUID(session))
        target = Path(output).absolute() if output else None
        if target and (target.exists() or target.is_symlink()):
            raise ValueError("Output exists. Choose a fresh report path.")
        if target:
            target.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["exec", "-C", str(root), "-s", "workspace-write" if write else "read-only", "--json"]
        for flag, value in (("-m", model), ("-p", profile)):
            if value:
                cmd += [flag, value]
        for name, value in (("model_reasoning_effort", effort), ("service_tier", tier)):
            if value:
                cmd += ["-c", name + "=" + json.dumps(value)]
        if non_git:
            cmd.append("--skip-git-repo-check")
        if ephemeral:
            cmd.append("--ephemeral")
        if mode == "review":
            cmd += ["review"]
            cmd += ["--commit", commit] if commit else ["--base", base] if base else ["--uncommitted"]
        elif session:
            cmd += ["resume", session, "-"]
        else:
            cmd += ["-"]
        env = dict(os.environ, CODEX_BRIDGE_CHILD="1")
        with tempfile.TemporaryFile() as events, tempfile.TemporaryFile() as err:
            proc = sp.Popen(cmd, cwd=root, env=env, stdin=sp.PIPE, stdout=events, stderr=err,
                            start_new_session=not WIN)
            try:
                proc.communicate(prompt.encode("utf-8"), timeout=timeout)
            except BaseException:
                stop(proc)
                raise
            events.seek(0)
            reply = failure = diagnostic = ""
            usage = None
            for line in events:
                try:
                    event = json.loads(line)
                except (UnicodeError, ValueError):
                    continue
                if not isinstance(event, dict):
                    continue
                kind = event.get("type")
                if kind == "thread.started":
                    session = event.get("thread_id")
                elif kind == "turn.completed":
                    usage = event.get("usage")
                elif kind == "turn.failed":
                    failure = str(event.get("error") or "turn.failed")
                elif kind == "item.completed":
                    item = event.get("item") or {}
                    if item.get("type") == "agent_message":
                        reply = item.get("text", "")
                elif kind == "error" and not failure:
                    diagnostic = event.get("message")
            result = dict(ok=False, exit_code=proc.returncode, session_id=None if ephemeral else session,
                          usage=usage, seconds=round(time.monotonic()-start, 3))
            if proc.returncode or failure or not reply.strip():
                err.seek(max(0, err.tell()-1500))
                msg = failure or diagnostic or err.read().decode(errors="replace") or "No final message"
                result["error"] = re.sub(r"(?i)(bearer\s+|sk-)[\w.-]+", "[redacted]", str(msg)[-1200:])
            else:
                result.update(ok=True, message=reply)
                if target:
                    try:
                        with target.open("x", encoding="utf-8") as out:
                            out.write(reply)
                        result["output"] = str(target)
                    except OSError as e:
                        result.update(ok=False, error=f"Task completed, report save failed: {e}")
            return result
    except sp.TimeoutExpired:
        return dict(ok=False, error="Timeout. Inspect partial changes before retrying.", timeout=True)
    except (ValueError, OSError) as e:
        return dict(ok=False, error=str(e))


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("mode", choices=["check", "exec", "review", "resume"])
    p.add_argument("--workspace", default=".")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--brief", type=Path)
    source.add_argument("--prompt")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--base")
    group.add_argument("--commit")
    for flag in ("model", "effort", "tier", "session", "profile", "output"):
        p.add_argument("--" + flag)
    for flag in ("write", "non-git", "ephemeral"):
        p.add_argument("--" + flag, action="store_true")
    p.add_argument("--timeout", type=int, default=900)
    a = vars(p.parse_args())
    brief = a.pop("brief")
    try:
        if brief:
            a["prompt"] = brief.read_text(encoding="utf-8-sig")
        elif a["prompt"] is None:
            if a["mode"] in ("exec", "resume"):
                if sys.stdin.isatty():
                    raise ValueError("Pass --brief, --prompt or closed stdin")
                a["prompt"] = sys.stdin.buffer.read().decode("utf-8-sig")
            else:
                a["prompt"] = ""
        result = dispatch(**a)
    except (ValueError, OSError) as e:
        result = dict(ok=False, error=str(e))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False) + "\n").encode())
    return 0 if result["ok"] else 124 if result.get("timeout") else 1


if __name__ == "__main__":
    sys.exit(main())
