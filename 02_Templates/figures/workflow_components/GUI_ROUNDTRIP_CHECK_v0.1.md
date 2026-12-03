---
title: SVG 图形编辑器保存与重开检查
version: '0.1'
updated: '2026-12-03'
status: verified_local_environment
scope: 单个工作流 SVG 副本在本机 Inkscape GUI 的编辑、保存、关闭、重开
source: 本机 Inkscape 1.4.4 GUI 操作记录；源文件与副本 SHA-256
---

# GUI 往返检查 v0.1

## 操作与观察

- 软件：Inkscape 1.4.4，Windows 本机。
- 输入：`workflow_diagram_components.svg`；保留原件，另存为 `workflow_diagram_components_gui_roundtrip_v0.1.svg`。
- 操作：将副本右下组件标题“说明占位”改为“GUI往返检查”，保存；关闭该文档，再通过文件打开对话框重新载入副本。
- 结果：重开后的画布可见“GUI往返检查”，窗口标题显示副本文件名；SVG 内文本节点保存该字符串。
- 原件仍含“说明占位”，不含“GUI往返检查”。

## 文件校验

| 文件 | SHA-256 |
| --- | --- |
| `workflow_diagram_components.svg`（原件） | `7bfc7a3114965589a860541d313ec3e23f63800e463d0a7186c39321021a0d04` |
| `workflow_diagram_components_gui_roundtrip_v0.1.svg`（GUI 编辑副本） | `d8c1d2670605c853093fe95de48a4de080726a4fc0970e08d6f4c176eb1485d1` |

## 结论边界

这项检查仅证明上述单个 SVG 副本在本机 Inkscape 1.4.4 中可以完成一次 GUI 编辑、保存、关闭与重开。它不是其他编辑器、操作系统、设备的互操作保证，也不证明模板内容、科研流程或科学结论正确。实际项目科学审阅、目标期刊适配、字体/素材授权与跨软件检查仍待处理。
