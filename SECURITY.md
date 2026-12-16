# Security · 安全说明

Codex Bridge launches the local Codex CLI with the identity of the account running
the process. Read-only mode limits writes; it does **not** mean offline or confidential.
Model requests may include workspace content. Use a trusted, isolated workspace and
review your Codex configuration before sharing a project.

- Start with `check` or `codex_check`. Neither proves login or model access.
- Keep MCP on stdio. Do not share a signed-in server between users.
- Leave writes disabled unless intended. MCP edits need both `--allow-write` and `write=true`.
- Use a trusted executable for `CODEX_BIN`. Do not upload authentication files,
  secrets, complete transcripts, private paths, or unpublished research to issues.

## Reporting a concern

Use **Security → Report a vulnerability** on GitHub if available. Otherwise, request a
private contact route from the maintainer without posting sensitive details or a reproducer
publicly. Do not include user data. If a credential was shared, revoke it at the provider.

只读不等于离线。首次请使用可信的公开样例，不要共享已登录的 MCP 服务。
如涉及敏感信息，请优先通过 GitHub 的私密报告入口联系维护者；若不可用，仅请求私密联系方式，
不要在公开 issue 中贴出复现细节、登录文件、完整日志或未公开研究数据。
