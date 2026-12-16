# Contributing · 参与贡献

## First run / 首次试用

Start with the [English](README.en.md#start) or [中文](README.md#start) quick start.
Try the task on a public or disposable Git checkout. Can you tell which workspace
is selected and whether the command made a model request? For MCP, can you
retrieve a pending result without resubmitting it?

If something breaks, use the [issue form](https://github.com/Cc040303/codex-bridge/issues/new/choose).
Include only a minimal, sanitized example. For a security concern, see [SECURITY.md](SECURITY.md).
如果遇到问题，请说明系统、版本、接入方式、期望与实际结果。无需上传完整日志、身份凭证、会话 ID 或私有实验数据。

## Run tests / 本地验证

In an activated virtual environment with Python 3.10+, from the repository root:

```sh
python -m pip install ".[mcp]"
python -B tests/test_bridge.py
python -B tests/test_jobs.py
python -B tests/test_install.py
```

| Script | Coverage | Needs a real Codex CLI? |
| --- | --- | --- |
| test_bridge.py | Simulated subprocess, Unicode, review, resume, timeout, output handling | No |
| test_jobs.py | Simulated dispatch, pending jobs, busy rejection, session continuity | No |
| test_install.py | Installed commands and MCP stdio with Python as a version-only stand-in | No |
| test_mcp.py | Source server and local Codex version, no model call | Yes |

The first three match CI. Run `python -B tests/test_mcp.py` separately if Codex is installed.
None of these checks verifies an authenticated model response. Reinstall after changing package code.
前三项无需登录或调用模型。安装后改过代码，请重新安装再测。真实客户端试用结果请与自动化测试分开记录。

## Pull requests

Keep changes focused. Include a reproducible example, the checks you ran and their actual
platforms. Update both quick starts if changing public commands, and note user-facing changes
under Unreleased. Do not include unrelated research files or private setup details.
