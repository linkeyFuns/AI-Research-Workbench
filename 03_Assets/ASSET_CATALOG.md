---
title: 科研素材目录
version: '1.3'
status: active
updated: '2026-12-03'
scope: 工作站可复用配色、字体配置、组件、仪器示意及模板的查找入口
source: 本工作站已归档文件；授权及适用性以各素材记录为准
---

# 科研素材目录

按 [资产管理规则](../ASSET_MANAGEMENT.md) 记录来源、许可状态、版本、适用场景和复用限制。本目录只列出可定位素材，不代表其已符合任何期刊、学校或学院规范。

| ID | 素材 | 位置 | 状态 | 来源与许可 | 复用边界 / 待办 |
| --- | --- | --- | --- | --- | --- |
| `palette-data-blue` | 单系列定量图主蓝 | `../01_Design_System/data_plot_palette.json` | prototype | 取自本机既有绘图素材库记录；外部路径与授权待核验 | 单系列默认建议；不是期刊规定。确认来源授权及打印效果 |
| `palette-series-6` | 六色离散系列色板 | `../01_Design_System/series_palette_6.json`；[预览和生成说明](palette_series_6/README.md) | prototype_reviewed_for_encoding | 工作站原创建议值；不主张官方来源 | 彩色、基础灰度及 Machado et al. 模型预览已检查，六类线型和标记不同；打印、跨软件和目标投稿规则仍待核验 |
| `flow-three-step-bilingual` | 中英文三步骤流程图模板 | `flow_template_v1/README.md` | prototype_needs_review | 原创占位结构；目录内含 SVG、PDF、PNG、配置和检查记录 | 仅作流程占位；填入内容后需核对来源、分支、因果表述与版面 |
| `flow-profile-academic-compact` | 流程图字体与视觉配置 | `flow_template_v1/profile.json` | local-profile | 本机 `academic-compact-color` 配置的归档副本 | 字体可用性依运行环境而异；不得作为全局或投稿默认值 |
| `typography-academic-compact` | 双语图示字体配置 | `../01_Design_System/typography_profile_v0.1.yaml` | local-profile | 来源为流程图配置；本机检出 Times New Roman、SimSun、SimHei | 字体授权、嵌入许可、其他系统和目标规范未核验；不分发字体文件 |
| `diagram-primitives-v0.1` | 通用科研图形组件 | `scientific_diagram_primitives/README.md`；SVG 符号库和预览同目录 | prototype_needs_review | 原创几何符号，非科学内容 | 仅提供形状；科学连接、型号、单位和因果含义必须由项目来源支持 |
| `figure-runtime-discovery` | 绘图环境发现快照 | `figure_environment.json` | machine-specific | 本机环境盘点 | 含机器绝对路径和安装探测结果；只用于诊断，不可直接移植执行 |
| `plasma-oes-chain` | OES 采集链装置示意 | `../05_Research/plasma_spectroscopy/DEMO-004/README.md` | case-example | DEMO-004 案例归档，来源与限制见案例文件 | 复用结构前按真实仪器、连接和型号复核；不可默认代表具体机台 |
| `magnetron-sputtering` | 反应磁控溅射装置示意 | `../05_Research/materials_science/DEMO-003/README.md` | case-example | DEMO-003 案例归档，来源与限制见案例文件 | 属案例示意；按目标设备及工艺资料复核，不作为通用设备图 |
| `scientific-annotation-kit-v0.1` | 七种通用论文图标注矢量组件 | `science_figure_annotation_kit_v0.1/README.md`；同目录 SVG 与 PNG | prototype_reviewed_locally | 工作站内原创几何和文字对象；未嵌入外部图像或字体；未声明开放许可 | 可用于面板标识、引线、线型、区间符号、比例尺和示意边界占位；每种符号的科学含义均须由项目数据、方法和图注定义。Inkscape 预览通过内部目视；目标规范、独立审阅、编辑器兼容、打印和再分发许可待核验 |
| `palette-series-6-cvd-preview-v0.1` | 六色系列色板色觉差异模型预览 | `palette_series_6_cvd/README.md`；PNG、脚本和机器可读参数同目录 | prototype_reviewed_locally | 依据 Machado et al. (2009) 模型及 Colorspacious 文档实现；参数和来源见素材说明 | 只供设计预览；severity=100 的三类模型输出不代表人群实际感知、无障碍认证或打印打样；线型和标记仅作冗余编码检查，不修改原色值 |
| `template-cell-map-v0.1` | 明确单元边界二维色彩图 | `../02_Templates/figures/cell_map/README.md`；脚本、模拟网格及 SVG/PDF/PNG 示例同目录 | prototype_needs_review | 工作站原创脚本与人工模拟占位数据；无投稿合规声明 | 输入每个矩形单元边界与值；要求完整网格和显式颜色范围；无插值、平滑、裁剪或自动推断边界；目标软件、规范、独立复核与再分发待核验 |
| `template-histogram-v0.2` | 分组原始计数直方图（SVG 标签保留文本） | `../02_Templates/figures/histogram/v0.2/README.md`；脚本、测试、合成输入、计数表、provenance、SVG/PDF/PNG 与 Inkscape 导出同目录 | prototype_needs_review | 工作站原创脚本与明确标注的模拟占位数据；色板为工作站本地建议值 | 共用明示等宽区间，末端边界规则记录，超范围报错而不丢观测；SVG 含文本节点，Inkscape CLI 导入/导出和 PDF 文本提取通过；GUI 编辑保存重开、期刊、跨平台及独立统计审阅待核验 |
| `template-workflow-diagram-components-v0.1` | 通用科研流程图空白组件与来源台账 | `../02_Templates/figures/workflow_components/README.md`；可编辑 SVG、PNG 预览及 YAML 台账同目录 | prototype_needs_review | 工作站原创、互不连接的几何/文本占位组件；不含科学流程内容；再分发许可待核验 | 节点、箭头和分支含义须按项目来源定义；本机 Inkscape CLI 渲染及 SVG/YAML 结构检查通过，目标 GUI 编辑、投稿规范、跨平台及实际流程科学审阅待核验 |
| `template-scatter-uncertainty-v0.1` | 分组散点与非对称纵向区间图 | `../02_Templates/figures/scatter_uncertainty/README.md`；脚本、模拟 CSV、输出 SVG/PDF/PNG 与摘要同目录 | prototype_needs_review | 工作站原创脚本与人工模拟占位数据；不引用投稿标准 | 原样绘制 x/y/yerr 幅值，不连线、不拟合；区间含义与来源须由使用者明示，脚本不推断 SD/SEM/CI；目标格式、软件、独立审阅及再分发待核验 |
| `DEMO-006-oi-transition-map-v0.1` | NIST 链接的 O I 777 nm 精细结构能级/发射跃迁图 | `../05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/outputs/oi_777_transition_map.svg`；PNG、证据台账和生成脚本同案例目录 | evidence-linked-internal-draft | NIST ASD v5.12 O I 官方查询；核验日期 2026-12-02，详情见 sources.yaml | 只表达数据库支持的发射跃迁；不推断激发路径、不分配 j1/j2、不声明已分辨；独立审阅、编辑器/投稿核验待完成 |
| `template-mechanism-evidence-v0.1` | 机制关系图空白骨架与证据台账 | `../02_Templates/figures/mechanism_evidence/MECHANISM_DIAGRAM_WORKFLOW.md`；SVG、YAML 台账与 PNG 预览同目录 | prototype_needs_review | 工作站原创占位模板；无具体科研内容、无官方标准声明 | 每个节点和关系需有稳定 ID、来源定位、证据类型与适用边界；箭头方向依来源定义，不默认表示因果；目标编辑器、跨平台、独立审阅与投稿规格待核验 |
| `template-multipanel-lines-v0.1` | 多面板共享坐标折线模板 | `../02_Templates/figures/multipanel_lines/README.md`；脚本、示例输入与预览同目录 | prototype_needs_review | 工作站模板；示例 CSV 来自 DEMO-002 理论模拟；共享六色系列色板副本 | 接受 1–6 列逐行对齐系列，要求 x 严格递增且无缺失；绘图不处理数据。投稿、编辑器、跨平台和独立复核待完成 |

## 字体策略

本工作站暂不规定必须安装的字体，也不打包或再分发字体文件。各模板应声明字体族和回退顺序，并在目标电脑检查替换、字形覆盖及导出效果。已有流程图配置使用 Times New Roman 与中文回退字体示例；字体存在性、嵌入许可和期刊要求仍需逐环境核验。

## 更新规则

新增素材前先分配稳定 ID；登记版本、适用范围、来源链接或来源路径、许可状态、可编辑源、预览/QA 记录和已知限制。来源、许可或投稿适配未确认时保留待核验状态。变更已有素材时创建新版本并保留旧版及引用，不静默覆盖。目录变更后同步更新此索引和建设进度。
