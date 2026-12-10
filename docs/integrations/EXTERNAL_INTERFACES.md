---
title: 外部科研仓库接口核查记录
version: '1.0'
status: partial_verification
updated: '2026-12-10'
scope: ArSpecTwin 与 spectra-platform 的实际接口，用于阶段 11 适配器设计
source: 2026-12-10 直接读取两个本地仓库的 pyproject.toml、CLI 定义与 README
---

# 外部科研仓库接口核查

本文件只记录**实际读取到**的内容。未执行、未验证的项目明确标注，不作推断。

## 核查范围与限制

| 项目 | 状态 |
| --- | --- |
| 读取 `pyproject.toml`、包布局、CLI 定义、README | 已完成 |
| 实际执行任一 CLI 命令 | **未执行** |
| 读取完整输入/输出数据 Schema | **未完成** |
| 核验两个仓库与本工作站在同一环境下的兼容性 | **未执行** |

## ArSpecTwin

| 项目 | 实际值 |
| --- | --- |
| 仓库 | <https://github.com/linkeyFuns/ArSpecTwin> |
| 发行包名 | `arspectwin` |
| 版本 | 0.2.0 |
| 许可 | **`Proprietary - research prototype`**（非开源） |
| Python 要求 | `>=3.12,<3.14` |
| 依赖 | matplotlib、numpy、scipy、pydantic、PyYAML、typer |
| 可选依赖 | `desktop`（PySide6）、`web`（FastAPI、uvicorn、python-multipart） |

### 命令行入口

| 命令 | 目标 |
| --- | --- |
| `arspec` | `arspectwin.cli:app`（typer） |
| `arspec-desktop` | `arspectwin.desktop.app:main` |
| `arspec-web` | `arspectwin.web:main` |
| `arspec-verify` | `arspectwin.verify:main` |

### `arspec` 顶层命令组

`data`、`instrument`、`model`、`simulate`、`experiment`、`gate`、`review`、`audit`、`run`，另有顶层 `info`。

已读到的子命令示例：

- `run validate`、`run synthetic`、`run validate-artifact`、`run backup`、`run restore`、`run validate-portable`
- `simulate wall-return-csv`、`simulate detector-band`、`simulate instrument-window`、`simulate export-instrument-window`、`simulate plot-instrument-window`
- `audit protocol-replay`、`audit context-identity`

### 包内模块

`atomic`、`atomic_io`、`common`、`datasets`、`desktop`、`experiment`、`forward`、`gates`、
`identifiability`、`infer`、`instrument`、`kinetics`、`learn`、`platform`、`portable`、
`review`、`run`、`schemas`、`simulate`、`spectra`、`verify`、`web`。

### 对适配器的约束

1. **许可为专有**。不得把 ArSpecTwin 的科学计算代码复制进本仓库，也不得假设可再分发。
   只能通过进程级接口调用。
2. **Python 版本区间不重叠于本工作区默认环境**（本仓库 `requires-python = ">=3.11"`，
   ArSpecTwin 要求 `<3.14`）。适配器必须在独立环境中以子进程方式调用，不能 `import`。
3. 未执行过任何 `arspec` 命令，**不得声称集成成功**。

## spectra-platform

| 项目 | 实际值 |
| --- | --- |
| 仓库 | <https://github.com/linkeyFuns/spectra-platform> |
| 发行包名 | `spectra-platform` |
| 版本 | 0.23.0（与 `VERSION` 首行一致，CI 有比对检查） |
| 许可 | MIT |
| Python 要求 | `>=3.10` |
| 核心依赖 | `numpy>=1.24`（其余为可缺省附加能力） |

### 命令行入口

`spectra` → `spectra_core.cli:main`（argparse）。

### 已读到的子命令

`import`、`summary`、`rules`、`operators`、`recipes`、`styles`、`plugins`、`run`、`batch`、
`darks`、`capabilities`、`find`、`trend`。

嵌套子命令：

- `index`：`build`、`stats`、`check`、`peaks`、`annotate`、`annotations`、`backup`、`restore`、`rebuild`
- `package`：`export`、`verify`、`show`、`import`

### 明确声明的边界（README 原文）

- 不采集：无仪器驱动、无串口/GPIB/USB 访问。
- 不改输入：输入目录只读，所有产物写到 `--out`。
- 不判断物理对错：只保证口径一致、可复现、限制可见。
- 不预置没有数据支撑的算法。
- 不做服务端：索引是单文件 SQLite。

### 对适配器的约束

1. 许可为 MIT，接口可自由调用；但仍应通过进程级接口调用以保持隔离。
2. 输入只读、产物写入 `--out`，与本工作区“原始数据只读”原则一致。
3. `index check` 的语义是“对照磁盘报告缺失/内容变化/未登记（不修复）”，
   与本工作区的失效检测目标一致，可作为外部一致性信号来源。
4. 未执行过任何 `spectra` 命令，**不得声称集成成功**。

## 阶段 11 适配器设计约束（基于以上核查）

| 约束 | 依据 |
| --- | --- |
| 适配器一律为子进程调用，不 `import` 外部包 | 许可与 Python 版本区间不同 |
| 统一接口必须描述：工具名称、版本、输入 Schema、输出 Schema、参数及单位、运行环境、输入输出摘要、运行状态、科学局限 | 任务书第十六节 |
| 不得假设任一仓库已实现计划中的功能 | 未执行验证 |
| 缺少真实接口验证时只能提供明确标注的测试适配器 | 任务书第十六节 |

## 下一步核查项

1. 在各自隔离环境中实际执行 `--help` 与只读命令，记录真实输出与退出码。
2. 读取两个仓库的输入/输出数据 Schema（尤其 `spectra_core.schemas`、`arspectwin.schemas`）。
3. 确认 ArSpecTwin 专有许可对“本仓库调用其 CLI”的具体限制条款。
