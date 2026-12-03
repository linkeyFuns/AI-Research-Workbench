---
title: 光谱曲线模板使用说明
version: '0.1'
status: prototype
updated: '2026-12-01'
scope: 一条连续光谱曲线
source: 项目绘图规范与本机 figure-style
---

# 光谱曲线模板使用说明

模板读取 UTF-8 CSV，首行为 wavelength,intensity，后续每行为两个有限数值，波长必须严格递增。模板不进行背景扣除、归一化、排序、拟合或谱线归属。每次使用新的输出目录，以避免覆盖已有结果。

在项目根目录，使用安装了 Matplotlib 的 Python 调用 `spectrum_plot.py`，指定输入 CSV、`--out` 输出目录、`--wavelength-unit`、`--medium`、`--intensity-label` 和 `--source-kind`。未提供 `--style-kernel` 时使用脚本内的便携默认样式；也可通过该参数指定外部 figure-style 内核以延续已有工作流。本机内核路径为 `C:/Users/15418/.workbuddy/skills/figure-style/kernel.py`。`--medium` 接受 air、vacuum、unspecified，`--source-kind` 接受 experiment、simulation、public。

例如，在工作站根目录运行（输出目录必须不存在）：

```text
python 02_Templates/figures/spectrum_plot.py 05_Research/plasma_spectroscopy/DEMO-002/theoretical_gaussian.csv --out ./spectrum-output --wavelength-unit nm --medium unspecified --intensity-label "Intensity (a.u.)" --source-kind simulation
```

实际任务必须填写正确的单位、波长口径、强度含义和来源类型。新输出包括 SVG、PDF、PNG、输入副本、运行脚本副本、色板副本和处理记录；如提供外部内核或版式配置，也分别保存副本。记录包含对应 SHA-256。副本不是原始数据的独立备份，仍需按资产管理单独归档。分享前核查数据、路径及外部代码的许可和保密要求。页面为 150 × 85 mm，PNG 为 300 dpi，这些是本机初始设置，期刊要求应单独核验。图形结果还需按 [科研绘图规范](../../SCIENTIFIC_FIGURE_STANDARD.md) 和 [质量审查](../../QUALITY_CONTROL.md) 检查。

从输出目录重运行时，使用其中的 `spectrum_plot.py` 和 `input.csv`，通过 `--palette` 显式指定同目录的 `data_plot_palette.json`；如原运行使用了外部内核或配置，还要分别指定保存的 `style_kernel.py`、`profile.json` 及原参数。仍需兼容的 Python、Matplotlib、字体和其他外部内核依赖。2026-12-01 在同一环境中使用归档脚本、输入和色板重新运行，PNG 像素一致；该结果不保证不同机器、字体或版本的输出一致。

模板依赖 Python 和 Matplotlib；换机需安装兼容依赖，外部样式内核仅在显式指定时需要。内置样式为便携默认值，并非投稿规范，也不保证与外部内核输出逐字节一致。记录包含脚本摘要和采用的样式来源；缺少指定字体时 Matplotlib 可能回退字体，换机需复核。曲线颜色来自 [数据图色板](../../01_Design_System/data_plot_palette.json)，遵循本机数据图和结构图色板分离的既有约定。可选 --profile 接收本机版式 JSON，目前仅使用正文大小、字体首选、背景和文字颜色；它不完成整套 SVG 角色标记。使用该选项后的实测图在 150 mm 宽时字体较大，且 style_guard 未通过。当前为原型，正式交付前须完成版式适配和复审。

2026-12-01 已在同一 Windows 机器的新建虚拟环境中单独安装 Matplotlib 3.11.1（Python 3.13.14），将脚本、默认色板和模拟 CSV 复制至临时目录，未提供外部内核而成功生成三种格式，并核对输入副本、脚本哈希和 SVG 文字元素。首次尝试使用 `--system-site-packages` 未找到 Matplotlib；独立安装后成功。这不证明其他操作系统、其他依赖版本或另一台机器的兼容性。
