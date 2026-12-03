---
title: 工作站 Markdown 相对链接完整性检查
version: '0.1'
updated: '2026-12-03'
status: passed_no_broken_relative_links
scope: v2.68 ZIP 中 Markdown 文件和图片的相对路径目标存在性
source: 工作站 v2.68 ZIP 与 ZIP 内 Markdown 链接扫描
---

# 工作站 Markdown 相对链接完整性检查 v0.1

## 检查对象

- 输入包：AI-Research-Workbench-v2.68.zip；SHA-256 `7efdf209c5644bfc483ed811d7419e616d042c8870b5dd75f2f20f863e958d75`。
- 归档含 738 个包项，扫描其中 192 个 Markdown 文件。
- 检查 Markdown 本地相对文件/图片链接目标：3,878 个；均在解压包中解析到文件或目录，断链 0。
- 跳过 1,012 个外部网页或 ChatGPT / Library 引用。

## 检查方式

在工作站根目录的 PowerShell 中执行：

```powershell
python -X utf8 04_Toolkit/check_markdown_links.py ..\AI-Research-Workbench-v2.68.zip
```

脚本扫描 Markdown 普通链接和图片链接，按源文件目录解析归档内相对目标，并以 JSON 输出结果。它使用轻量 Markdown 链接正则，不是完整 CommonMark 解析器；不检查标题锚点是否存在，也不联网验证外部链接是否可访问。此结果只支持 ZIP 内相对目标路径完整性结论。

## 结论

在该包快照中，已识别的 Markdown 相对文件和图片链接均可在解压目录内定位；没有对外部网页、ChatGPT 文件权限、标题锚点或渲染器兼容性作通过声明。
