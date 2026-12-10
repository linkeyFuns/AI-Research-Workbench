# AGENTS.md

面向人机协同的科研工作站。人类与 AI 使用同一套命令与数据，AI 不拥有科研判断权。

## 项目目标

把科研素材工作站升级为覆盖个人科研生命周期的统一平台：项目管理、实验记录、数据管理、
科学计算、文献与知识、证据与结论、学术规范、成果生产与质量审查、成果归档与发布。
定位：**A Standards-driven, Reproducible, Human–AI Collaborative Research Workspace.**

## 科研诚信原则（不可协商）

1. 科学正确性优先于视觉美观。
2. 科研诚信优先于生成效率。
3. 真实数据优先于生成式内容。
4. 正式学术规范优先于个人设计偏好。
5. 可复现、可编辑、可追溯优先于一次性成果。
6. 人类掌握最终科研判断权。
7. 证据不足时保留不确定性，不得虚构结论。

严禁：虚构实验数据、文献、DOI、仪器参数或结论；把模拟数据标为实验数据；
把 AI 生成图像冒充实验结果；未经授权修改原始数据；把未验证成果标记为正式通过；
把程序执行成功等同于科学正确；把代码存在等同于功能已验收。

## 仓库目录

| 路径 | 内容 |
| --- | --- |
| `src/research_workbench/` | 新包：对象模型、存储、门禁、失效、安全、CLI |
| `tests/` | 新包测试（`unit/`、`integration/`） |
| `schemas/` | 版本化 JSON Schema（由模型导出，勿手工编辑） |
| `04_Toolkit/` | 既有生成工具链，保持可用 |
| `00_Standards/` | 学术规范摘录 |
| `02_Templates/`、`03_Assets/` | 模板与素材 |
| `05_Research/` | 公开案例与示例数据 |
| `06_Deliverables/`、`07_Quality_Reviews/`、`08_Archive/` | 阶段记录、审查记录、归档 |
| `docs/` | 架构、决策与差距分析 |
| `examples/minimal_loop/` | 最小端到端闭环案例 |

真实科研工作区**不在本仓库内**，见 [SECURITY.md](SECURITY.md)。

## 当前开发任务

见 [ROADMAP.md](ROADMAP.md)。当前为阶段 09（工程治理与安全整改）与阶段 10（科研对象与本地工作区）。
阶段 11 及以后尚未开始，不得提前宣称完成。

## 推荐运行环境

- Python 3.11 及以上；本轮实际验证环境为 Windows 11 + CPython 3.13.17。
- 使用 `uv` 管理环境与依赖。
- 外部工具（Inkscape、LibreOffice、pandoc）按需安装，用 `rwb doctor` 探测实际可用性。

## 安装命令

```powershell
uv venv .local_validation/workbench-env --python 3.13
uv pip install --python .local_validation/workbench-env/Scripts/python.exe -e ".[generation,dev]"
```

Linux 下解释器路径为 `.local_validation/workbench-env/bin/python`。

## 测试命令

```powershell
# 新包
.local_validation/workbench-env/Scripts/python.exe -X utf8 -m pytest tests -q

# 既有工具链（工作目录 04_Toolkit，保持原有运行方式）
cd 04_Toolkit
../.local_validation/workbench-env/Scripts/python.exe -X utf8 -m pytest -q -rs
```

两套测试必须分别运行：新包与 `04_Toolkit` 存在同名模块 `research_workbench`，不要混在同一进程里收集。

## 架构约束

- 本地优先的模块化单体。不引入微服务、分布式执行、向量数据库或多智能体框架。
- 科研领域层不依赖 Web 框架、大模型 SDK 或前端框架。
- 所有入口复用同一套应用服务，不重复实现业务逻辑。
- 未实现的功能不创建空目录或占位模块。
- 不依赖某一家大模型厂商或某一个 Agent 客户端。

详见 [目标架构](docs/architecture/TARGET_ARCHITECTURE.md) 与 [ADR-0001](docs/decisions/ADR-0001-modular-monolith-and-workspace-boundary.md)。

## 科研数据保护规则

见 [SECURITY.md](SECURITY.md)。要点：原始数据只读；未知分类默认不外传；
凭据不进入提示词、日志或仓库；工作区路径不得逃逸。

## 代码修改规则

- 优先采用简单可靠的实现与成熟开源工具，避免重复造轮子。
- 公共接口具有明确类型与契约；未知字段必须报错，不得静默丢弃。
- 不得为了重构破坏现有可用功能；禁止无计划的大规模重写。
- 新功能必须考虑旧数据与旧任务兼容。
- 关键科研计算需有科学验证案例。
- 重要架构决策记录在 `docs/decisions/`。

## 文档更新规则

- 状态只使用：implemented、tested、verified、partial、planned、blocked、deprecated。
- 缺失验证环境时记录 `skipped` 或 `blocked`，不得写作 `passed`。
- 新增第三方内容前先登记到 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- `schemas/*.json` 由模型导出，修改模型后需重新生成。
- 历史快照与审查记录不得擅自删除或合并。

## Git 操作规则

- 默认只在本地提交或独立开发分支。
- 未经明确授权：不强制推送、不清理历史、不合并主分支、不发布 Release。
- 提交前检查 `git status` 与 `git diff`，排除临时文件与敏感数据。
- 不同类型的修改组织为逻辑清晰的提交。

## 任务验收标准

- 现有功能不退化（旧工具链测试结果与基线一致）。
- 有可复现的安装与运行方式。
- 有真实测试结果，而不是只有代码。
- 关键结论有证据文件或运行记录。

## Agent 汇报规范

开始任务时输出：目标、当前分支与提交、涉及模块、计划步骤、风险、验收标准。

执行过程中按有意义的工作单元汇报：当前阶段、已完成、正在处理、**实际验证结果**、遇到的问题、下一步。

禁止只输出“正在分析”“持续处理中”“测试基本通过”“整体运行正常”等无证据表述。

遇到问题时说明：发生了什么、可能原因、已执行的排查、支持判断的证据、替代方案、
是否影响核心目标、是否需要用户决策。

每轮结束输出最终开发报告：本轮结论、任务完成情况、代码与结构变更、科研可信度变化、
测试与验证、当前项目能力、用户使用指南、Git 版本信息、遗留问题、下一轮计划。

## 应避免的行为

- 虚构数据、文献、DOI、仪器参数或结论。
- 把模拟数据或 AI 生成图像当作实验结果。
- 未经授权修改、删除或覆盖原始数据与历史证据。
- 通过改写 YAML/JSON 把成果标记为已批准。
- 把程序执行成功等同于科学正确。
- 把未测试的环境标记为兼容。
- 为了展示技术能力引入不必要的复杂架构。
- 让工具无条件访问整个本地文件系统或执行任意 Shell 命令。
