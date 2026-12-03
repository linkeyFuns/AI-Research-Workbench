---
title: 理论谱线图文摘要示例
version: '0.1'
status: internal_demo
updated: '2026-12-02'
scope: 阶段 04 图文摘要工作流试运行
source: DEMO-002 三种理论线形模型
---

# 理论谱线图文摘要示例

本图将 [DEMO-002 模型比较](../line_shape_comparison/README.md)组合成双语图文摘要草稿。高斯、洛伦兹和 Voigt 曲线的峰值均为 1，半高全宽均为 1 nm。两个面板使用同一模拟数据，分别以线性和对数坐标展示峰形及尾部。Voigt 模型参数 σ/γ 为 1。图中结论仅适用于本例参数，不包含实验结果或实际谱线归属。

| 语言 | 可编辑 SVG | PDF | 300 dpi PNG |
| --- | --- | --- | --- |
| 中文 | [SVG](abstract_zh.svg) | [PDF](abstract_zh.pdf) | [PNG](abstract_zh.png) |
| 英文 | [SVG](abstract_en.svg) | [PDF](abstract_en.pdf) | [PNG](abstract_en.png) |

[组合脚本](make_abstract.py)读取已归档的原图及数据图配置，生成新的 SVG 文件，输出路径必须尚不存在。原图模型、参数、模拟数据、绘图脚本与验证记录均保存在相邻的 `line_shape_comparison` 目录。嵌入图与原 SVG 的元素结构和属性一致，结果与来源哈希见 [verification.json](verification.json)。

中英文 PNG 已目视检查。PDF 实测 150 × 85 mm，最小文字 5.99 pt。原始碰撞检查中文 5 fail、英文 6 fail，按文字基线拆分后均为 0 fail、0 warn。故意重叠的负对照仍被检出。两份原始报告和复查报告保存在本目录。数据图完整样式检查、目标期刊的图文摘要要求、目标编辑软件和跨机器复现待核验。该示例保留数据图既有色板，未运行结构图 style_guard。
