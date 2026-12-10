---
title: 外部科研仓库接口核查记录
version: '1.0'
status: verified_by_execution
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
| 实际执行 CLI 命令 | **已执行**（见下文实测记录） |
| 读取完整输入/输出数据 Schema | 部分完成：已确认命令参数与输出清单结构 |
| 核验两个仓库与本工作站在同一环境下的兼容性 | 已在各自独立环境中验证 |

## 实测记录（2026-12-10）

两个仓库各自安装到独立虚拟环境后实际执行：

### spectra-platform

| 命令 | 结果 |
| --- | --- |
| `spectra --help` | 退出码 0，列出 15 个子命令 |
| `spectra operators` / `recipes` / `rules` / `styles` / `plugins` | 均输出 JSON |
| `spectra run --out DIR --recipe standard_single --json MANIFEST <csv>` | 退出码 0，状态 `ok`，写出 `curves.csv`、`peaks.csv`、`report.md` 与清单 |

`--json` 清单的每行含 `status`、`code`、`fidelity`、`outputs`、`object_id`、
`recipe_identity`、`processing_id`、`notes`、`output_signature`、`output_stale`。
`notes` 会写明被跳过的能力（本机缺 matplotlib 时写明已跳过出图）。

### ArSpecTwin

| 命令 | 结果 |
| --- | --- |
| `arspec --help` | 退出码 0，列出 9 个命令组 |
| `arspec info` | 输出 `ArSpecTwin 0.2.0` 与 `research prototype; no bundled atomic database or diagnostic claim` |
| `arspec run synthetic SPEC.json` | 退出码 0，标准输出为 JSON：`artifact_count`、`manifest_sha256`、`receipt_sha256`、`status`、`synthetic_test_only` |

`RunSpec` 必须为 JSON，含 `schema_version`、`config`、`output`、`reports_root`、`expected_sha256`；
`reports_root` 必须是已存在的目录。输出目录写出 `manifest.json`、`receipt.json`、
`result.json`、`result.npz`、`run.input.json`。命令明确声明“no scientific validation is implied”。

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

## 已实现的适配器

`src/research_workbench/external_tools.py`：

| 适配器 | 调用 | 输出映射 |
| --- | --- | --- |
| `spectra_run` | `spectra run --out DIR --recipe NAME --json MANIFEST <输入...>` | `params.output_map` 显式映射到清单中的文件名 |
| `arspec_synthetic` | `arspec run synthetic SPEC.json` | `params.output_map` 显式映射到输出目录中的文件 |

两者都把外部工具声明的科学局限写入运行记录：spectra 不判断物理对错；
ArSpecTwin 的合成运行不隐含科学验证。

可执行文件路径由操作者在注册工具时提供（`--spectra-cli`、`--arspec-cli`），
**不来自工作流定义文件**，因此工作流无法指定任意命令执行。

真实端到端案例见 [examples/external_tools](../../examples/external_tools/README.md)。

## 阶段 11 适配器设计约束（基于以上核查）

| 约束 | 依据 |
| --- | --- |
| 适配器一律为子进程调用，不 `import` 外部包 | 许可与 Python 版本区间不同 |
| 统一接口必须描述：工具名称、版本、输入 Schema、输出 Schema、参数及单位、运行环境、输入输出摘要、运行状态、科学局限 | 任务书第十六节 |
| 不得假设任一仓库已实现计划中的功能 | 未执行验证 |
| 缺少真实接口验证时只能提供明确标注的测试适配器 | 任务书第十六节 |

## 仍未核验

1. ArSpecTwin 专有许可对“本仓库调用其 CLI”的具体限制条款尚未确认。
2. 两个仓库的完整数据 Schema 未逐字段读取；适配器只依赖已实测的命令参数与清单字段。
3. 未在 Linux 上验证两个外部工具。
