---
title: 直方图 SVG 的 GUI 编辑与往返检查
version: '0.1'
updated: '2026-12-03'
status: verified_local_environment
scope: 一份模拟直方图 SVG 在本机 Inkscape 1.4.4 的编辑、保存、关闭、重新打开
source: Inkscape 1.4.4 Windows GUI 操作记录及原始输出/编辑副本摘要
---

# 直方图 SVG GUI 往返检查 v0.1

## 操作和结果

- 输入为同目录的原始输出 `figure.svg`；使用 Inkscape 的“另存为”创建 `figure_gui_roundtrip_v0.1.svg`，未覆盖原文件。
- 将副本标题从 `Synthetic grouped observations (illustration only)` 改为 `Synthetic histogram GUI check`，保存后关闭文档，再从原输出目录的子目录返回并重新打开该副本。
- 重开后的 Inkscape 画布可见新标题，两个系列阶梯线、图例、坐标轴和标签仍可见；窗口标题为 `figure_gui_roundtrip_v0.1.svg - Inkscape`。
- 文件内容检查确认副本包含新标题、原文件保留旧标题，原文件和副本 SHA-256 不同。

## 文件摘要

| 文件 | SHA-256 |
| --- | --- |
| 原始输出 `figure.svg` | `0dc3b4932d2a0f23ef890d4d1c36b1bcbc32a27009acbe7fbff8cb0656cacfe6` |
| GUI 保存副本 `figure_gui_roundtrip_v0.1.svg` | `90571afebdd52c25804f6a298bc319c0e43efdf2ae48abd9ea7b73581963982b` |

## 适用范围

此记录只证明这份模拟直方图 SVG 在当前 Windows 主机、Inkscape 1.4.4 中完成一次 GUI 编辑与保存重开。它不验证其他模板、其他软件/版本、操作系统或设备，也不构成数据统计解释、投稿规范或科研科学性审阅。输入是模板随附人工模拟样本。
