---
title: DEMO-002 线形案例干净环境复现记录
version: '0.1'
updated: '2026-12-03'
status: clean_venv_replay_pass_png_identical_vector_bytes_differ
scope: CPython 3.13.15 环境下由固定依赖清单重建 DEMO-002 高斯/洛伦兹/Voigt 示意图
source: 工作站 v2.59 ZIP、requirements-demo-002-lines.txt、原案例 README 命令与输出记录
---

# DEMO-002 线形案例干净环境复现记录 v0.1

## 环境和命令

- 源包：`AI-Research-Workbench-v2.59.zip`；归档完整性检查通过后解压到含中文字符的 Windows 临时目录。
- 新建环境：CPython 3.13.15；未复用已有 venv。
- 工作站根目录执行：

  ```powershell
  py -3.13 -m venv %TEMP%\AI_Research_Workbench_DEMO002_clean_20261203_141407
  %TEMP%\AI_Research_Workbench_DEMO002_clean_20261203_141407\Scripts\python.exe -m pip install --disable-pip-version-check -r 05_Research\plasma_spectroscopy\DEMO-002\line_shape_comparison\requirements-demo-002-lines.txt
  %TEMP%\AI_Research_Workbench_DEMO002_clean_20261203_141407\Scripts\python.exe -m pip check
  ```

  安装清单锁定 Matplotlib 3.11.1、NumPy 2.5.3、SciPy 1.18.1 及其传递依赖；`pip check` 输出 `No broken requirements found.`

- 案例工作目录：`C:\Users\15418\AppData\Local\Temp\AI科研工作站_DEMO002_clean_20261203_141459\AI-Research-Workbench\05_Research\plasma_spectroscopy\DEMO-002\line_shape_comparison`
- 运行参数与案例 README 相同：`plot_profiles.py --out replay_clean --style-kernel %USERPROFILE%\.workbuddy\skills\figure-style\kernel.py --alignment-audit %USERPROFILE%\.workbuddy\skills\nature-figure\scripts\audit_panel_alignment.py`。隔离环境 Python 调用参数为 `-X utf8`；退出码 0。

## 结果

- 生成 10 个文件：中英文 SVG、PDF、PNG、面板对齐 JSON、`profiles.csv` 和 `provenance.json`。
- `profiles.csv` SHA-256 为 `7782d93371abf1ffd2ee66ac2d8349263d7009384dbf7a2e1f083f680bc1015c`，与归档案例完全一致。
- 中文及英文 PNG 均与 `output_v2` 归档图逐字节一致：中文 `4ae787e735a5d437d03ed2af824b74567c8431ea28d508229c0e09c52470619b`；英文 `fd3c7b320229728360b174bb40befeec92d31cc6fe9247cc7992ba4cdd316b63`。
- 中英文面板对齐审计均 `PASS`，fail 0、warn 0。
- PDF 与 SVG 均非字节一致；本报告不把它们描述为完全可复现。无需据此改变科研内容或审查结论。

## 限制

清单验证的是 CPython 3.13 的 Windows 依赖版本，不含外部 `figure-style` 与 `nature-figure` 辅助脚本。这两个脚本从当前用户的 `.workbuddy/skills` 目录调用，未包含在工作站 ZIP 中；因此本记录证明的是指定用户配置下的干净 Python 环境复现，不是单靠工作站 ZIP 的独立重建，也不是跨设备或跨操作系统复现。字体使用 Microsoft YaHei 与 Arial；换机还需验证字体可用性。
