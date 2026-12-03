---
title: 科研流程图组件 SVG 导出检查
version: '0.1'
updated: '2026-12-03'
status: cli_export_pass_gui_roundtrip_pending
scope: 在 Windows Inkscape CLI 导出流程图组件库 SVG 的 PDF 与 PNG；不证明 GUI 编辑保存重开
source: 工作站内 workflow_diagram_components.svg；本机 Inkscape 1.4.4
---

# 科研流程图组件 SVG 导出检查 v0.1

## 检查范围

对 [流程图组件模板](README.md)的 SVG 复制件运行 Inkscape 1.4.4 命令行导出 PDF 和 PNG。原模板保持不变。此记录只覆盖 SVG 可读取、命令行导出和预览，不覆盖 GUI 编辑保存重开、编辑后结构保留、投稿尺寸适配或科学内容复核。

## 输入与运行

- 输入：工作站 `workflow_diagram_components.svg` 的临时副本；运行前原件及副本 SHA-256 均为 `7bfc7a3114965589a860541d313ec3e23f63800e463d0a7186c39321021a0d04`。
- 软件：Inkscape 1.4.4 (`dcaf3e7`, 2026-05-05)，Windows。
- 命令：

```powershell
inkscape $svg --export-filename=$pdf
inkscape $svg --export-filename=$png --export-width=1200
```

- 两条命令均退出码 0。PDF 为 69,424 bytes；PNG 为 140,943 bytes，宽 1200 px。
- 输出 SHA-256：PDF `0e4a4e360f73a9a769a07742d1465a38a9a60d84cf2e7bd6453654e35eab741c`；PNG `afd3396b68999f5be7358574d390be726419a9033aebbf596c9556a2e0e4189d`。
- 源 SVG 解析到 23 个 `<text>` 元素和 15 个带 ID 的元素。PDF 文本提取为 1 页、303 字符，中文标题“流程图组件库”和标签“起点 / 终点”均可提取。PNG 预览经像素检查，中文与组件布局可读；源文件哈希复核未变化。

## 限制与待核验

本次 Windows 桌面处于锁屏，未执行 GUI 操作；因此不声称已通过编辑、保存、关闭并重开验证。恢复桌面后可在临时副本上完成该项，不应覆盖模板原件。其他操作系统、其他矢量编辑器、打印效果及目标期刊/机构要求仍待核验。组件仍为空白占位库，不包含已验证的科研流程或因果主张。
