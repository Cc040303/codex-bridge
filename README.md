# Codex Bridge

从 Antigravity 或其他本地 Agent 调用当前用户的 Codex CLI。支持 SKILL.md、命令行和 MCP stdio。由调用方确定目标与验收方式，由本机 Codex 执行。延续原 antigravity-codex-work-skill 的科研协作、代码审查和 IEEE 排版能力。

## 快速开始

1. 准备 Python 3.10+，在本机安装并登录 Codex CLI。命令行入口无第三方 Python 依赖。
2. 将 codex-bridge 文件夹复制到宿主的技能目录，或从仓库根目录运行以下命令。

```sh
python codex-bridge/scripts/bridge.py check
python codex-bridge/scripts/bridge.py exec --workspace "." --prompt "只读检查项目并说明如何运行测试"
```

3. 查看[中文接入指南](codex-bridge/references/integration.md)，了解 MCP、权限、用户环境、会话续接和 PowerShell 迁移。查看[科研流程](codex-bridge/references/research.md)了解可选依赖。

可直接给主 Agent 的示例指令

> 使用 codex-bridge 调用我的本机 Codex，审查当前项目未提交的改动。不要修改文件。请核实它提出的问题，按严重程度列出文件、行号和复现步骤。

## 验证

从仓库根目录运行。后两项需要安装 MCP Python SDK，建议使用独立虚拟环境。测试不请求模型。

```sh
python -B tests/test_bridge.py
python -B tests/test_jobs.py
python -B tests/test_mcp.py
```

适配器和任务状态测试使用模拟执行端。MCP 测试通过 stdio 启动服务并查询真实 CLI 版本。开发时在 Windows、Python 3.11、Codex CLI 0.177.1 和 MCP 1.30.0 上验证。不同 CLI 版本请核对 exec --help。未覆盖全部客户端和操作系统。

examples/ieee_pinn_heat_conduction 是保留的历史案例，其中的旧命令、模型与路径仅反映原项目。案例数据和论文结论未重新复核。发布到公共仓库前请确认案例、论文和图片的公开范围。技能安装只需要 codex-bridge 目录。

MIT 许可见 [LICENSE](LICENSE)。
