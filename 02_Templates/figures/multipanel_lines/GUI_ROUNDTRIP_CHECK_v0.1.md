---
title: 多面板共享坐标折线图 Inkscape GUI 往返检查
version: '0.1'
date: '2026-12-06'
status: pass
scope: 从公开分支当前脚本生成的单个模拟 SVG 副本
---

# 多面板共享坐标折线图 Inkscape GUI 往返检查 v0.1

## 检查对象

- 来源脚本：`multipanel_lines.py`，SHA-256 `0f925b69868a3677003b33f7042393bf99ed82b58bcc693bd7b18049b8df60ef`
- 输入数据 SHA-256：`7782d93371abf1ffd2ee66ac2d8349263d7009384dbf7a2e1f083f680bc1015c`
- 色板 SHA-256：`3c31a212ab6e517982e9594e9400d5772efaa419e27663b0a93078d314a8d2da`
- 原始生成 SVG：[figure_before.svg](gui_roundtrip_evidence/figure_before.svg)，SHA-256 `b8b1628812a58b34686dd641d6a5ba0273e2324ab1882fa26c8b547c371a3114`
- GUI 编辑副本：[figure_after_inkscape.svg](gui_roundtrip_evidence/figure_after_inkscape.svg)，SHA-256 `c5d920c04b70c3e90c031128a6a850ff4757cefe2b1a616ed3053e6a1375f032`
- 环境：Windows 11；Inkscape 1.4.4

## 操作及结果

1. 用仓库公开分支当前版本的脚本重新生成三面板 Gaussian/Lorentzian/Voigt 模拟图，使用归档输入和色板；保留原件并打开独立副本。
2. 在 Inkscape 文字工具中选中已有的 `A. Gaussian` 文本对象，在末尾追加 ` [GUI]`。没有更改数据、曲线路径、坐标或其他科学内容。
3. 保存副本，关闭文档，再从磁盘重新打开同一文件。
4. 重开后 `[GUI]` 标记仍可见；三个曲线面板、共享坐标轴和标签均在画布中正常显示。
5. 对保存前后 SVG 做结构核对：原件和编辑件均为 32 个文本节点、15 个路径；除目标标题改为 `A. Gaussian [GUI]` 外，其余文字内容逐项相同；所有路径的 `d` 属性逐项相同。

## 结论边界

本次 `pass` 只适用于所列模拟图副本与 Windows/Inkscape 1.4.4 的文字编辑保存重开流程。它不证明其他模板、其他编辑器或操作系统兼容，不覆盖 PDF/PNG 导出、期刊版式、数据科学含义或独立审阅。公开分支中的原始模板示例未被覆盖。
