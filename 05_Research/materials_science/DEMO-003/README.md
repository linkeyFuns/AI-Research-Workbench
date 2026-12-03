---
title: DEMO-003 反应磁控溅射装置示意图
version: '1.0'
status: internal_demo
updated: '2026-12-01'
scope: 阶段 07 通用装置图方法验证，以 Ar/O₂ 直流系统为例
source: '公开研究的实验方法与厂商技术说明，来源见 sources.yaml'
---

# DEMO-003 反应磁控溅射装置示意图

本例选用单靶、靶在上、基片在下的 Ar/O₂ 直流装置作为示意构型。两路进气经各自的质量流量控制器进入真空腔体，另一端连接抽气组件。直流电源接磁控阴极，靶材表面附近标出等离子体区。虚线箭头示意溅射物质向基片方向输运，膜层画在基片迎靶面。

器件相对位置、气口高度、显示膜厚及箭头数目用于图示。电路回路、冷却、真空阀门、泵级、联锁及其他附属部件从简。气体流量、工作压强、功率、靶基距、温度及设备型号均待实际机台资料核验，图中留空。用途为教学、概念说明和装置图模板试用。

## 交付物

| 语言 | 可编辑 SVG | 矢量 PDF | 300 dpi PNG |
| --- | --- | --- | --- |
| 中文 | [SVG](outputs/sputtering_zh.svg) | [PDF](outputs/sputtering_zh.pdf) | [PNG](outputs/sputtering_zh.png) |
| 英文 | [SVG](outputs/sputtering_en.svg) | [PDF](outputs/sputtering_en.pdf) | [PNG](outputs/sputtering_en.png) |

[来源与适用范围](sources.yaml) · [实际验证记录和哈希](verification.json) · [六维质量审查](../../../07_Quality_Reviews/DEMO-003-review.yaml)

## 图注

**中文**　Ar/O₂ 直流反应磁控溅射通用装置示意。实线箭头表示气体进出腔体的方向，无箭头实线表示供电连接或标签引线，腔内虚线箭头表示溅射通量的示意方向。各部件及膜层未按实际比例绘制。

**English**　Schematic of an Ar/O₂ DC reactive magnetron sputtering setup. Solid arrows indicate gas flow, solid lines without arrowheads show the power connection or label leaders, and dashed arrows indicate the nominal direction of sputtered flux. Components and the deposited film are shown schematically and are not to scale.

## 复现与检查

从案例目录运行。`draw_sputtering.py` 只使用 Python 标准库与同目录的 `profile.json`，即可重建双语 SVG。生成 PDF 和 PNG 需要本机科研绘图工作站、Inkscape 及图中使用的字体。

```powershell
$py = Join-Path $env:USERPROFILE '.workbuddy/binaries/python/envs/default/Scripts/python.exe'
$station = Join-Path $env:USERPROFILE 'WorkBuddy/AI for plasmas/figures/workstation/workstation.py'
& $py -X utf8 draw_sputtering.py --out replay/source
foreach ($language in @('zh', 'en')) {
    & $py -X utf8 $station export "replay/source/sputtering_$language.svg" --out replay/rendered
    & $py -X utf8 $station audit "replay/rendered/sputtering_$language.svg" --out "replay/qa_$language"
}
& $py -X utf8 verify_sputtering.py --replay replay --out replay/verification.json
```

两版共用非文字对象与连线几何。独立重导的 SVG 字节一致，PNG 像素一致。SVG 保留 14 个可编辑文字对象，PDF 最小文字实测 7.97 pt。成图使用的文字前景与对应背景最低对比度为 7.63:1。

原始碰撞检测中文 11 fail、3 warn，英文 14 fail、4 warn。Inkscape/Cairo 将跨基线字形写入同一记录时，原检测按整组包围框匹配文字，从而将本图的部分标签边界报成重叠。保留原报告，并按工作站已验证路线拆分文字记录的基线后复查，两个版本均为 0 fail、0 warn。已目视检查两版，故意重叠的负对照仍检出 1 个真实碰撞。SVG 检测保留 150 mm 幅宽及 14 个字号提示，沿用本机紧凑彩色结构图配置。正式投稿与跨平台编辑兼容性仍待核验。
