# Codex Bridge

**简体中文** · [English](README.en.md) · [MIT](LICENSE) · [快速开始](#start) · [完整科研案例](examples/ieee_pinn_heat_conduction/README.md)

让 Antigravity 或其他本地 Agent 调用你已登录的 Codex CLI。主 Agent 可以把代码审查、实验计算或绘图交给 Codex，继续处理其他工作，再按任务 ID 取回结果。

## 科研实例 · 从传热模型到双栏论文

给定 36 个带噪声的测温点，能否重建材料内部的热扩散率分布？这个案例展示了原版 Antigravity 与 Codex CLI 如何协作完成建模、实验、审查和排版。图 5 展示重建结果，图 6 检查噪声和测点数量对结果的影响。

[阅读 PDF](examples/ieee_pinn_heat_conduction/manuscript/IEEE_Transactions_PINN_HeatConduction_Manuscript.pdf) · [Word 源文件](examples/ieee_pinn_heat_conduction/manuscript/IEEE_Transactions_PINN_HeatConduction_Manuscript.docx) · [实验代码](examples/ieee_pinn_heat_conduction/src) · [数据与报告](examples/ieee_pinn_heat_conduction/results)

[![热扩散结构与 FMC-PINN 网络](examples/ieee_pinn_heat_conduction/figures/fig1_framework.png)](examples/ieee_pinn_heat_conduction/figures/fig1_framework.png)

**图 1 · 热扩散结构与 FMC-PINN 网络** — 三维概念图使用 AI 辅助生成。 [生成记录](examples/ieee_pinn_heat_conduction/figures/fig1_ai_provenance.json)

| 2 · 多尺度传热基准 | 3 · 模块消融与频谱分析 |
|:---:|:---:|
| [![多尺度传热基准](examples/ieee_pinn_heat_conduction/figures/fig2_multiscale_benchmark.png)](examples/ieee_pinn_heat_conduction/figures/fig2_multiscale_benchmark.png) | [![模块消融与频谱分析](examples/ieee_pinn_heat_conduction/figures/fig3_ablation_mechanisms.png)](examples/ieee_pinn_heat_conduction/figures/fig3_ablation_mechanisms.png) |

| 4 · 代理模型精度与推理耗时 | 5 · 热扩散率场重建 |
|:---:|:---:|
| [![代理模型精度与推理耗时](examples/ieee_pinn_heat_conduction/figures/fig4_parametric_surrogate.png)](examples/ieee_pinn_heat_conduction/figures/fig4_parametric_surrogate.png) | [![热扩散率场重建](examples/ieee_pinn_heat_conduction/figures/fig5_inverse_field.png)](examples/ieee_pinn_heat_conduction/figures/fig5_inverse_field.png) |

[![噪声与测点数量的影响](examples/ieee_pinn_heat_conduction/figures/fig6_inverse_robustness.png)](examples/ieee_pinn_heat_conduction/figures/fig6_inverse_robustness.png)

**图 6 · 噪声与测点数量的影响**

### IEEE 风格双栏排版 · 12 页

| 第 1 页 · 标题与摘要 | 第 3 页 · 公式编号 | 第 5 页 · 跨栏表格 |
|:---:|:---:|:---:|
| ![论文第 1 页](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_01.png) | ![论文第 3 页](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_03.png) | ![论文第 5 页](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_05.png) |

[查看全部 12 页预览](examples/ieee_pinn_heat_conduction/manuscript/page_previews) · [Markdown](examples/ieee_pinn_heat_conduction/manuscript/manuscript.md) · [BibTeX](examples/ieee_pinn_heat_conduction/manuscript/references.bib)

### 从任务书追溯到实验结果

1. **设计** · [研究计划](examples/ieee_pinn_heat_conduction/docs/research_plan.md) → [术语与变量](examples/ieee_pinn_heat_conduction/docs/terminology_ledger.md) → [图表要求](examples/ieee_pinn_heat_conduction/docs/figure_contracts.md)
2. **计算** · [第一阶段任务书](examples/ieee_pinn_heat_conduction/docs/codex_phase1_task.md) → [MATLAB](examples/ieee_pinn_heat_conduction/matlab/generate_benchmark_B.m) → [多随机种子实验报告](examples/ieee_pinn_heat_conduction/results/codex_phase1_report.md)
3. **制图** · [第二阶段任务书](examples/ieee_pinn_heat_conduction/docs/codex_phase2_task.md) → [OriginPro](examples/ieee_pinn_heat_conduction/src/plot_figures_origin.py) → [图表检查报告](examples/ieee_pinn_heat_conduction/results/figure_qa_report.md)
4. **核验与成稿** · [代码审查](examples/ieee_pinn_heat_conduction/results/codex_code_review.md) → [参考文献核查](examples/ieee_pinn_heat_conduction/docs/reference_verification_report.md) → [双栏排版流程](codex-bridge/references/ieee_nature_skill_manuscript_pipeline.md)

案例保留了原项目的命令与环境。这里展示的是工作流程和论文样稿，实验未在新版中重新运行。

<a id="start"></a>

## 快速开始

准备 Python 3.10+ 和已登录的 Codex CLI。从仓库根目录运行以下命令。第一条检查版本，第二条会发起一次只读模型请求。

```sh
python codex-bridge/scripts/bridge.py check
python codex-bridge/scripts/bridge.py exec --workspace "." --prompt "只读检查项目，说明如何运行测试"
```

新 CLI 默认只读，授权修改时添加 `--write`。同一项目后续任务可用 `resume --session UUID` 续接。独立审查用 `review`，默认检查未提交的改动。

## 为你的 Agent 选择接入方式

```mermaid
flowchart LR
    A["Host agent"] --> B["SKILL.md"]
    A --> C["Shell or CI"]
    A --> D["MCP stdio"]
    B --> C
    B --> D
    C --> E["bridge.py"]
    D --> E
    E --> F["Local Codex CLI"]
    F --> G["Result and session ID"]
    G --> A
```

| 宿主能力 | 接入方式 | 适合的任务 |
|---|---|---|
| Antigravity 等可加载技能并运行脚本的 Agent | 将整个 [codex-bridge](codex-bridge) 目录复制到宿主技能目录 | 按自然语言委派任务 |
| 能运行本地进程的 Agent、脚本或 CI | 调用 [bridge.py](codex-bridge/scripts/bridge.py)，只需 Python 标准库 | 批处理、Git 审查、JSON 结果 |
| 支持 MCP stdio 的客户端 | 启动 [server.py](codex-bridge/scripts/server.py) | 后台任务、进度查询、会话续接 |

> 示例指令：请用 codex-bridge 审查当前项目未提交的改动。不要改文件。核实每项发现，按严重程度列出文件、行号和复现步骤。

### MCP stdio

在独立虚拟环境运行以下安装命令。将配置中的 Python、脚本和项目路径换成本机绝对路径，合并到客户端现有配置。

```sh
python -m pip install "mcp>=1.20,<2"
```

```json
{
  "mcpServers": {
    "codex-bridge": {
      "command": "/path/to/venv/bin/python",
      "args": ["/path/to/codex-bridge/scripts/server.py", "--workspace", "/path/to/project"]
    }
  }
}
```

用 `codex_check` 检查环境，调用 `codex_run` 或 `codex_review`。返回 pending 时，用 `codex_status` 查询同一个 job_id。每个服务一次运行一个任务。写入需要同时启用服务参数 `--allow-write` 和请求参数 `write=true`。

Bridge 沿用启动环境中的 Codex 身份。不同用户请分别配置运行环境，勿提交登录文件。 [Windows 配置与旧版迁移](codex-bridge/references/integration.md) · [科研工具](codex-bridge/references/research.md)

## 测试与兼容性

```sh
python -B tests/test_bridge.py
python -B tests/test_jobs.py
python -B tests/test_mcp.py
```

前两项使用模拟执行端，最后一项通过 MCP 查询本机 CLI 版本。后两项依赖 MCP SDK。测试环境为 Windows、Python 3.11、Codex CLI 0.177.1、MCP 1.30.0。其他客户端和系统尚未逐一验证。
