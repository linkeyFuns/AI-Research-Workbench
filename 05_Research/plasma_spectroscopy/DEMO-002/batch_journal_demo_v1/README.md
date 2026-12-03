---
title: PST 与 PSST 典型图宽切换示例
version: '1.0'
status: internal_demo
updated: '2026-12-02'
scope: 批量单曲线的期刊典型宽度选择
source: DEMO-002 理论高斯数据及工作站已核验的期刊档案
---

# 期刊典型宽度切换示例

本批对同一理论高斯数据分别选择 PST 单栏和 PSST 双栏。程序从批次保存的期刊档案读取 85 mm 和 150 mm 两个典型宽度。本例自行选择 60 mm 与 85 mm 高度，字号均为 8 pt。具体投稿阶段和文章要求使用前仍需核验。

| 任务 | PDF | SVG | PNG | 检查 |
| --- | --- | --- | --- | --- |
| PST 单栏 | [PDF](pst_single/spectrum.pdf) | [SVG](pst_single/spectrum.svg) | [PNG](pst_single/spectrum.png) | [碰撞](pst_single/collisions.json) · [字号](pst_single/pdf_text.json) |
| PSST 双栏 | [PDF](psst_double/spectrum.pdf) | [SVG](psst_double/spectrum.svg) | [PNG](psst_double/spectrum.png) | [碰撞](psst_double/collisions.json) · [字号](psst_double/pdf_text.json) |

[输入清单](../batch_journal_demo.json)及[批次报告](batch_report.json)记录任务与实际选用宽度。[PST 档案快照](journal_sources/PST.yaml)和 [PSST 档案快照](journal_sources/PSST.yaml)随批次保存，报告中的 SHA-256 已核对。

两张 PDF 实测为 85 × 60 mm 和 150 × 85 mm，最小文字均为 8 pt，碰撞检查均为 0 fail、0 warn，两张 PNG 已目视检查。此图为数学模拟，未运行完整数据图样式检查及目标软件兼容性验证。选择典型宽度不等于期刊投稿合规。
