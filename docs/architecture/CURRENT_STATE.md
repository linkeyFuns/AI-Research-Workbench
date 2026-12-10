---
title: 全仓库现状审计
version: '1.0'
status: active
updated: '2026-12-10'
scope: 2026-12-10 对 main 分支的实际检查结果
source: 本轮直接读取工作区与执行测试所得
---

# 当前状态审计

本文件只记录**实际检查到**的状态。README、旧阶段报告与历史快照不作为功能可用性的依据。

## 审计基线

| 项目 | 实际值 |
| --- | --- |
| 分支 | `main`，与 `origin/main` 同步 |
| 起始提交 | `082940d docs: 修正 6 处指向旧快照路径的相对链接` |
| 工作区 | 干净，无用户未提交修改 |
| 受版本控制文件 | 827 |
| `MANIFEST.sha256` 条目 | 734 |
| Git LFS | 已启用，DEMO-006 原始数据包与部分光谱/波形文本走 LFS |
| 审计环境 | Windows 11，CPython 3.13.17（uv 0.13.13 创建的隔离环境） |

## 状态词表

| 状态 | 含义 |
| --- | --- |
| implemented | 已实现但不代表已验证 |
| tested | 已执行测试并取得证据 |
| verified | 已完成特定范围的验收 |
| partial | 部分实现或部分通过 |
| planned | 仅存在于计划中 |
| blocked | 受环境、权限或证据限制 |
| deprecated | 已弃用但可能仍需兼容 |

## 目录与模块现状

| 路径 | 实际内容 | 状态 |
| --- | --- | --- |
| `00_Standards/` | 22 个文件：5 份期刊规范、1 份计量规范、1 份参考文献规范、7 份出版机构 AI 政策、1 份学位论文规范及源文件 | implemented；官方现行版本未在本轮复核 |
| `01_Design_System/` | 视觉配置与设计约定 | implemented |
| `02_Templates/` | 图件、表格、报告模板及示例输出 | implemented；示例输出含历史验证产物 |
| `03_Assets/` | 色板、标注套件、矢量图元、素材目录 | implemented |
| `04_Toolkit/` | 18 个 Python 文件，共 3542 行 | 见下表 |
| `05_Research/` | 4 个案例：DEMO-001/002/004/006（等离子体光谱）、DEMO-003/005（材料科学） | implemented；含 CC BY 4.0 公开数据集 |
| `06_Deliverables/` | 63 份阶段报告与核验记录 | implemented；为历史记录，非当前功能证明 |
| `07_Quality_Reviews/` | 24 份六维审查 YAML | implemented |
| `08_Archive/` | 原始清单留档与核心快照 | implemented |
| `CHATGPT_CORE_SNAPSHOT.md` | 70 KB，由 `generate_core_snapshot.py` 从 7 份核心文件确定性生成 | implemented；属生成式上下文索引，不是唯一知识来源 |

## 工具链模块

| 模块 | 行数 | 职责 | 状态 |
| --- | --- | --- | --- |
| `research_layout.py` | 949 | 主题、SVG 画布、示意图、组合图、海报、PPT 渲染 | implemented；本轮未逐项回归 |
| `research_workbench.py` | 535 | 任务读取、输入快照、绘图调度、导出、报告 | implemented；端到端导出见下 |
| `export_svgs_with_inkscape.py` | 234 | Inkscape CLI 批量导出 | implemented；本机 blocked |
| `build_workbench_package.py` | 203 | 按 `MANIFEST.sha256` 构建 ZIP | tested |
| `batch_spectrum.py` | 125 | 批量光谱出图 | tested |
| `candidate_lines.py` | 95 | 谱线候选匹配 | tested |
| `quality_check.py` | 70 | 汇总审查与证据摘要检查 | tested |
| `review_inventory.py` | 96 | 审查记录结构检查 | tested |
| `verify_evidence_hashes.py` | 115 | 证据文件 SHA-256 核对 | tested |
| `check_markdown_links.py` | 87 | ZIP 内 Markdown 相对链接检查 | implemented |

## 本轮实际执行的测试

命令（工作目录 `04_Toolkit`）：

```powershell
python -X utf8 -m pytest -q -rs
```

| 结果 | 数量 | 说明 |
| --- | --- | --- |
| 通过 | 39 | 含打包器、批量光谱、谱线候选、审查清单、证据摘要、主题与版式回归，以及两项端到端生成测试 |
| 跳过 | 1 | 符号链接用例（系统权限） |
| 失败 | 0 | — |

`test_research_workbench.py` 的两项端到端测试覆盖图件、PPT、海报一次生成、PDF/PNG 导出与输入替换。
整改开始时这两项因 Inkscape 不可执行而跳过（基线 37 通过 / 3 跳过）；
安装官方便携版 Inkscape 1.4.4 后转为通过，**完整生成链路已在本机验收**。

## 跨平台实测（2026-12-10）

| 平台与解释器 | 新包测试 | 旧工具链测试 |
| --- | --- | --- |
| Windows 11 / CPython 3.13.17 | 110 通过 / 1 跳过 | 39 通过 / 1 跳过 |
| WSL Ubuntu 26.04 / CPython 3.11.18 | 98 通过 / 2 跳过 | 38 通过 / 2 跳过 |

Linux 上的跳过项全部来自环境限制，不是代码问题：

- 旧工具链 2 项：示例任务渲染中文，WSL 未安装 CJK 字体。
- 新包 2 项集成测试：同一原因，按字体可用性跳过。

Linux 生成链路另用纯英文任务单独实测（不依赖 CJK 字体）：状态 `generated`，
SVG 含 25 个原生文本节点、0 个位图，PPTX 为 3 页并嵌入 1 张图。

### 跨平台缺陷

`04_Toolkit/research_workbench.py` 的 `inkscape_path()` 只检查文件是否存在。
在 Linux 上它会命中仓库外 `_local_tools/Inkscape-1.4.4/inkscape/bin/inkscape.com`——
这是一个 Windows 可执行文件，Linux 无法执行。因此**旧工具链的 Inkscape 探测在 Linux 上会误报可用**。
`rwb doctor` 使用实际执行 `--version` 的探测方式，不会误报。

## 环境限制（实测）

| 能力 | 实际结果 |
| --- | --- |
| Inkscape | 官方便携版 1.4.4（`dcaf3e7, 2026-05-05`），位于仓库外的 `_local_tools/Inkscape-1.4.4/`；工具链按既有钩子自动识别 |
| Inkscape（Appx 版） | 系统另装有 Appx 1.4.40.0，但直接 `CreateProcess` 返回 `WinError 5`，不可用 |
| LibreOffice | 可用（`C:\Program Files\LibreOffice`，26.8.3.1） |
| pandoc | 不在 PATH |
| CJK 字体 | Microsoft YaHei、SimHei、SimSun 均已安装 |
| 全局 Python | 3.15.2，缺 PyYAML、python-pptx、pytest；本轮改用 uv 创建的 3.13 隔离环境 |

## 整改前缺失项

| 项目 | 整改前状态 |
| --- | --- |
| `pyproject.toml` / 依赖锁定 | 不存在；本轮已建立 `pyproject.toml` 与 `uv.lock` |
| 统一 CLI | 不存在，只有 `04_Toolkit` 下的独立脚本 |
| 科研对象模型与存储 | 不存在 |
| 发布门禁状态机 | 不存在；`report.json` 只有 `generated/draft/partial/failed` |
| 输入变化失效机制 | 不存在；`--replace-input` 只换文件重跑，不标记下游失效 |
| 数据分类与外部传输控制 | 不存在 |
| 密钥检测 | 不存在 |
| GitHub Actions | 不存在 |
| `docs/` 架构与决策记录 | 不存在 |
| `THIRD_PARTY_NOTICES.md` | 不存在（许可边界只写在 `LICENSE` 末尾） |
| 任务文件契约 | 无；`task.json` 由运行时逐字段读取，未知字段可能被静默忽略 |

## `05_Research/` 数据边界核查（2026-12-10）

针对“是否需要把 `05_Research/` 迁出公开仓库”做了逐案例核查，结论是**不需要迁移**。

| 案例 | 数据性质 | 来源 |
| --- | --- | --- |
| DEMO-001 | 公开参考数据 | NIST ASD 查询结果，四条示例记录 |
| DEMO-002 | 自建数学模拟 | 自行构造的数学模型；Voigt 定义取自 SciPy 文档 |
| DEMO-003 | 公开来源核对 + 工作站重绘几何 | Kaziev et al. 2025；Kurt J. Lesker 厂商 FAQ |
| DEMO-004 | 公开实验论文 | 见案例 README |
| DEMO-005 | 文献事实提取 | Zhang et al., Materials 2022（PMC 披露 CC BY 4.0）；明确“不复制论文图表” |
| DEMO-006 | 公开数据集 | Salden et al. 4TU.ResearchData，CC BY 4.0 |

全部案例的 README 都显式声明“不是用户实验数据”。仓库内**没有私有或保密科研数据**，
因此不满足迁移触发条件。迁移还会破坏既有证据链：24 份审查记录的 `evidence_paths`、
`04_Toolkit/evidence_hashes.yaml` 的 175 项摘要核对以及 `MANIFEST.sha256` 都指向这些路径。

## 已发现的差异与风险

1. **README 与 LICENSE 不一致**：`LICENSE` 声明 MIT 并列出三类除外内容，`README.md` 却写“本仓库目前没有声明统一的仓库级再使用许可”。以 `LICENSE` 为准，README 需更正。
2. **公开仓库内含研究案例数据**：`05_Research/` 位于公开仓库中，其中 DEMO-006 为 CC BY 4.0 公开数据集（已登记来源），其余案例为演练与模板数据。真实私有科研数据尚未进入仓库，但**边界机制在整改前不存在**。
3. **`--replace-input` 无失效语义**：更换输入后旧结论与旧人工审查不会被标记失效。
4. **状态词混用**：历史报告中“已完成”“已验证”缺少统一判定口径，本轮起统一使用上表状态词。
5. **规范现行性未复核**：`00_Standards/` 中的期刊与机构规范为历史整理，本轮未重新核验官方现行版本。
