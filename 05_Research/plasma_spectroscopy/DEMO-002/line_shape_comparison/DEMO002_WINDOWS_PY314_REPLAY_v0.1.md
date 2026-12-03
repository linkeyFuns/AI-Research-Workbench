---
title: DEMO-002 Windows CPython 3.14 复现记录
version: '0.1'
updated: '2026-12-03'
status: clean_python314_replay_pass_outputs_identical
scope: 工作站 v2.62 ZIP 解压副本在 Windows CPython 3.14.3 中运行 DEMO-002 理论线形案例
source: v2.62 ZIP、requirements-demo-002-lines.txt、包内样式与面板审计脚本
---

# DEMO-002 Windows CPython 3.14 复现记录 v0.1

## 环境和命令

- 操作系统：Windows x86_64；解释器 CPython 3.14.3。
- 来源包：`AI-Research-Workbench-v2.62.zip`，完整性检查后解压到 `%LOCALAPPDATA%\Temp\AI科研工作站_v2.62_Py314\AI-Research-Workbench`。
- 新建 venv，按案例 12 项锁定文件安装依赖；`pip check` 输出 `No broken requirements found.`。
- 案例运行未传入外部样式或审计脚本参数：

  ```powershell
  py -3.14 -m venv %LOCALAPPDATA%\Temp\AI_Research_Workbench_DEMO002_py314_20261203
  %LOCALAPPDATA%\Temp\AI_Research_Workbench_DEMO002_py314_20261203\Scripts\python.exe -m pip install -r 05_Research\plasma_spectroscopy\DEMO-002\line_shape_comparison\requirements-demo-002-lines.txt
  %LOCALAPPDATA%\Temp\AI_Research_Workbench_DEMO002_py314_20261203\Scripts\python.exe -m pip check
  %LOCALAPPDATA%\Temp\AI_Research_Workbench_DEMO002_py314_20261203\Scripts\python.exe -X utf8 "$case\plot_profiles.py" --out $out
  ```

## 结果

- `provenance.json` 记录 Python 3.14.3、NumPy 2.5.3、SciPy 1.18.1 和 Matplotlib 3.11.1；生成 10 个文件。
- CSV、中文/英文 PNG 和两份面板对齐 JSON 均与包内 `output_v2` 基准摘要一致。CSV SHA-256：`7782d93371abf1ffd2ee66ac2d8349263d7009384dbf7a2e1f083f680bc1015c`；中英文 PNG 摘要分别为 `4ae787e735a5d437d03ed2af824b74567c8431ea28d508229c0e09c52470619b` 和 `fd3c7b320229728360b174bb40befeec92d31cc6fe9247cc7992ba4cdd316b63`；两份审计均 PASS、fail 0、warn 0。
- 输出和摘要文件都记录在工作站 ZIP 解压副本与 `%LOCALAPPDATA%\Temp\AI-RW-v262-Py314`。

## 限制

本记录覆盖同一 Windows x86_64 主机上的 CPython 3.14.3，不代表第二设备、其他操作系统、GUI 编辑保存重开或目标期刊适配。它与既有 CPython 3.13.15 和 WSL Ubuntu 24.04.5 / CPython 3.12.3 证据合并后，仍不构成全工作站跨平台验收。
