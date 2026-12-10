---
title: 目标架构
version: '1.0'
status: active
updated: '2026-12-10'
scope: 本地优先的模块化单体架构
source: 本轮架构决策，见 docs/decisions/ADR-0001
---

# 目标架构

采用**本地优先的模块化单体**（Modular Monolith）。本轮不引入微服务、分布式执行、向量数据库或多智能体框架。

## 分层

```text
交互层      CLI (rwb)  ·  Python API  ·  （预留）FastAPI / Web UI / MCP Server
                 │
应用服务层  registry · gate · invalidation · pipeline
                 │
科研领域层  models（Project/Experiment/Dataset/Run/Artifact/Review）
                 │
工作流执行层 （阶段 11，本轮未实现）
                 │
科研工具层  generation → 04_Toolkit（绘图、SVG、PPT、海报、文档）
                 │
学术治理层  standards（阶段 12，本轮未实现） · gate（发布门禁）
                 │
基础设施层  config · paths · hashing · db · safety
```

### 交互层

所有入口调用同一套应用服务，不重复实现业务逻辑。本轮只实现 CLI 与 Python API；
FastAPI、Web UI 与 MCP Server 在架构上预留位置，但**未创建占位模块**。

### 应用服务层

| 模块 | 职责 |
| --- | --- |
| `registry` | 对象创建、查询、版本、文件登记、关系、追溯、审计事件 |
| `gate` | 成果生命周期状态机、机器检查记录、人工审查与正式批准、发布 |
| `invalidation` | 输入变化检测与下游失效传播 |
| `pipeline` | 最小科研闭环编排：登记数据 → 运行工具 → 登记成果 → 机器检查 |

### 科研领域层

`models` 只定义科研对象、业务规则、状态枚举与科学语义，**不依赖** Web 框架、大模型 SDK 或前端框架。
所有模型 `extra="forbid"`：未知字段报错而不是静默丢弃。

### 科研工具层

现有 `04_Toolkit` 保持原样继续工作。`generation` 以子进程方式调用它，
避免两套同名 `research_workbench` 命名空间冲突，也避免渲染崩溃污染科研索引。

### 学术治理层

本轮只实现发布门禁。规范引擎（规则版本、机器可执行规则、冲突记录）属阶段 12。

### 基础设施层

| 模块 | 职责 |
| --- | --- |
| `config` | `workspace.yaml` 解析；工作区路径来自配置，不硬编码个人绝对路径 |
| `paths` | 工作区路径约束与符号链接逃逸检查 |
| `hashing` | 文件摘要与内容哈希（稳定 ID 与内容哈希职责分离） |
| `db` | SQLite 索引、迁移、备份、可读导出 |
| `safety` | 数据分类、外部传输控制、原始数据保护、密钥检测、日志脱敏 |

## 数据边界

```text
公开软件仓库（本仓库）          私有科研工作区（仓库之外）
├── src/  tests/  docs/         ├── workspace.yaml
├── 04_Toolkit/ 02_Templates/  ├── projects/ experiments/
├── 00_Standards/ 03_Assets/    ├── datasets/raw  datasets/processed
└── examples/（公开示例数据）   ├── runs/ artifacts/ reviews/
                                └── backups/
```

工作区位置通过 `--workspace`、`RWB_WORKSPACE` 或当前目录确定，支持 Windows 与 Linux 路径。

## 存储策略

- 结构化索引与对象关系：SQLite（`workspace/.rwb/index.sqlite3`）。
- 大型原始数据、图像、PDF、模型文件：保留在文件系统，数据库只记录路径与摘要。
- 文件索引可从对象负载重建（`registry.reindex_files()`）。
- 不把大规模光谱矩阵或科研图像存入 SQLite。

## 内容哈希与流程状态

内容哈希只覆盖**科学内容**，不覆盖 `status`、`state`、`version`、`created_at`、`updated_at`。
这样发布门禁的状态迁移不会使已记录的批准自我失效，而内容一旦变化，旧批准立即失效。

## 成果生命周期

```text
draft → generated → machine_checked → human_reviewed → approved → released
```

同时支持 `needs_revision`、`rejected`、`blocked`、`stale`、`superseded`。
生成状态、机器检查状态与人工审查状态分别记录，可独立失效。

## 扩展点

| 扩展 | 方式 |
| --- | --- |
| 新增科研对象 | 在 `models.OBJECT_MODELS` 注册模型，Schema 自动导出 |
| 新增领域元数据 | 使用 `Experiment.domain`，由领域扩展 Schema 校验，不硬编码进通用模型 |
| 新增渲染器 | 在 `04_Toolkit` 增加模板脚本；`pipeline` 不需要改动 |
| 新增交互入口 | 调用 `registry`/`gate`/`pipeline`，不复制业务逻辑 |
