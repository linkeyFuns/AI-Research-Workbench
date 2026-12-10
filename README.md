# AI Research Workbench

面向人机协同、学术规范与可复现科研的个人科研工作站。

**A Standards-driven, Reproducible, Human–AI Collaborative Research Workspace.**

首批应用领域：材料科学、低温等离子体、光谱模拟与诊断、反应磁控溅射。

## 当前真实能力

| 能力 | 状态 | 入口 |
| --- | --- | --- |
| 科研图件、PPT、海报生成 | 可用，端到端链路已验收 | `04_Toolkit/research_workbench.py` |
| 任务文件契约校验 | 可用 | `rwb task validate <task.json>` |
| 科研对象登记与追溯 | 可用 | `rwb project / experiment / dataset / artifact / trace` |
| 成果发布门禁 | 可用 | `rwb review check / submit / approve / release` |
| 输入变化失效 | 可用 | `rwb invalidate` |
| 数据保护与凭据扫描 | 可用 | `rwb scan-secrets`、`rwb dataset verify` |
| 环境能力探测 | 可用 | `rwb doctor` |
| 串行 DAG 工作流 | 可用，可取消与恢复 | `rwb workflow validate / run / status / cancel`，`run --resume <id>` |
| 外部科研软件适配 | 可用（spectra-platform、ArSpecTwin） | `rwb workflow run --spectra-cli ... --arspec-cli ...` |
| 学术规范登记与绑定 | 可用（15 份全部可绑定，109 条规则） | `rwb standards list / show / check` |
| 图件规范符合性检查 | 可用 | `rwb standards check-artifact <artifact> --standard <id>` |
| 按规范出图 | 可用 | `rwb artifact generate --standard <id>` 时自动应用该规范的字体、字号与栏宽 |
| 参考文献标识检查 | 可用 | `rwb standards check-references <文件> --standard <id>` |
| 表格结构检查 | 可用 | `rwb standards check-table <文件.csv> [--standard <id>]` |
| 知识笔记 | 可用 | `rwb knowledge card / experiment-report / weekly` |
| 成果复用 | 可用 | `rwb artifact reuse <源成果> --task <新形式>` |
| Zotero 导入 | 可用（未经真实库验证） | `rwb reference import-zotero` |
| MCP 服务 | 可用 | `rwb mcp --workspace <路径>`；只暴露只读与低风险操作 |
| 本地 HTTP 服务 | 可用 | `rwb web --workspace <路径>`；仅监听回环地址，与 MCP 共用同一套操作 |
| 科研论断与文献证据 | 可用 | `rwb claim create / link / show / review`、`rwb reference create` |
| Web UI / MCP Server | 未实现 | 阶段 14 |

完整状态见 [ROADMAP.md](ROADMAP.md) 与 [差距分析](docs/architecture/GAP_ANALYSIS.md)。

## 快速开始

```powershell
uv venv .local_validation/workbench-env --python 3.13
uv pip install --python .local_validation/workbench-env/Scripts/python.exe -e ".[generation,dev]"

# 探测本机实际能力
.local_validation/workbench-env/Scripts/rwb.exe doctor

# 跑通最小科研闭环
.local_validation/workbench-env/Scripts/python.exe examples/minimal_loop/run_demo.py --workspace D:\ResearchWorkspace\demo
```

Linux 下解释器为 `.local_validation/workbench-env/bin/python`，命令为 `rwb doctor`。

## 两套入口的分工

| 入口 | 用途 |
| --- | --- |
| `04_Toolkit/*.py` | 既有生成工具链，按任务 JSON 产出图件、PPT、海报。**本轮未改动其行为** |
| `rwb` | 科研对象、存储、门禁、失效、数据保护与能力探测；通过子进程调用工具链 |

两者存在同名模块 `research_workbench`，测试必须分别运行，详见 [AGENTS.md](AGENTS.md)。

## 仓库目录

| 目录 | 内容 |
| --- | --- |
| `src/research_workbench/` | 新包：领域模型、存储、门禁、失效、安全、CLI |
| `tests/` | 新包测试 |
| `schemas/` | 版本化 JSON Schema |
| `04_Toolkit/` | 生成工具链与质量检查脚本 |
| `00_Standards/` | 期刊、机构与科研诚信规范摘录 |
| `01_Design_System/` | 视觉配置 |
| `02_Templates/`、`03_Assets/` | 模板与素材 |
| `05_Research/` | 公开案例与示例数据 |
| `06_Deliverables/`、`07_Quality_Reviews/`、`08_Archive/` | 阶段记录、审查记录、归档 |
| `docs/` | 架构、决策与差距分析 |
| `examples/minimal_loop/`、`examples/workflow/` | 最小端到端闭环案例与工作流案例 |

真实科研工作区**不在本仓库内**，由 `workspace.yaml` 指定位置，见 [SECURITY.md](SECURITY.md)。

## 环境与交付

工作站按任务选择 Python、绘图软件和依赖，不提供一个覆盖所有工具的通用安装环境。
运行前先执行 `rwb doctor`，它会报告实际可用的能力与缺失项及修复建议。
尚未在目标系统或软件中检查的内容保持待验证状态。

交付 ZIP 仅收录 [`MANIFEST.sha256`](MANIFEST.sha256) 中列出的文件，
使用 [打包说明](04_Toolkit/PACKAGE_BUILD.md) 与 [构建脚本](04_Toolkit/build_workbench_package.py) 更新或重建。

## 许可与再使用

本仓库作者原创的代码与文档适用 [LICENSE](LICENSE)（MIT）。
第三方内容、公开数据集、规范摘录与授权待核验的随包脚本**不适用**该许可，
逐项登记见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
公开可见不等于自动获得通用复制、修改或再分发授权。

## 科研可信度

真实数据、公开数据、模拟数据、文献改绘和 AI 概念素材须分别标明来源与处理方式。
机器检查只覆盖结构与证据映射，不能替代独立科学审阅、目标规范核验或图形软件往返验证。

成果必须经过 `draft → generated → machine_checked → human_reviewed → approved → released`；
科学正确性或科研诚信不通过时不允许批准或发布。

## 文档

- [AGENTS.md](AGENTS.md)：Agent 与人类共同遵循的执行规范
- [ROADMAP.md](ROADMAP.md)：阶段进度与下一轮计划
- [SECURITY.md](SECURITY.md)：安全与数据处理规则
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)：第三方内容与许可登记
- [当前状态审计](docs/architecture/CURRENT_STATE.md)
- [目标架构](docs/architecture/TARGET_ARCHITECTURE.md)
- [差距分析](docs/architecture/GAP_ANALYSIS.md)
- [外部仓库接口核查](docs/integrations/EXTERNAL_INTERFACES.md)
- [工作流端到端案例](examples/workflow/README.md)
- [外部工具适配案例](examples/external_tools/README.md)
- [ADR-0001](docs/decisions/ADR-0001-modular-monolith-and-workspace-boundary.md)
