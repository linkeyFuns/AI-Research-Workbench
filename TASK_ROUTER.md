---
title: 科研任务识别与路由
version: '1.3'
status: active
updated: '2026-12-06'
scope: 从科研任务接收到归档的人工决策流程
source: 科研素材工作站计划与项目总指令 v1.0
---

# 科研任务识别与路由

日常科研图件、PPT 和海报走[聊天生成入口](04_Toolkit/RESEARCH_WORKBENCH.md)。AI 从聊天整理任务，按用途选择主题和版式，调用本机工具，把同一图件、图注及来源复用于多个成果。指定提交目标时，按下文核验当期要求。

## 接收与选择

1. 记录任务、用途、受众、目标期刊或学校、输出格式、输入文件、截止要求与权限。缺少关键信息时标记待核验，并说明对交付的影响。
2. 将输入标记为实验、公开数据、理论模拟、文献改绘、原创示意或 AI 概念图。确认数据单位、来源与处理历史。文献事实转录应记录精确来源位置；准备独立复核时使用[文献数据提取复核模板](02_Templates/tables/LITERATURE_EXTRACTION_REVIEW_TEMPLATE.md)，并保持未完成状态直到第二审阅者实际核对。
3. 对照 [规范索引](STANDARDS_INDEX.md) 确定具体目标及当前版本，区分强制要求、建议和个人偏好。规范冲突记录并核实适用范围。
4. 根据下表选择工具。检查本机可用性，缺失时记录替代方案。选择不等于已安装或已运行。
5. 制作、记录处理步骤，使用 [质量审查](QUALITY_CONTROL.md) 决定通过、需修改或不通过，最后按 [资产管理](ASSET_MANAGEMENT.md) 归档。

| 任务 | 路由与输出 | 必要证据 |
| --- | --- | --- |
| 光谱、统计、拟合、热图 | Python/Matplotlib；包括折线、多面板、散点误差棒、直方图、柱形图、箱线图、小提琴图和热图；按需 SciPy 或已有 Origin | 原始数据、单位、模型、处理与拟合假设 |
| 已有 SVG 批量导出 PDF/PNG | 使用 [Inkscape CLI 导出工作流](04_Toolkit/INKSCAPE_CLI_EXPORT_WORKFLOW.md)；目录级任务可用 `04_Toolkit/export_svgs_with_inkscape.py` | Inkscape 版本、输入与输出映射、分格式状态/退出码/摘要、日志及抽样图形检查；流程不替代 GUI 往返验证 |
| 物理机制和装置 | SVG/TikZ 或可编辑矢量编辑器 | 结构和方向依据、假设与不确定关系 |
| 流程与系统架构 | Mermaid、Graphviz、SVG 或原生幻灯片对象 | 节点、方向、实际流程依据 |
| 文献改绘或图片复用 | 矢量编辑或引用原图 | 原出处、改动、版权与授权状态 |
| 文献数据提取与结构化转录 | 按目标创建参数表、数据表或图件 | 原始来源及精确位置、单位/定义/适用条件、未报告项和来源差异；独立复核使用[文献数据提取复核模板](02_Templates/tables/LITERATURE_EXTRACTION_REVIEW_TEMPLATE.md) |
| 表格 | DOCX、XLSX 或 LaTeX | 数据、单位、统计口径与缺失值 |
| 测量结果与不确定度报告 | 按测量模型选择 JCGM GUM 文档，使用 [不确定度记录模板](02_Templates/tables/MEASUREMENT_UNCERTAINTY_TEMPLATE.yaml) 留存输入量、相关性、传播方法、结果及覆盖解释 | 测量模型、原始数据、校准依据、输入不确定度和方法选择理由 |
| PPT、海报 | 使用工作站通用学术版式，或用户提供的适用母版。输出可编辑 PPTX 或 SVG | 版式来源、字体、输出与实际兼容性检查 |
| 概念插图 | 按用途及目标政策选择；生成内容标记来源 | AI 使用和授权政策、示意性质 |
| 审查 | 六维审查并保留证据 | 原始材料、检查范围、待解决问题 |

## 示例路由

OES 曲线先查采集与波长标定、暗背景、积分时间、处理与强度单位，再区分空气和真空波长。峰归属使用可查数据库与不确定性证据，重叠时保留候选。材料显微图记录样品、标尺、原图及处理，物相与结构推断须有实验或文献依据。

## 工作模式

生产、审查、模板、转换、适配、学习、归档、批量均可由自然语言指定。转换须核对语义与编辑性，批量须逐项记录失败和输入对应关系。学习模式默认关闭，用户开启后再解释相关术语。

```yaml
task:
  id: null
  purpose: null
  audience: null
  target_journal_or_institution: null
  source_kind: null
  inputs: []
  required_outputs: []
  standards_verified: false
  unresolved: []
  review_status: pending
```
