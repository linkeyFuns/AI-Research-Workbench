---
title: 反应磁控溅射装置海报草稿
version: '1.0'
status: internal_demo
updated: '2026-12-02'
scope: A3 纵向教学海报版面试运行
source: DEMO-003 装置图及海报内容示例
---

# 反应磁控溅射装置海报草稿

海报采用 A3 纵向工作画布，展示通用 Ar/O₂ 直流装置与气路。器件几何、膜厚和箭头均为示意，实验结果及具体机台参数待核验。正式展示尺寸及要求以目标活动官方资料为准。

[可编辑 SVG](poster_zh.svg) · [PDF](poster_zh.pdf) · [150 dpi PNG 预览](poster_zh.png) · [生成脚本](make_poster.py) · [装置图来源及原始审查](../README.md)

2026-12-02 在本机以 Inkscape 导出，PDF 一页、297 × 420 mm，SVG 含 28 个文字对象。PNG 已整体目视检查。PDF 字号检查最小 13.57 pt，无低于检查阈值的文字。

原始碰撞报告为 15 fail、3 warn，[按基线拆分的复查](collisions_lines.json)为 0 fail、0 warn。此适配方法已在装置图案例中用故意重叠的负对照验证；原始报告 [collisions.json](collisions.json) 保留。

2026-12-02 样式检查的首次结果 [style.json](style.json) 为 `NOT AUDITABLE`，原因是相对配置路径被解析到了错误目录。使用已归档配置的绝对路径重跑后，[style_corrected.json](style_corrected.json) 为 `PASS`，检查了 28 个文字对象和 63 处着色。将一处文字临时改为色板外红色的负对照返回 `FAIL`。该检查覆盖配置中的颜色、角色和字体属性，正式活动要求、目标编辑软件与跨机器字体仍待核验。

重建可在本目录运行 `python make_poster.py`，脚本要求目标 SVG 不存在。它读取相邻案例中的 `source_svg/sputtering_zh.svg`，并以可编辑的嵌套 SVG 写入海报。
