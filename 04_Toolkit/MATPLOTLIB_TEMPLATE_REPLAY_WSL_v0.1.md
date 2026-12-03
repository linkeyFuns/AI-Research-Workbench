---
title: Matplotlib 五种通用模板 WSL Linux 复现记录
version: '0.1'
updated: '2026-12-03'
status: five_templates_pass_wsl_same_host
scope: v2.65 ZIP 解压副本中五种通用 Matplotlib 模板，在同一 Windows 主机的 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 下运行
source: 工作站 v2.65 ZIP、DEMO-006 精确依赖清单、五种模板示例输入与 README 参数
---

# Matplotlib 五种通用模板 WSL Linux 复现记录 v0.1

## 环境与范围

- 输入包：AI-Research-Workbench-v2.65.zip；先验证 ZIP CRC 与 731 条清单摘要，再从 ZIP 解压副本运行。归档共 732 项，包 SHA-256：39c5831bed62edb25089503b027c98eafd493de6620cb2b54fc7da041d6e63ce。
- 环境：同一台 Windows 主机内的 WSL2，Ubuntu 24.04.5 LTS、CPython 3.12.3；以 /usr/bin/python3 创建独立临时虚拟环境，没有修改系统 Python。
- 依赖：用 uv 0.13.12 按包内 requirements-demo-006.txt 安装相同的 11 项精确版本，包括 Matplotlib 3.11.1、NumPy 2.5.3、Pillow 12.3.0。uv pip check 成功，11 个已安装包兼容。
- 解压目录：/tmp/AI-Research-Workbench_v2.65_linux_20261203_1518/AI-Research-Workbench；临时虚拟环境：/tmp/AI-Research-Workbench_v2.65_py312_20261203_1518。WSL 临时目录在执行间会清理，因此解包、装依赖、运行模板及摘要提取在同一轮完成。
- 五个输入均为包内模拟示例，不含用户实验数据；五项均退出码 0，生成多格式图像和来源记录，未报告运行时标准错误。

## 运行结果

| 模板 | 退出码 | 输出文件数 | PNG SHA-256 |
| --- | ---: | ---: | --- |
| 单曲线光谱 | 0 | 7 | de48399dd7b70c612a1db1ec5063405f872bede22cbe4adec8e58d422066f4c6 |
| 原始计数直方图 | 0 | 8 | c8a1b7970bf3908166ac0c00da085075087f3dac41bc3925fdbe09be72466aff |
| 多面板折线 | 0 | 7 | c507f6e544e5d47b042362c38ca3379083d62c097ffc8ff83c026ec5a14acfd8 |
| 分组散点与区间 | 0 | 7 | 07323b913b21f0738109e27e1227832fa632d02d748247518e1205b4cf7b56e8 |
| 显式单元二维图 | 0 | 6 | 308d8e293c5f3a102fa0b002e0b78d71466f3758a9e075d15e2f231a7ebea8e9 |

五张 Linux PNG 已逐张目视检查，文字、坐标、图例、不确定度标记和单元格边界可读。Linux PNG 摘要仅标识此轮文件，不要求与 Windows PNG 字节一致。

## 可复现命令与执行方式

先在 Windows 临时目录准备本轮 v2.65 ZIP 与一次性复现驱动，再在一条 WSL 调用中按以下步骤完成，避免 WSL 临时文件被会话清理：

    wsl -d Ubuntu -- python3 /mnt/c/Users/15418/AppData/Local/Temp/AI-Research-Workbench_v2.65_linux_replay.py

驱动创建隔离 venv 并执行：

    /home/f15418/.local/bin/uv venv <temporary-venv> --python /usr/bin/python3
    /home/f15418/.local/bin/uv pip install --python <temporary-venv>/bin/python -r <extracted-workbench>/05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/requirements-demo-006.txt
    /home/f15418/.local/bin/uv pip check --python <temporary-venv>/bin/python

随后在解压工作站目录，以 venv Python 分别运行包内 spectrum_plot.py、histogram.py、multipanel_lines.py、scatter_uncertainty.py 与 cell_map.py，使用各自 README 中的模拟 CSV、显式参数和 provenance 标注；每次单独设置 MPLCONFIGDIR，收集退出码、标准输出/错误、输出文件数及 PNG SHA-256。报告中的具体输入、参数和口径沿用包内模板说明；本次临时驱动不作为工作站运行时依赖或正式工具发布。

## 结论与限制

五种通用模板均可在记录的 WSL Ubuntu / CPython 3.12 环境中成功运行，补充了在同一物理主机上 Windows CPython 3.13.15、3.14.3 之外的 Linux 用户空间运行证据。这不是第二台实体设备验证，也不代表所有 Linux 发行版、字体环境、全部工作站工具、GUI 编辑保存重开、投稿格式或科学有效性已验证。该模板复现不得与 DEMO-002 独立案例跨系统数值比较混为一谈。
