---
title: 差距分析
version: '1.0'
status: active
updated: '2026-12-10'
scope: 任务书要求与本轮实际完成情况的对照
source: docs/architecture/CURRENT_STATE.md 与本轮实现、测试结果
---

# 差距分析

优先级：**P0** 影响科研安全或可信度；**P1** 影响工程可持续性；**P2** 影响长期扩展。

状态使用 [当前状态审计](CURRENT_STATE.md) 中的状态词表。

## P0：科研安全与可信度

| # | 要求 | 整改前 | 本轮结果 | 状态 |
| --- | --- | --- | --- | --- |
| 1 | 公开仓库与私有工作区分离 | 无边界机制 | `workspace.yaml` + 路径约束 + 符号链接逃逸检查 + 工作区在仓库之外 | implemented / tested |
| 2 | 数据分类 | 不存在 | `public/internal/confidential/restricted`；未知分类默认拒绝外部传输 | implemented / tested |
| 3 | 原始数据保护 | 不存在 | `datasets/raw` 写入拒绝、登记摘要比对、覆盖导入拒绝 | implemented / tested |
| 4 | 密钥检测与日志脱敏 | 不存在 | `rwb scan-secrets`、CI 扫描受控文件、报告不回显凭据、绝对路径脱敏 | implemented / tested |
| 5 | 许可证与第三方登记 | 仅 `LICENSE` 末尾例外说明，README 表述与 LICENSE 冲突 | 新增 `THIRD_PARTY_NOTICES.md`，README 更正 | implemented |
| 6 | 成果发布门禁 | 只有 `generated/draft/partial/failed` | 六态生命周期 + 机器检查/人工审查/批准分别记录；批准绑定内容哈希 | implemented / tested |
| 7 | 禁止 Agent 仅改文件即批准 | 无约束 | 批准只存在于门禁表；篡改对象负载无法产生批准（已有回归测试） | implemented / tested |
| 8 | 输入变化与证据失效 | `--replace-input` 只换文件重跑 | 按内容摘要检测变更，向下游传播 `stale`，使批准失效并给出复核清单 | implemented / tested |
| 9 | 真实私有数据是否已进入仓库 | 未发现 | 本轮扫描未发现凭据；`05_Research/` 为公开数据集与演练数据 | verified（限本轮扫描范围） |

## P1：软件工程标准化

| # | 要求 | 整改前 | 本轮结果 | 状态 |
| --- | --- | --- | --- | --- |
| 10 | 标准 Python 包 | 无 `pyproject.toml` | `pyproject.toml`、可选依赖、`rwb` 入口、`uv.lock` 已生成 | implemented |
| 11 | 依赖锁定 | 分散在多个 requirements 文件 | 核心依赖入 `pyproject.toml`，`uv.lock` 已生成 | implemented |
| 12 | `rwb doctor` | 不存在 | Python、依赖、外部工具、字体、工作区、可用与不可用能力及修复建议 | implemented / tested |
| 13 | 核心代码模块化 | 两个大文件承担全部职责 | 新包按职责拆分；`04_Toolkit` 保留兼容入口未迁移 | partial |
| 14 | 统一任务 Schema | `task.json` 靠运行时逐字段读取 | 科研对象与 `task.json` 均有 Pydantic 契约与版本化 JSON Schema；未知字段拒绝 | implemented / tested |
| 15 | 自动化测试 | 8 个测试文件，无统一入口 | 新增 110 项测试；新旧测试均通过 | implemented / tested |
| 16 | 持续集成 | 不存在 | 7 个任务全部通过（Windows/Linux、Python 3.11/3.13、新旧测试、Schema、审查与证据、链接、凭据、打包） | implemented / verified |
| 17 | 旧 `task.json` 兼容 | — | 旧入口完全未改动；两份既有示例任务通过新契约校验 | verified |

## P2：长期能力

| # | 要求 | 本轮结果 | 状态 |
| --- | --- | --- | --- |
| 18 | 科研工作流引擎（DAG） | 串行 DAG、依赖验证、循环检测、失败传播、内容缓存、审核要求与真实端到端案例已实现；外部工具适配器与并行执行未实现 | partial |
| 19 | 学术规范引擎 | 统一登记、机器可执行图件规则、缺口记录、锚点绑定已实现；15 份全部核验并可绑定，共 109 条规则 | implemented / tested |
| 20 | 证据链与 Claim 管理 | Claim 与 Reference 对象、证据关联、接受门禁与成果发布约束已实现 | implemented / tested |
| 21 | Zotero / Obsidian 适配 | 未实现 | planned（阶段 13） |
| 22 | ArSpecTwin / spectra-platform 适配 | 两个 CLI 均已实际执行验证并实现适配器；真实端到端案例已跑通 | implemented / tested |
| 23 | FastAPI / Web UI / MCP Server | 架构预留，未创建占位模块 | planned（阶段 14） |
| 24 | 科学验证测试（数值、单位、不确定度） | 59 项已实现：SI 常数与光子能量、Edlen 空气折射率、高斯/洛伦兹/Voigt 线形（含对直接卷积的 0.02% 验证）、GUM 一阶传播（含相关情形）、波长标定与强度处理 | implemented / tested |

## 本轮明确未做的事

| 事项 | 原因 |
| --- | --- |
| 迁移或删除 `05_Research/` | 属“大规模删除历史证据”，需要额外明确授权 |
| 拆分 `research_layout.py` / `research_workbench.py` | 会触及已验证的渲染链路；本轮先建立新包与门禁，迁移留待后续小步提交 |
| 清理 Git 历史 | 未发现需要清理的敏感信息；且属需授权操作 |
| 生成 `uv.lock` | 已在第二轮生成；Linux 与 Python 3.11 仍未实跑 |
| 复核 `00_Standards/` 官方现行版本 | 需逐项访问官方来源，属阶段 12 |

## 仍存在的风险

| 风险 | 等级 | 说明 |
| --- | --- | --- |
| 外部工具未在 CI 验证 | P2 | CI 不安装 spectra-platform 与 ArSpecTwin，相关集成测试在 CI 上整体跳过 |
| 公开仓库仍含案例数据 | P2 | 已逐案例核查：全部为公开数据、文献提取事实或明确标注的模拟数据，无私有数据，不满足迁移触发条件 |
| `04_Toolkit/vendor/` 授权未核验 | P0 | 两份脚本无许可声明却位于公开仓库；按用户指示保留待核验 |
| 规范现行性未复核 | P1 | 正式任务绑定规范版本前必须重新核验官方来源 |
| 外部工具未在 Linux 验证 | P1 | 两个外部 CLI 只在 Windows 上实际执行过 |
| 旧工具链 Inkscape 探测在 Linux 误报 | P1 | `inkscape_path()` 只判断文件存在；Linux 上会命中 Windows 可执行文件。`rwb doctor` 的探测不受影响 |
