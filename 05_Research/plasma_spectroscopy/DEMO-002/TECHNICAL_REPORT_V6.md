---
title: 高斯模拟谱线绘图技术报告
report_id: DEMO-002-REPORT
version: '1.0'
status: internal_simulation
asset_version: output_v6
source: 工作站高斯模拟案例及 v6 输出
updated: '2026-12-01'
---

# 高斯模拟谱线绘图技术报告

## 结论及适用范围

单曲线工具完成了理论高斯谱线的 SVG、PDF 和 PNG 导出，并保存了复现所需的输入、绘图脚本和色板。内部试运行核对了峰值及文件来源（E01、E02）。研究类型为数学模拟，正式稿的规范、样式工具适用性和目标编辑软件仍待核验（E03）。

## 输入与来源

| 编号 | 数据类型 | 文件或正式来源 | 版本和口径 | 缺失信息与影响 |
| --- | --- | --- | --- | --- |
| D01 | 无噪声理论模拟 | [归档 CSV](output_v6/input.csv) | 495–505 nm，间隔 0.1 nm，强度为模型相对值 | 未指定空气或真空波长口径，不开展物种归属 |

## 方法与复现

模型为 `I(x) = exp[-0.5 × ((x − 500 nm) / 0.8 nm)²]`。绘图按输入行顺序进行，使用内置样式和归档色板。Matplotlib 版本为 3.11.1。输入、脚本及色板的版本与哈希见 [v6 运行记录](output_v6/provenance.txt)。

在本工作站根目录，用安装了 Matplotlib 的 Python 对归档脚本运行以下命令，输出路径应是新目录：

```text
python 05_Research/plasma_spectroscopy/DEMO-002/output_v6/spectrum_plot.py 05_Research/plasma_spectroscopy/DEMO-002/output_v6/input.csv --out ./report_v6_replay --palette 05_Research/plasma_spectroscopy/DEMO-002/output_v6/data_plot_palette.json --wavelength-unit nm --medium unspecified --intensity-label "Intensity (a.u.)" --source-kind simulation
```

## 结果与证据

| 证据编号 | 可检验的观察或数值 | 证据位置 | 不确定度或适用限度 |
| --- | --- | --- | --- |
| E01 | 101 行输入，峰位 500 nm，峰值 1 | [数据](output_v6/input.csv)与[模型说明](README.md) | 数值来自数学模型，未估计实测不确定度 |
| E02 | PDF 碰撞检查为 0 fail、0 warn | [PDF](output_v6/spectrum.pdf)与[碰撞报告](collision_report_v6.json) | 检查范围为 PDF 碰撞与几何 |
| E03 | 六维审查总体为需修改 | [审查记录](../../../07_Quality_Reviews/DEMO-002-v6-review.yaml) | 期刊要求、样式与软件兼容性待核验 |

## 审查与交付

归档成果包括 [SVG](output_v6/spectrum.svg)、[PNG](output_v6/spectrum.png)、PDF、输入、脚本、色板、运行记录及对应审查文件。报告复用[科研技术报告模板](../../../02_Templates/reports/TECHNICAL_REPORT_TEMPLATE.md)，适用范围是验证方法和记录证据。
