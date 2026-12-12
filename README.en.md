# Codex Bridge

[简体中文](README.md) · **English** · [MIT](LICENSE) · [Quick start](#start) · [Full case study](examples/ieee_pinn_heat_conduction/README.md)

Connect Antigravity or another local agent to your signed-in Codex CLI. Delegate a code review, experiment or plot, then use the MCP job ID to collect the result while the host handles other work.

## Research showcase · From heat transfer to a two-column manuscript

Can 36 noisy temperature measurements reveal how thermal diffusivity varies across a material? This case documents the original Antigravity and Codex CLI workflow. Figure 5 shows the reconstruction. Figure 6 explores how it changes with noise and sensor density.

[Read PDF](examples/ieee_pinn_heat_conduction/manuscript/IEEE_Transactions_PINN_HeatConduction_Manuscript.pdf) · [Word manuscript](examples/ieee_pinn_heat_conduction/manuscript/IEEE_Transactions_PINN_HeatConduction_Manuscript.docx) · [Python code](examples/ieee_pinn_heat_conduction/src) · [Data and reports](examples/ieee_pinn_heat_conduction/results)

[![Heat spreader and FMC-PINN architecture](examples/ieee_pinn_heat_conduction/figures/fig1_framework.png)](examples/ieee_pinn_heat_conduction/figures/fig1_framework.png)

**Fig. 1 · Heat spreader and FMC-PINN architecture** — The 3D concept art was generated with AI. [Provenance](examples/ieee_pinn_heat_conduction/figures/fig1_ai_provenance.json)

| 2 · Multiscale heat transfer | 3 · Ablation and spectral analysis |
|:---:|:---:|
| [![Multiscale heat transfer](examples/ieee_pinn_heat_conduction/figures/fig2_multiscale_benchmark.png)](examples/ieee_pinn_heat_conduction/figures/fig2_multiscale_benchmark.png) | [![Ablation and spectral analysis](examples/ieee_pinn_heat_conduction/figures/fig3_ablation_mechanisms.png)](examples/ieee_pinn_heat_conduction/figures/fig3_ablation_mechanisms.png) |

| 4 · Surrogate accuracy and latency | 5 · Diffusivity reconstruction |
|:---:|:---:|
| [![Surrogate accuracy and latency](examples/ieee_pinn_heat_conduction/figures/fig4_parametric_surrogate.png)](examples/ieee_pinn_heat_conduction/figures/fig4_parametric_surrogate.png) | [![Diffusivity reconstruction](examples/ieee_pinn_heat_conduction/figures/fig5_inverse_field.png)](examples/ieee_pinn_heat_conduction/figures/fig5_inverse_field.png) |

[![Noise and sensor density](examples/ieee_pinn_heat_conduction/figures/fig6_inverse_robustness.png)](examples/ieee_pinn_heat_conduction/figures/fig6_inverse_robustness.png)

**Fig. 6 · Noise and sensor density**

### IEEE-style layout · 12 pages

| Page 1 · Abstract | Page 3 · Equations | Page 5 · Wide table |
|:---:|:---:|:---:|
| ![Page 1](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_01.png) | ![Page 3](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_03.png) | ![Page 5](examples/ieee_pinn_heat_conduction/manuscript/page_previews/page_05.png) |

[Browse all 12 previews](examples/ieee_pinn_heat_conduction/manuscript/page_previews) · [Markdown](examples/ieee_pinn_heat_conduction/manuscript/manuscript.md) · [BibTeX](examples/ieee_pinn_heat_conduction/manuscript/references.bib)

### Trace the work from brief to results

1. **Plan** · [Research plan](examples/ieee_pinn_heat_conduction/docs/research_plan.md) → [Terminology](examples/ieee_pinn_heat_conduction/docs/terminology_ledger.md) → [Figure specifications](examples/ieee_pinn_heat_conduction/docs/figure_contracts.md)
2. **Compute** · [Phase 1 brief](examples/ieee_pinn_heat_conduction/docs/codex_phase1_task.md) → [MATLAB](examples/ieee_pinn_heat_conduction/matlab/generate_benchmark_B.m) → [Multi-seed experiment report](examples/ieee_pinn_heat_conduction/results/codex_phase1_report.md)
3. **Plot** · [Phase 2 brief](examples/ieee_pinn_heat_conduction/docs/codex_phase2_task.md) → [OriginPro](examples/ieee_pinn_heat_conduction/src/plot_figures_origin.py) → [Figure checks](examples/ieee_pinn_heat_conduction/results/figure_qa_report.md)
4. **Verify and typeset** · [Code review](examples/ieee_pinn_heat_conduction/results/codex_code_review.md) → [Reference checks](examples/ieee_pinn_heat_conduction/docs/reference_verification_report.md) → [Typesetting workflow](codex-bridge/references/ieee_nature_skill_manuscript_pipeline.md)

The archive retains the original commands and environment. The manuscript is a workflow example. The experiments have not been rerun with this release.

<a id="start"></a>

## Quick start

Use Python 3.10+ and a signed-in Codex CLI. Run these commands from the repository root. The first checks the version. The second makes a read-only model request.

```sh
python codex-bridge/scripts/bridge.py check
python codex-bridge/scripts/bridge.py exec --workspace "." --prompt "Inspect this project and explain how to run its tests"
```

The new CLI defaults to read-only. Add `--write` for authorized edits. Continue work in the same project with `resume --session UUID`. Use `review` for an independent review of uncommitted changes.

## Choose a route for your agent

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

| Host capability | Setup | Best for |
|---|---|---|
| Skill-aware agents with script access, including Antigravity | Copy the entire [codex-bridge](codex-bridge) directory to the host skill folder | Natural-language delegation |
| Local process access, scripts or CI | Run [bridge.py](codex-bridge/scripts/bridge.py) with the Python standard library | Batch tasks, Git review and JSON output |
| MCP stdio clients | Launch [server.py](codex-bridge/scripts/server.py) | Background work, polling and follow-ups |

> Example request — Use codex-bridge to review uncommitted changes without editing files. Verify each finding and list the file, line and reproduction steps in severity order.

### MCP stdio

Install the SDK in a virtual environment. Replace all three paths with absolute local paths and merge the entry into your client configuration.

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

Check the environment with `codex_check`, then call `codex_run` or `codex_review`. If pending, poll `codex_status` with the same job_id. Each server runs one task at a time. Writes require both the server flag `--allow-write` and request parameter `write=true`.

Bridge uses the Codex identity of its launch environment. Use separate environments for different users and keep credentials out of Git. [Windows setup and migration (Chinese)](codex-bridge/references/integration.md) · [Research tools (Chinese)](codex-bridge/references/research.md)

## Tests and compatibility

```sh
python -B tests/test_bridge.py
python -B tests/test_jobs.py
python -B tests/test_mcp.py
```

The first two tests use a simulated backend. The last queries the local CLI version over MCP. The last two require the MCP SDK. Tested on Windows with Python 3.11, Codex CLI 0.177.1 and MCP 1.30.0. Individual clients and other platforms have not all been tested.
