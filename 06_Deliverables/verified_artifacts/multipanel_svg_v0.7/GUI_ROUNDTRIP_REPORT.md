---
title: 多面板 SVG v0.7 Inkscape GUI 往返复核
version: '1.0'
date: '2026-12-06'
status: pass
scope: 本目录内的 source.svg 与 gui_roundtrip.svg
environment:
  os: Windows 10.0.26300.0
  application: Inkscape 1.4.4 (dcaf3e7, 2026-05-05)
source_file: source.svg
source_sha256: d21dcbeaa12aff733619c098e64877dbc0c8b8f9e15098ac46d06325c12af9cc
test_copy: gui_roundtrip.svg
edit: '在现有标题 A. Gaussian 后追加 [GUI]，未改动图表数据或其他标题'
saved: true
closed: true
reopened: true
visual_check: '重开后 A. Gaussian [GUI] 可见；文字工具仍能进入该标题编辑；三个面板、曲线、坐标轴及轴标签完整可见。'
copy_sha256: c51826397f9e4d2b99a05e16b6ab3ca6287e70aae02bc6066035fc91f5e61670
structure_check:
  source_text_nodes: 32
  copy_text_nodes: 32
  source_path_elements: 15
  copy_path_elements: 15
  path_d_attributes_identical: true
  expected_title_change_present: true
limitations:
  - 结果只覆盖本目录列出的副本与该 Inkscape 版本，不代表其他编辑器或操作系统兼容。
  - 本检查不评价图中科学结论、数据真实性、引用完整性或投稿适配。
---

# GUI 往返复核

打开 [`source.svg`](source.svg) 的独立验证副本 [`gui_roundtrip.svg`](gui_roundtrip.svg)，用 Inkscape 文字工具选中已有标题，在末尾追加 `[GUI]`，保存后关闭，再重新打开同一文件。重开后的界面中标记保留，标题仍可进入编辑，三面板图形完整显示。

保存后的 SVG 保留了 32 个文本节点和 15 个路径元素；与源文件的 15 个 `path d` 属性逐项相同，预期的标题文字变化存在。保存文件的 SHA-256 为 `c51826397f9e4d2b99a05e16b6ab3ca6287e70aae02bc6066035fc91f5e61670`。

这是一项针对单个 SVG 副本的图形软件往返检查，不替代科学审查、引用核验或投稿格式检查。
