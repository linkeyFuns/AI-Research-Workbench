---
title: Matplotlib 通用图模板复现记录
version: '0.1'
updated: '2026-12-03'
status: representative_templates_verified_same_host
scope: v2.58 ZIP 解压副本中的五种通用图模板，在 CPython 3.13.15 + Matplotlib 3.11.1 环境运行
source: 工作站随包 DEMO-006 Matplotlib 依赖锁、模板 README 示例命令及本机运行输出
---

# Matplotlib 通用图模板复现记录 v0.1

## 环境与输入

- ZIP：`AI-Research-Workbench-v2.58.zip`，先检查完整性，再解压至含中文路径的 Windows 临时目录。
- 执行目录：`C:\Users\15418\AppData\Local\Temp\AI科研工作站_v2.58_figure_replay_20261203_140639\AI-Research-Workbench`
- 环境：CPython 3.13.15；使用 [DEMO-006 精确依赖清单](../05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/requirements-demo-006.txt)安装 Matplotlib 3.11.1 与 10 个相关依赖；`pip check` 输出 `No broken requirements found.`
- 所有输入均为工作站内公开的人工模拟示例；本次没有使用实验数据。

## 执行命令与结果

各命令由隔离环境中的 `python.exe -X utf8` 运行；命令工作目录均为上列解压后的工作站根目录，输出写入临时目录。参数与随包 README 示例一致。

| 模板 | 输入 / 关键参数 | 退出码 | 输出文件数 |
| --- | --- | ---: | ---: |
| 单曲线光谱 `spectrum_plot.py` | `DEMO-002/theoretical_gaussian.csv`；`--wavelength-unit nm --medium unspecified --intensity-label "Intensity (a.u.)" --source-kind simulation` | 0 | 7 |
| 原始计数直方图 `histogram.py` | 模板模拟 CSV；`--bin-edges 0,1,2,3,4,5`；明确轴标签和模拟来源 | 0 | 8 |
| 多面板折线 `multipanel_lines.py` | DEMO-002 理论模拟 CSV；共享坐标与三面板标题 | 0 | 7 |
| 分组散点与区间 `scatter_uncertainty.py` | 模板模拟 CSV；明确区间解释、来源及坐标标签 | 0 | 7 |
| 显式单元二维图 `cell_map.py` | 模板模拟 2×3 网格；明确边界含义、颜色标签及 0–8 范围 | 0 | 6 |

直方图在同一环境、相同输入和参数下运行两次；两份 PNG 的 SHA-256 均为 `8d762d81dfc493b6ced70e567589a717ff2708ee14261d1c87ebfe2f8c0be569`，逐字节一致。各次运行均生成 SVG、PDF、PNG 和来源记录；文件数还包括输入、脚本、色板副本。

## 结论与限制

已有证据支持这五种模板在同一台 Windows 主机、CPython 3.13.15、Matplotlib 3.11.1 与本例字体环境下可从 ZIP 解压副本运行。重复渲染的一致性证据仅针对直方图 PNG。

这不是跨平台或另一台设备验证；未覆盖所有图模板、字体替换、目标编辑器保存重开、外部 `figure-style` 工作流，也不代表模板符合任何目标投稿规范。模板科学口径和审查状态没有变化。
