# ROADMAP

本路线图只记录**实际状态**。状态词见 [当前状态审计](docs/architecture/CURRENT_STATE.md)。
不得提前宣称下一阶段已完成。

## 阶段 09：工程治理与安全整改

验收目标：现有科研素材生产能力不退化，并具备可靠的后续工程开发基础。

| 任务 | 优先级 | 状态 | 证据 |
| --- | --- | --- | --- |
| 全仓库审计 | P0 | 已完成 | [CURRENT_STATE.md](docs/architecture/CURRENT_STATE.md) |
| 目标架构与决策记录 | P0 | 已完成 | [TARGET_ARCHITECTURE.md](docs/architecture/TARGET_ARCHITECTURE.md)、[ADR-0001](docs/decisions/ADR-0001-modular-monolith-and-workspace-boundary.md) |
| 数据工作区隔离 | P0 | 已实现待验证 | `src/research_workbench/{config,paths,safety}.py`，`tests/unit/test_paths.py`、`test_safety.py` |
| 数据分类与外部传输控制 | P0 | 已完成并验证 | `tests/unit/test_safety.py` |
| 原始数据保护 | P0 | 已完成并验证 | `tests/unit/test_safety.py` |
| 密钥检测与日志脱敏 | P0 | 已完成并验证 | `tests/unit/test_safety.py`、CI 凭据扫描步骤 |
| 许可证整改 | P0 | 已完成 | [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)、README 更正 |
| 科研发布门禁 | P0 | 已完成并验证 | `src/research_workbench/gate.py`，`tests/unit/test_gate.py` |
| 输入变化失效机制 | P0 | 已完成并验证 | `src/research_workbench/invalidation.py`，`tests/unit/test_invalidation.py` |
| 依赖与软件包标准化 | P1 | 已完成并验证 | `pyproject.toml`、`uv.lock`、`rwb doctor` |
| `rwb doctor` | P1 | 已完成并验证 | `src/research_workbench/doctor.py` |
| 统一任务 Schema | P1 | 已完成并验证 | `src/research_workbench/task_schema.py`、`schemas/task.v1.json`、`rwb task validate` |
| GitHub Actions | P1 | 已完成并验证 | `.github/workflows/ci.yml`，7 个任务全部通过 |
| 统一文档体系 | P1 | 部分完成 | 本轮建立 `docs/architecture`、`docs/decisions`、`docs/integrations`、`ROADMAP.md`、`SECURITY.md`；`docs/user-guide` 等尚未建立 |
| 现有功能回归测试 | P1 | 已完成并验证 | 旧工具链 Windows 39 通过 / 1 跳过、Linux 38 通过 / 2 跳过 |
| 科学验证测试 | P1 | 已完成并验证 | `tests/scientific/` 59 项：单位换算、线形、不确定度传播、波长标定与强度处理 |

## 阶段 10：科研对象与本地工作区

验收目标：能够从一个科研项目出发登记实验、数据、运行与成果，并追踪其关联关系。

| 任务 | 状态 | 证据 |
| --- | --- | --- |
| 核心科研对象 Schema | 已完成并验证 | 14 类对象：项目、科学问题、假设、实验、样品、仪器、数据集、模型、运行、文献、论断、成果、审查、AI 操作记录 |
| 对象间关系 | 已完成并验证 | 关系含 addresses / tests / uses / implements，可从科学问题一路追到成果 |
| SQLite 存储与迁移 | 已完成并验证 | `src/research_workbench/db.py` |
| 项目 / 实验 / 数据集登记 | 已完成并验证 | `registry.py`、`cli.py`，`tests/unit/test_registry.py` |
| 运行记录 | 已完成并验证 | `pipeline.py` |
| 成果登记 | 已完成并验证 | `pipeline.py` |
| 基础追溯与审核 | 已完成并验证 | `registry.trace()`、`gate`，`tests/unit/test_gate.py` |
| 最小端到端闭环 | 已完成并验证 | [examples/minimal_loop](examples/minimal_loop/README.md)，`tests/integration/test_minimal_loop.py` |

## 阶段 11：科研工作流引擎

状态：**部分完成**。

| 任务 | 状态 | 证据 |
| --- | --- | --- |
| DAG 定义与 Schema | 已完成并验证 | `src/research_workbench/workflow.py`、`schemas/workflow.v1.json` |
| 依赖验证与循环依赖检测 | 已完成并验证 | `tests/unit/test_workflow.py` |
| 拓扑排序（确定性） | 已完成并验证 | `tests/unit/test_workflow.py` |
| 串行节点执行 | 已完成并验证 | `src/research_workbench/workflow_run.py` |
| 独立节点继续执行、失败传播 | 已完成并验证 | `tests/unit/test_workflow_run.py` |
| 运行日志与节点状态记录 | 已完成并验证 | `workflow_nodes` 表、`rwb workflow status` |
| 内容变化失效与有条件缓存复用 | 已完成并验证 | 缓存键含工具版本、代码版本、输入内容摘要、参数与环境 |
| 审核要求 | 已完成并验证 | `requires_review` 节点停在 `awaiting_review` 并阻塞下游 |
| 至少一个真实端到端案例 | 已完成并验证 | [examples/workflow](examples/workflow/README.md)、`tests/integration/test_workflow_example.py` |
| 外部科研工具适配器 | 已完成并验证 | `src/research_workbench/external_tools.py`；两个 CLI 均已实际执行验证；[案例](examples/external_tools/README.md) |
| 取消与恢复 | 已完成并验证 | `rwb workflow cancel` / `run --resume`；取消在下一个节点前停止，恢复时复用已完成的节点 |
| 并行或分布式执行 | 未开始 | 第一阶段按任务书保持稳定串行 |

ArSpecTwin 为专有许可且 Python 区间为 `>=3.12,<3.14`，只能以子进程方式调用；
适配器的可执行文件路径由操作者提供，不来自工作流定义文件。

## 阶段 12：规范与证据引擎

状态：**部分完成**。

| 任务 | 状态 | 证据 |
| --- | --- | --- |
| 规范解析与统一登记 | 已完成并验证 | `src/research_workbench/standards.py`，`tests/unit/test_standards.py` |
| 机器可执行图件规则提取 | 已完成并验证 | 3 份规范含可检查的栏宽、字号、矢量格式、字体族 |
| 机器可执行规则实际检查产物 | 已完成并验证 | `src/research_workbench/compliance.py`、`rwb standards check-artifact` |
| 生成时按规范出图 | 已完成并验证 | `src/research_workbench/figure_style.py`；绑定规范后图件直接按其字体、字号、栏宽生成 |
| 参考文献标识检查 | 已完成并验证 | `rwb standards check-references`；按规范表 A.1/A.2 核对文献类型与载体标识 |
| 表格结构检查 | 已完成并验证 | `rwb standards check-table`；查不等长行、空表头、重复列名、数值列缺单位、空单元；规范中的表格条款列为人工核验 |
| 缺口与待核验如实记录 | 已完成并验证 | 缺失字段、待核验条目、硬性禁止规则均显式保留 |
| 待人工核验事项生成 | 已完成并验证 | 每次符合性检查都返回必须人工核验的事项清单 |
| 规范版本绑定到发布门禁 | 已完成并验证 | `Gate(standards=...)` 要求规范已登记且含版本 |
| Claim 与证据关联 | 已完成并验证 | `src/research_workbench/claims.py`、`tests/unit/test_claims.py` |
| 文献位置记录 | 已完成并验证 | `Reference` 记录 DOI/URL/稳定标识与页码、章节、图号、表号；区分原文、转录、改写与 AI 推断 |
| 未读文献不得作为论据 | 已完成并验证 | 未读或无位置的引用会阻止论断被接受；已核验引用必须记录阅读人、时间与位置 |
| 成果发布受论断约束 | 已完成并验证 | 依赖未接受论断的成果不得发布 |
| 规范官方现行版本复核 | 已完成并验证 | 15 份全部对照官方来源核验；GB/T 7714 与 RSC 由用户提供官方正文完成 |

### 强制／推荐／例外规则的结构化登记

只有少数规范以结构化形式记录规则，其余为散文备注。引擎不把散文转成规则：

| 项目 | 数量 |
| --- | --- |
| 具备结构化规则的规范 | 15 |
| 仅以散文记录限制的规范 | 0 |

规则严重级别分布：`hard_stop` 21 条、`required` 43 条、`guidance` 39 条、`exception` 6 条，共 109 条。

`StandardRule.origin` 区分两类来源：`source` 表示逐字取自官方页面或官方 PDF，
`profile` 表示档案自身记录的应用约定（如 JCGM 的 application_rules），
后者不会被当作官方条款。

已从核验过的官方页面逐条摘录原文：PSST、PST、ACS、IOP、AIP、APS、
Elsevier 生成式 AI、Elsevier 图件、Nature Portfolio AI、Nature Materials、Nature 终稿。
严重级别按原文措辞区分：`must not` / `cannot` 记为 `hard_stop`，
`must` 记为 `required`，`should` / `aim` 记为 `guidance`，明确豁免记为 `exception`。
散文备注不会被转成规则。

Nature 终稿另据原文补齐可检查约束：字号 5–7 pt、线宽 0.25–1 pt、
照片最低 300 dpi、首选 EPS/PDF、字体 Helvetica 或 Arial。

仍未结构化的 4 份：GB/T 7714、JCGM GUM、北京大学学位论文（均需读取官方 PDF 或标准原文）、
RSC（页面被站点拦截，无法核验）。

### 规范登记现状（2026-12-10）

15 份规范 **全部可绑定正式任务**（整改前为 0 份）。

已对照现行官方页面重新核验并补齐登记字段：PSST、PST、ACS、IOP、AIP、APS、
Elsevier 生成式 AI、Nature Portfolio AI、Elsevier 图件、Nature 终稿、
GB/T 7714、北京大学学位论文。

核验方式：直接请求官方 URL（HTTP 200），读取章节结构与正文，逐条比对已记录内容。
PSST 与 PST 的栏宽、字号、字体族、首选格式与现行页面完全一致；ACS 的四项禁止用途、
披露要求、封面与目录图规则与现行页面一致。

仍未可绑定的 3 份及原因：

| 规范 | 原因 |
| --- | --- |
| `nature_materials_reference` | 已补齐官方 URL、图件规则与各文章类型格式要求；编辑制作通知属使用条件 |
| `rsc_publishing_ai_policy` | 官方页面返回 403（站点拦截），无法自动核验 |
| `GB_T_7714_2025` | 官方平台仅提供元数据，标准正文不可公开获取，未摘录任何条款 |

`url_checked_date` 与 `verified_date` 分开记录：前者只表示链接可达，
后者表示内容已对照官方来源核对。

`usage_conditions` 与 `pending_verification` 分开：前者是应用该规范时必须满足的条件
（如 JCGM 要求先明确被测量与模型），不阻碍绑定；后者是记录本身的缺口，阻碍绑定。

BIPM GUMsuite 的 8 份文档 DOI 已全部在官方 PDF 文献清单中核对到。
Nature Materials 的 AIP 页面已摘录最大图宽 180 mm、最低 300 dpi、
5–7 pt 无衬线字体、Symbol 用于希腊字符、须用比例尺等规则，
并新增「不得超过最大宽度」的符合性检查。

## 阶段 13：知识管理与自动化成果生产

状态：**部分完成**。

| 任务 | 状态 | 证据 |
| --- | --- | --- |
| Markdown/Obsidian 输出 | 已完成并验证 | `src/research_workbench/knowledge.py`，笔记写入工作区 `knowledge/` |
| 文献卡片 | 已完成并验证 | `rwb knowledge card`；记录 DOI、阅读位置、阅读状态并链接所支持或反对的论断 |
| 实验报告 | 已完成并验证 | `rwb knowledge experiment-report`；列出登记字段并关联数据、运行与成果 |
| 科研周报 | 已完成并验证 | `rwb knowledge weekly`；按期间汇总登记变动、成果状态、论断状态与未解决事项 |
| Zotero 适配器 | 已实现待验证 | `src/research_workbench/zotero.py`、`rwb reference import-zotero`；按公开 schema 实现并用合成库测试，**未对真实 Zotero 库验证** |
| 成果复用 | 已完成并验证 | `rwb artifact reuse`；从已登记成果构建新形式，溯源链记录 derived_from，复用文件与源字节一致 |
| 论文与学位论文素材 | 未开始 | — |

笔记只渲染已登记对象、已记录事件与已声明局限，不生成无法追溯的文字。

## 阶段 14：统一人机交互

状态：**部分完成**。

| 任务 | 状态 | 证据 |
| --- | --- | --- |
| MCP Server | 已完成并验证 | `rwb mcp`；14 个只读或低风险工具，每个标明权限、副作用、风险等级与错误类型 |
| 审批类操作对 Agent 不可达 | 已完成并验证 | 批准、发布、生成、运行、导入均不在 MCP 工具集中 |
| 稳定 CLI 与 Python API | 已完成并验证 | `rwb` 命令与 `research_workbench` 包 |
| FastAPI 服务 | 已完成并验证 | `rwb web`；与 MCP 共用同一套操作定义，仅监听回环地址 |
| 本地 Web UI | 已完成并验证 | `rwb web` 在 `/` 提供单页界面：操作列表、参数表单、结果与元数据；只调用服务端登记的操作 |
| Agent 任务管理、人工审核界面 | 未开始 | — |

## 待决策事项

| 事项 | 说明 |
| --- | --- |
| `05_Research/` 是否迁出公开仓库 | 属大规模移动历史证据，需要明确授权后再执行 |
| `04_Toolkit` 拆分节奏 | 建议按渲染器逐个小步提交，每步保持回归测试通过 |
| 目标 Python 版本下限 | 当前 `requires-python = ">=3.11"`；需在 3.11 上实际跑通后再确认 |
