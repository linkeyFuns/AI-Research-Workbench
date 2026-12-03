---
title: DEMO-002 WSL Linux 跨系统复现记录
version: '0.1'
updated: '2026-12-03'
status: wsl2_linux_replay_pass_alignment_pass_numerical_delta_observed
scope: 工作站 v2.62 在 Windows 11 主机 WSL2 Ubuntu 24.04.5 中执行 DEMO-002 绘图脚本
source: v2.62 ZIP 解压副本、案例 12 包依赖锁、Ubuntu Noto CJK 用户级字体
---

# DEMO-002 WSL Linux 跨系统复现记录 v0.1

## 环境与运行

- 系统：WSL2 Ubuntu 24.04.5 LTS（同一台 Windows 主机，不是第二台设备）。
- Python：CPython 3.12.3；隔离环境通过 `uv 0.13.12` 创建。12 项依赖按 [`requirements-demo-002-lines.txt`](requirements-demo-002-lines.txt) 安装；`uv pip check` 显示 12 项兼容。
- 绘图依赖：Matplotlib 3.11.1、NumPy 2.5.3、SciPy 1.18.1。
- 字体：用 Ubuntu `fonts-noto-cjk` 版本 `1:20230817+repack1-3` 安装到用户字体目录。本次中文和英文均指定 `Noto Sans CJK SC`；这不改变案例默认字体配置。
- 从 v2.62 ZIP 解压目录运行，无需外部样式或审计脚本参数：

  ```bash
  python -X utf8 plot_profiles.py --out "$HOME/.cache/ai-rw-demo002-v262-linux-noto" \
    --font-zh "Noto Sans CJK SC" --font-en "Noto Sans CJK SC"
  ```

## 结果

- 生成 10 个文件。中英文面板对齐审计均为 `PASS`，合计 fail 0、warn 0。
- Linux `profiles.csv` SHA-256：`1cbf4f61e5de9c4a032dff6fd3cd52de3b5b9a97e4a27407840f6c451a260366`。与 Windows 基准文件数值形状相同，为 1601 × 4；逐元素数组不完全相等，观测到最大绝对差 `1.1102230246251565e-16`。没有应用人为设置的数值容差，也不声称 CSV 字节一致。
- Linux 输出的中文 PNG 已目视检查，标题、轴标签、图例和曲线均可读；图片大小 137,619 bytes。英文 PNG 为 143,749 bytes。字体不同，因此不要求 PNG 与 Windows 字节一致。
- `provenance.json` 记录 Python、NumPy、SciPy、Matplotlib 和实际字体。

## 限制

本记录证明的是同机 Windows/WSL2 Linux 环境下的案例运行，不等于另一台 Linux 设备或所有发行版的验证。Noto 字体需在目标系统另行安装；目标软件编辑、PDF/SVG 字节一致性、打印和投稿适配未验证。跨系统浮点输出的微小数值差原因未查明。
