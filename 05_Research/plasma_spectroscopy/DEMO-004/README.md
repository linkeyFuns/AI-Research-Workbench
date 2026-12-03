---
title: 光发射光谱采集链示意
version: '0.1'
status: prototype
updated: '2026-12-02'
scope: 阶段 07 低温等离子体 OES 诊断系统骨架
source: 公开实验论文，链接见下文
---

# 光发射光谱采集链示意

## 装置示意 v2

[中文 SVG](system_v2_outputs/system_v2_zh.svg) · [中文 PDF](system_v2_outputs/system_v2_zh.pdf) · [中文 PNG](system_v2_outputs/system_v2_zh.png) · [English SVG](system_v2_outputs/system_v2_en.svg) · [English PDF](system_v2_outputs/system_v2_en.pdf) · [English PNG](system_v2_outputs/system_v2_en.png)

该图示出真空腔体、等离子体、视窗、光纤、光谱仪和数据采集组件。虚线表示示意观测路径，实线表示连接。布局、视线、弯折和部件尺寸为说明用图形，具体采集光学系统与视场须依据设备核验。光谱仪内部结构、检测器及波长校准未画出。来源与下方采集链一致，2026-12-02 复核。[生成脚本](draw_system.py)使用当前目录配置。

两版已目视检查，样式检查 PASS，PDF 文字最小 7.97 pt。原始 PDF 碰撞检查各为 7 fail、1 warn，按文字基线拆分复查各为 0 fail、0 warn，保留原始与复查报告。首次版本标注存在碰撞，已保留在 `system_outputs` 和 `system_qa_zh/en`。v2 在 `system_v2_outputs` 和 `system_v2_qa_zh/en`，SVG 检查保留幅宽及字号提示。投稿规范、目标编辑软件及跨机器复现待核验。

## 采集链 v0.1

示例从等离子体发光出发，经过光学视窗、采集光纤和光谱仪，得到光谱数据。箭头表示信号采集顺序。具体采集光学组件、观测视场及仪器内部结构因设备而异。图中不指定光纤位置、视线角度、波长介质或光谱分辨率，不代表具体机台的完整图纸。

一项反应磁控溅射研究记录了腔体外光纤通过石英视窗采集发光并送入光谱仪的方式。本案例按其公开方法归纳，设备型号、数值和图像未照搬。来源于 2026-12-02 核对。[Kaziev 等，Applied Sciences，2025](https://www.mdpi.com/2076-3417/15/8/4305)

| 语言 | 可编辑 SVG | PDF | PNG |
| --- | --- | --- | --- |
| 中文 | [SVG](outputs/oes_zh.svg) | [PDF](outputs/oes_zh.pdf) | [PNG](outputs/oes_zh.png) |
| 英文 | [SVG](outputs/oes_en.svg) | [PDF](outputs/oes_en.pdf) | [PNG](outputs/oes_en.png) |

[生成脚本](draw_oes.py) 和 [版式配置](profile.json) 可在本目录用 `python draw_oes.py` 重建源文件，输出文件必须不存在。工作站 Inkscape 导出并生成 `qa_zh` 与 `qa_en` 检查记录。中英文版均目视检查，样式一致性为 PASS，PDF 原始碰撞与按基线复查均为 0 fail、0 warn，PDF 最小文字为 7.97 pt。SVG 自动检查保留幅宽和字号提示，目标投稿与具体设备适配待核验。

本图是诊断流程骨架。实际 OES 应结合观测几何、波长和强度校准、背景处理、仪器响应及目标研究的原始记录进一步说明。未执行光谱校准、采集或谱线归属。

采集条件可用 [OES 记录模板](../../../02_Templates/tables/OES_ACQUISITION_TEMPLATE.yaml)归档。[公开文献试填](oes_record_published_example.yaml)记录所查方法段落中的仪器、各通道范围与分辨率及采集次数。原文的 acquisition time 与积分时间是否等同仍待核验，因此积分时间保持空值。此记录属于文献方法摘录，不是用户实验记录。
