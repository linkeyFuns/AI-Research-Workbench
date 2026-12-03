---
title: 三步骤科研流程图空白模板
title_en: Three-step research process placeholder
version: '0.1'
status: prototype_needs_review
updated: '2026-12-01'
scope: 可编辑顺序流程占位结构；不表达具体实验或物理因果
source: 原创空白结构；本机 academic-compact-color 版式配置 v1.1
---

# 三步骤科研流程图空白模板

中文 [可编辑 SVG](process_zh.svg)、[PDF](output_zh/process_zh.pdf)、[PNG](output_zh/process_zh.png)；英文 [可编辑 SVG](process_en.svg)、[PDF](output_en/process_en.pdf)、[PNG](output_en/process_en.png)。画布为 150 × 54 mm，PNG 导出设置为 300 dpi。节点文字和箭头均为占位，须依据真实任务修改，确认流程顺序、分支及其来源后重新审查；不可用模板暗示已建立的科学因果关系。

来源配置 [profile.json](profile.json) 的 SHA-256 为 `8476f266d43bfb5ddee1a79af4cb52bd9ed73af34748d0a28bf1f497ede7cafa`。使用时复制 SVG 修改，保留原件和新版本，修改后重新运行样式、视觉和碰撞检查；字体、软件及最终投稿要求因环境而异。

## 检查结果与限制

- 2026-12-01 使用本机工作站的 `render svg` 与 `audit`，中英文样式预检均 PASS，PDF 碰撞检查均为 0 fail、0 warn；三处文本位于各自节点内为有意包含。
- SVG 审查为 **PASS WITH WARNINGS**：宽 150 mm 不是检查器示例的 89 或 183 mm，文本约 7.97 pt 高于该检查器的 7 pt 建议上限。150 mm 是工作站默认值，不能声称符合 Nature 或其他期刊要求。
- 配置对比度报告为 0 fail、2 warn；输出中两项低对比度示例标为背景装饰 INFO。当前图为深色文字在白色节点上，配置对应 ink/white 为 16.29；仍须在内容和配色修改后重新核查。
- 两种 PNG 已目视检查，PDF 字号检查未发现低于 5 pt 的文字；SVG 含可编辑文字对象，但不同编辑软件中的编辑效果和目标期刊适配未验证。
- 这是空白模板而非完成的科研图；已在本机图形库创建 `research-process-template-01-20261201` 条目并保存源文件、成品及 QA。该条目已追加到索引，旧索引内容保留；图形库原有索引差异仍未全量修复。正式复用仍需完善来源和任务审查。

审计原始记录保存在 [中文 QA](qa_zh/) 和 [英文 QA](qa_en/)，包含样式、SVG、PDF 文字与碰撞报告。图注示例：中文“图 X 研究流程（根据实际步骤修改）”；English: “Figure X. Research workflow (replace with actual steps).”
