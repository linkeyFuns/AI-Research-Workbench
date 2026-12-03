---
title: 批量尺寸与字号切换验证
version: '1.0'
status: internal_demo
updated: '2026-12-02'
scope: 单曲线批量绘图的逐任务尺寸与字号
source: DEMO-002 理论高斯模拟数据
---

# 批量尺寸与字号切换验证

本批使用同一份无噪声高斯模拟 CSV。`small` 配置为 85 × 60 mm，`large` 配置为 150 × 85 mm，均显式设置 8 pt。85 mm、150 mm 和 8 pt 参考已核验的 PST 与 PSST 官方 Figures 建议，两个高度为本次示例选择。正式投稿应核查适用规范和图件内容。

| 任务 | PDF | SVG | PNG | 检查 |
| --- | --- | --- | --- | --- |
| small | [PDF](small/spectrum.pdf) | [SVG](small/spectrum.svg) | [PNG](small/spectrum.png) | [碰撞](small/collisions.json) · [字号](small/pdf_text.json) |
| large | [PDF](large/spectrum.pdf) | [SVG](large/spectrum.svg) | [PNG](large/spectrum.png) | [碰撞](large/collisions.json) · [字号](large/pdf_text.json) |

PDF 页面实测分别为 85 × 60 mm 和 150 × 85 mm，最小文字均为 8 pt，碰撞检查均为 0 fail、0 warn。两张 PNG 已目视检查。[任务清单](../batch_size_demo.json)和 [批次报告](batch_report.json)记录参数及逐项结果。每个任务目录保存输入、脚本、色板与哈希，批处理脚本在批次根目录保留快照。

本次未运行数据图完整样式审查或目标编辑软件兼容性检查。实际实验光谱仍须确认波长介质、校准及原始记录。
