---
title: 工作站质量审查工具组 WSL Linux 复现记录
version: '0.1'
updated: '2026-12-03'
status: passed_on_wsl_same_host
scope: v2.66 工作站 ZIP 解压副本中的审查结构与已映射证据摘要核验
source: 工作站 v2.66 ZIP、requirements-quality-check.txt 与 quality_check.py
---

# 工作站质量审查工具组 WSL Linux 复现记录 v0.1

## 环境与范围

- 输入：AI-Research-Workbench-v2.66.zip，SHA-256 为 40fe69a889a0a9edc49b07a4d21772eca5a8e67b61e47dde2111b30692b5cf58。
- 先检查 ZIP CRC、734 个包项及 733 条 MANIFEST.sha256 记录；全部摘要匹配后才解压运行。
- 环境：同一 Windows 主机内的 WSL2 Ubuntu 24.04.5 / CPython 3.12.3。用临时虚拟环境按 requirements-quality-check.txt 安装 PyYAML 6.0.3；没有改动系统 Python。uv pip check 成功。
- 执行目录为 v2.66 ZIP 临时解压副本中的 AI-Research-Workbench；质量检查的根目录参数指向同一解压副本。
- 检查对象是审查记录结构和已登记证据文件摘要映射，不评价科学证据内容、正式规范适用性或科研结论。

## 命令与结果

Windows 调用一次性 WSL 驱动：

    wsl -d Ubuntu -- python3 /mnt/c/Users/15418/AppData/Local/Temp/AI-Research-Workbench_v2.66_quality_wsl.py

驱动在 WSL 中完成清单检查、解压、隔离环境安装与检查，然后从解压副本执行：

    <temporary-venv>/bin/python -X utf8 <extracted-workbench>/04_Toolkit/quality_check.py --root <extracted-workbench>

| 检查 | 结果 |
| --- | --- |
| ZIP CRC 与清单 | 734 个包项；733 条摘要；失败 0 |
| Python / PyYAML | CPython 3.12.3 / PyYAML 6.0.3 |
| uv pip check | 成功 |
| quality_check.py | 退出码 0 |
| 审查记录结构 | 24 份，全部结构检查通过；状态均为 needs_revision |
| 证据摘要 | 167 项匹配，失败 0；未映射记录 0 |

## 结论与限制

工作站 v2.66 中的质量检查工具组可在该 WSL Linux 环境运行，且从归档解压副本取得相同的审查数量和摘要核验结果。这是同一物理主机的 WSL 用户空间验证，不代表第二实体设备、其他发行版或全部工作站绘图与文档工具已验证。检查器只验证记录结构和被登记文件的字节摘要，不判定其证据是否科学充分，也不改变 needs_revision 结论。
