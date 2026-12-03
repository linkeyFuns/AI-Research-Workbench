---
title: 工作站完整包 WSL Linux 复现记录
version: '0.1'
updated: '2026-12-03'
status: quality_tools_and_five_templates_pass_wsl_same_host
scope: v2.67 工作站 ZIP 解压副本中的质量审查工具组及五种通用 Matplotlib 模板
source: 工作站 v2.67 ZIP、质量检查及 DEMO-006 精确依赖清单、模板 README 与示例输入
---

# 工作站完整包 WSL Linux 复现记录 v0.1

## 环境与范围

- 输入：AI-Research-Workbench-v2.67.zip，SHA-256 `54162753eb046001ca911887764e889c362e90037f119b7ef1be065916c7fc86`。
- 归档检查：736 个包项、735 条 `MANIFEST.sha256` 摘要；CRC 无错误，清单摘要失败 0。通过后才从压缩包临时解压运行。
- 环境：同一台 Windows 主机的 WSL2 Ubuntu 24.04.5 LTS、CPython 3.12.3；`uv 0.13.12` 创建临时虚拟环境。
- 安装 DEMO-006 精确绘图依赖和质量工具依赖：Matplotlib 3.11.1、NumPy 2.5.3、Pillow 12.3.0、PyYAML 6.0.3 等固定版本。`uv pip check` 成功。
- 执行目录为 `/tmp/AI-Research-Workbench_v2.67_full_20261203/AI-Research-Workbench` 解压副本；临时 venv、输出目录及 Matplotlib 配置目录均位于临时路径。未改动系统 Python。
- 五种绘图输入均为工作站的模拟 CSV，不含用户实验数据。

## 命令与结果

Windows 以一次 WSL 调用运行临时复现驱动：

    wsl -d Ubuntu -- python3 /mnt/c/Users/15418/AppData/Local/Temp/AI-Research-Workbench_v2.67_full_wsl.py

驱动在 WSL 中按包内清单创建环境、安装依赖并检查兼容性：

    /home/f15418/.local/bin/uv venv <temporary-venv> --python /usr/bin/python3
    /home/f15418/.local/bin/uv pip install --python <temporary-venv>/bin/python -r <extracted-workbench>/05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/requirements-demo-006.txt -r <extracted-workbench>/04_Toolkit/requirements-quality-check.txt
    /home/f15418/.local/bin/uv pip check --python <temporary-venv>/bin/python

质量工具组从解压副本执行：

    <temporary-venv>/bin/python -X utf8 <extracted-workbench>/04_Toolkit/quality_check.py --root <extracted-workbench>

模板脚本均从解压工作站目录运行，输出写入临时目录：

| 模板 | 脚本 | 退出码 | 输出文件数 | PNG SHA-256 |
| --- | --- | ---: | ---: | --- |
| 单曲线光谱 | `02_Templates/figures/spectrum_plot.py` | 0 | 7 | `de48399dd7b70c612a1db1ec5063405f872bede22cbe4adec8e58d422066f4c6` |
| 原始计数直方图 | `02_Templates/figures/histogram/histogram.py` | 0 | 8 | `c8a1b7970bf3908166ac0c00da085075087f3dac41bc3925fdbe09be72466aff` |
| 多面板折线 | `02_Templates/figures/multipanel_lines/multipanel_lines.py` | 0 | 7 | `c507f6e544e5d47b042362c38ca3379083d62c097ffc8ff83c026ec5a14acfd8` |
| 分组散点与区间 | `02_Templates/figures/scatter_uncertainty/scatter_uncertainty.py` | 0 | 7 | `07323b913b21f0738109e27e1227832fa632d02d748247518e1205b4cf7b56e8` |
| 显式单元二维图 | `02_Templates/figures/cell_map/cell_map.py` | 0 | 6 | `308d8e293c5f3a102fa0b002e0b78d71466f3758a9e075d15e2f231a7ebea8e9` |

五种模板均退出码 0，标准错误为空。以上五张 PNG 摘要与 v2.65 WSL 五模板报告中已逐张目视检查的文件完全相同。质量工具结果为：检查脚本整体退出码 0；24 份审查记录结构检查通过（记录结论仍均为 `needs_revision`）；167 项已映射证据摘要匹配、失败 0；未映射记录 0。

## 结论与限制

v2.67 包中的审查工具及五种通用绘图模板在记录的 WSL 环境可运行，且归档清单全部通过摘要核对。这是同一物理主机上的 Windows/WSL 用户空间验证，不代表第二实体设备、其他 Linux 发行版或全工作站所有工具均已验证。结构与摘要检查不评价科研证据的科学充分性；模板示例均为模拟数据，不验证用户实验结果、目标期刊适配、GUI 编辑保存重开或科学有效性。
