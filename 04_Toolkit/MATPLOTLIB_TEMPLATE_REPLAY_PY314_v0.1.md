---
title: Matplotlib 五种通用模板 CPython 3.14 复现记录
version: '0.1'
updated: '2026-12-03'
status: five_templates_pass_same_windows_host
scope: v2.64 ZIP 解压副本中五种 Matplotlib 图模板，在 Windows CPython 3.14.3 下运行
source: 工作站 DEMO-006 精确 11 项依赖清单、五种模板示例输入与 README 命令
---

# Matplotlib 五种通用模板 CPython 3.14 复现记录 v0.1

## 环境与范围

- 输入包：`AI-Research-Workbench-v2.64.zip`，从 ZIP 解压副本运行。
- 环境：Windows x86_64、CPython 3.14.3；新建临时虚拟环境。
- 依赖：从包内 `requirements-demo-006.txt` 安装 11 项精确版本，包括 Matplotlib 3.11.1、NumPy 2.5.3、Pillow 12.3.0。`pip check` 输出 `No broken requirements found.`
- 执行目录：`%LOCALAPPDATA%\Temp\AI-Research-Workbench_v2.64_template_replay_20261203\AI-Research-Workbench`；结果写入同一解压副本的 `_outputs_py314_v1`。该输出目录仅是临时复现结果，不属于源 ZIP。
- 五个输入均为工作站人工模拟示例；未使用实验数据。五项均以退出码 0 运行，并生成 SVG、PDF、PNG 和来源记录/输入副本。

## 运行结果

所有命令在上述解压目录执行，使用同一虚拟环境。`$out` 指临时输出根目录。

| 模板 | 调用参数摘要 | 退出码 | 输出文件数 | PNG SHA-256 |
| --- | --- | ---: | ---: | --- |
| 单曲线光谱 | `spectrum_plot.py` + DEMO-002 高斯模拟 CSV；nm、medium unspecified、Intensity (a.u.) | 0 | 7 | `86297fbd838bef7c0dea46f70bfdb66011105476fe85c426c1f851d7a263e476` |
| 原始计数直方图 | `histogram.py`；显式边界 0,1,2,3,4,5；2 组、30 条观测、5 箱 | 0 | 8 | `8d762d81dfc493b6ced70e567589a717ff2708ee14261d1c87ebfe2f8c0be569` |
| 多面板折线 | `multipanel_lines.py`；三面板 Gaussian/Lorentzian/Voigt，1601 行 | 0 | 7 | `715e14a0ef7bfc9b0e7dabca533eaf582dfa392fc2da8110b6f1b7382ea730ff` |
| 分组散点与区间 | `scatter_uncertainty.py`；2 组、8 行，非对称 y 区间按 README 说明标注为模拟区间 | 0 | 7 | `cda606192351cd738c5ebcdfef3d7e880ae59d6086735a09f61250aa1da36fe` |
| 显式单元二维图 | `cell_map.py`；显式 2×3 边界和值、颜色范围 0–8，无插值/裁剪 | 0 | 6 | `0cc15e1b5cfdf2503216908fc7607e8519d8148efd3a485b484e3559fa0397dd` |

五张 PNG 预览均已目视检查，轴标签、分组/面板、区间与单元边界可读。表中摘要仅供识别本次输出，不将 Python 3.14 文件宣称为 Python 3.13 的字节复刻；同机不同解释器的 PNG 字节相同性不是本报告的验收条件。

## 可复现命令

```powershell
python 02_Templates/figures/spectrum_plot.py 05_Research/plasma_spectroscopy/DEMO-002/theoretical_gaussian.csv --out $out/single_curve --wavelength-unit nm --medium unspecified --intensity-label "Intensity (a.u.)" --source-kind simulation
python 02_Templates/figures/histogram/histogram.py 02_Templates/figures/histogram/example_observations.csv --out $out/histogram --bin-edges "0,1,2,3,4,5" --value-label "Synthetic response (arbitrary units)" --title "Synthetic grouped observations (illustration only)" --source-kind simulation --source-reference "values invented for this software demonstration" --source-note "Synthetic values only; no physical interpretation"
python 02_Templates/figures/multipanel_lines/multipanel_lines.py 02_Templates/figures/multipanel_lines/example_profiles.csv --out $out/multipanel --titles "Gaussian,Lorentzian,Voigt" --x-label "Offset from center (nm)" --y-label "Normalized intensity (a.u.)" --source-kind simulation --source-reference "DEMO-002 theoretical line-shape simulation" --source-note "Existing data copied unchanged; no recalculation"
python 02_Templates/figures/scatter_uncertainty/scatter_uncertainty.py 02_Templates/figures/scatter_uncertainty/example_observations.csv --out $out/scatter_uncertainty --title "Synthetic observations (illustration only)" --x-label "Control value (arbitrary)" --y-label "Response (arbitrary)" --uncertainty-meaning "synthetic asymmetric interval; no probability interpretation" --uncertainty-reference "values invented for this software demonstration" --source-kind simulation --source-reference "workbench template illustration" --source-note "All values are synthetic placeholders"
python 02_Templates/figures/cell_map/cell_map.py 02_Templates/figures/cell_map/example_cells.csv --out $out/cell_map --x-label "x coordinate (arbitrary)" --y-label "y coordinate (arbitrary)" --color-label "Synthetic value (arbitrary)" --color-min 0 --color-max 8 --source-kind simulation --source-reference "values invented for this software demonstration" --source-note "Synthetic rectangular cells; no physical interpretation"
```

## 结论与限制

这扩展了已记录的同一 Windows 主机范围：五个代表性 Matplotlib 模板此前在 CPython 3.13.15 上运行，本次在 CPython 3.14.3 下均成功。它不证明第二实体设备、其他操作系统、全部模板、GUI 编辑保存重开、字体替代、目标投稿适配或科学有效性。质量审查状态与模板科学口径未因这次运行改变。
