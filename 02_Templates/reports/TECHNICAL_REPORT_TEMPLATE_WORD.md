---
title: 科研技术报告 Word 模板使用说明
version: '0.1'
status: draft_local_word_render_checked
scope: 将工作站 Markdown 技术报告模板生成可编辑 DOCX 与 PDF
source: 工作站科研技术报告模板与 DEMO-006 报告生成器
updated: '2026-12-03'
---

# 科研技术报告 Word 模板

## 文件

- [Markdown 母版](TECHNICAL_REPORT_TEMPLATE.md)：报告结构和字段提示的单一内容来源。
- [可编辑 Word 模板](TECHNICAL_REPORT_TEMPLATE.docx)：保留标题、段落和原生表格，可直接另存为新报告。
- [PDF 版面预览](TECHNICAL_REPORT_TEMPLATE.pdf)：供快速查看页面安排；填写后应重新导出并检查。
- 生成器：`../../05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/scripts/build_technical_report_docx.py`。

## 生成

在工作站根目录运行以下命令。需要安装 `python-docx`；DOCX 是可编辑文件，PDF 需用 Word 或兼容软件导出。

```powershell
python 05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/scripts/build_technical_report_docx.py --input 02_Templates/reports/TECHNICAL_REPORT_TEMPLATE.md --output 02_Templates/reports/TECHNICAL_REPORT_TEMPLATE.docx --footer-label "科研技术报告模板" --title "科研技术报告模板" --subject "空白科研技术报告模板；填写字段均为提示，不构成实验事实" --keywords "科研技术报告; 模板; 工作站"
```

## 填写与放行边界

删除方括号中的提示并填写可追溯内容。数据来源、单位、版本、处理步骤、结果证据和未决事项应保持对应；尚未取得的参数留空并说明影响，不补造数据。区分实测、公开数据、理论模拟、文献改绘和生成式概念内容。正式投稿或机构提交前，按目标官方指南重新核验表格、字体、页边距、图表和文件格式。模板只提供结构，不替代科学审查、科研诚信审查或目标规范审查。

## 当前核验

2026-12-03 使用本机 Word 从模板生成两页 A4 PDF，并逐页检查标题、字段提示、表格、分页和页脚；该检查仅适用于当前文件与本机 Word。跨版本 Word、LibreOffice、其他操作系统、填入长文本后的自动分页和机构格式尚未核验。
