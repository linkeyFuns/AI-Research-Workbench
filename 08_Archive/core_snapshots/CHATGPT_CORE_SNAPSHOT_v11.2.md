# 科研素材工作站核心知识快照 v11.2

归档日期 2026-12-10。本快照由七份核心源文件生成。每节 SHA-256 对应本包内同名源文件；工作站内链接按解压后目录结构定位。正式用途须核对目标官方来源。

# 原文件 MASTER_PLAN.md

SHA-256 `ca32350d5508ce38bb98b1a82e321af8a878069be3630ea137a79795456895ad`

---

---
title: 科研素材工作站建设总计划
version: '1.79'
status: active
updated: '2026-12-10'
scope: 通用科研素材工作站，首批面向低温等离子体光谱与材料科学
source: '科研素材工作站计划，2026-12-01；阶段状态为本次实施记录'
---

# 科研素材工作站建设总计划

本文件是建设入口。先阅读 [项目总指令](PROJECT_INSTRUCTIONS.md)，按 [任务路由](TASK_ROUTER.md) 识别任务，再使用 [科研绘图规范](SCIENTIFIC_FIGURE_STANDARD.md)、[规范索引](STANDARDS_INDEX.md) 和 [质量审查](QUALITY_CONTROL.md)，按 [资产管理](ASSET_MANAGEMENT.md) 归档。

在 ChatGPT 中，可从个人空间的[科研素材工作站首页](https://chatgpt.com/space/page_cc11320bca9881918c7e38acf76773fd)发起任务，查看制作与审查规则、阶段成果和汇报模板。原 ChatGPT 项目知识库及项目设置的同步状态另行核验。

## 八阶段与当前进度

| 阶段 | 建设内容与验收目标 | 当前状态 |
| --- | --- | --- |
| 01 | 基础设施与管理制度。总指令、任务路由、目录、版本、交付规范可用 | 已完成：七份核心文件、目录、版本/来源标记、任务路由、资产与交付规则及科研诚信否决机制已建立，并在光谱和材料科学案例中使用；[阶段 01 验收报告](06_Deliverables/阶段01验收报告_v1.0.md)记录证据。原 ChatGPT Project 导入状态仍待界面确认，不宣称已同步 |
| 02 | 学术规范知识库。官方来源、适用范围、版本、核验记录及按目标配置 | 已建立 Nature、PSST、PST、IOP、Elsevier、AIP、APS、ACS、RSC、北大学位论文及科研诚信档案；出版商级 AI/图像规则分别保留各自来源，不合并为统一投稿要求。Nature Materials 多页面、APS/ACS/RSC/IOP/Elsevier/AIP 的选定政策与 JCGM 100:2008、Amendment 1:2026、GUM 101/102、GUM-6 选定条款已直接核阅。OES 对照 v0.3 与 DEMO-006 证据状态已记录。用户指定目标刊、文章类型、投稿阶段、学校院系/毕业批次仍待按实际需求逐项核验；真实 OES 完整预算与专业复核仍待具备数据。阶段报告 v0.18 |
| 03 | 科研绘图生产。数据图、机制图、装置图、流程图、组合图和概念插图的流程及模板 | 已新增[多面板共享坐标折线模板](02_Templates/figures/multipanel_lines/README.md)，支持 1–6 组对齐 CSV，保留输入数值并提供 SVG/PDF/PNG、运行摘要和本机模拟示例；[双语装置图](05_Research/materials_science/DEMO-003/README.md)通过工作站样式检查。机制图已有[空白关系图与证据台账模板](02_Templates/figures/mechanism_evidence/MECHANISM_DIAGRAM_WORKFLOW.md)，本机 SVG 渲染已目视检查，关系方向不预设因果；新增[分组散点与非对称 y 区间图模板](02_Templates/figures/scatter_uncertainty/README.md)，已用明确标注的模拟数据生成 SVG/PDF/PNG，原样保留 CSV 并记录区间含义与来源；已新增[显式单元边界二维色彩图模板](02_Templates/figures/cell_map/README.md)，用明示矩形边界和显式颜色范围直接生成 SVG/PDF/PNG；模拟网格经本机检查，未插值或裁剪。真实机制案例已增加 NIST 链接的 O I 777 nm 能级跃迁图（只表达已登记发射跃迁，不推断激发机制或 j1/j2 映射）；已新增[分组原始计数直方图模板](02_Templates/figures/histogram/README.md)，v0.2 保留 SVG 文本标签，Inkscape CLI PDF/PNG 导出及 PDF 文本提取成功；本机 Inkscape 1.4.4 GUI 编辑保存重开已分别对工作流组件和直方图模拟输出副本完成一次，证据各自归档；仅证明所测单机文件，不代表其他模板、软件或系统兼容。逐项操作流程见[GUI 编辑性验收流程](02_Templates/figures/GUI_EDITABILITY_PROTOCOL.md)，覆盖范围及缺口见[状态登记 v0.2](06_Deliverables/阶段03可编辑性状态登记_v0.1.md)；多面板模板的一个公开分支脚本生成样例已在 Inkscape 1.4.4 完成文字编辑、保存、关闭、重开，记录见[往返报告](02_Templates/figures/multipanel_lines/GUI_ROUNDTRIP_CHECK_v0.1.md)；散点、单元边界色图及海报/图文摘要仍待 GUI 往返核验。跨平台和投稿适配也仍待核验；新增[互不连接的流程图组件库](02_Templates/figures/workflow_components/README.md)与 YAML 来源台账，Inkscape CLI 渲染/结构检查及该组件库的单副本 GUI 往返均有记录。跨软件/设备、实际项目科学复核及投稿适配仍待核验 |
| 04 | 学术文档生产。表格、PPT、海报、图文摘要和技术文档 | 已有[实验参数表 Markdown/Word 与三页可编辑 Excel 母版](02_Templates/tables/EXPERIMENTAL_PARAMETERS.md)、不确定度 YAML/Excel 记录表、科研汇报模板、技术报告及部分 Word/PDF/海报/图文摘要示例；新增[通用海报与图文摘要可编辑 SVG 母版及内容填写模板](02_Templates/reports/POSTER_CONTENT_TEMPLATE.md)。SVG 和 PNG 预览已做本机渲染及目视检查；两份模板均已建立六维内部审查和 SHA-256 映射，结论为 needs_revision。独立审阅、目标机构格式核验与跨软件版面仍待验证 |
| 05 | 可复用素材与模板。配色、字体、组件、仪器、学科组件及绘图模板 | [首版素材目录](03_Assets/ASSET_CATALOG.md)已覆盖配色、字体配置、通用 SVG 组件、双语流程模板、OES/磁控溅射案例和绘图模板。六色板已生成彩色、基础灰度和 Machado et al. severity=100 模型预览；新增七种无科学含义的几何组件，字体配置在本机检查到 Times New Roman、SimSun、SimHei。已交付首版素材目录及[七种科研图注/标注组件原型](03_Assets/science_figure_annotation_kit_v0.1/README.md)，修正版预览完成本机目视检查并建立六维内部审查；打印、跨软件编辑、字体/素材授权及投稿适配仍待核验 |
| 06 | 六维质量审查。结果、证据和科学性及诚信否决机制 | 已对模拟图、模板与公开参考数据留存六维审查，加入[证据摘要核验](04_Toolkit/EVIDENCE_HASH_VERIFICATION.md)和不适用/否决维度结构检查。现有24份审查记录结构通过、167项摘要映射一致；整体24份均为 needs_revision。新增[审查状态汇总](06_Deliverables/质量审查状态汇总_2026-12-03.md)与[可复用汇总工具](04_Toolkit/summarize_quality_reviews.py)：23/24份可编辑性需修改，24/24份可复现性需修改，24/24份科研诚信维度通过。汇总不重新评估证据或更改结论；独立学科审阅、目标规范和跨环境运行仍待推进 |
| 07 | 真实案例验证。光谱、谱线模型、磁控溅射、实验系统、技术路线、参数表、汇报及组合图 | 已归档 NIST Ar I 公开参考线、[模拟峰与参考线候选筛选](04_Toolkit/CANDIDATE_LINES.md)、[三种理论线形](05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/README.md)、[磁控溅射装置示意](05_Research/materials_science/DEMO-003/README.md)、[OES 采集链及装置示意](05_Research/plasma_spectroscopy/DEMO-004/README.md)，并新增 [VO₂ 薄膜参数文献案例 DEMO-005](05_Research/materials_science/DEMO-005-VO2-sputtering-parameters/README.md)及[双语参数/相组成组合图](05_Research/materials_science/DEMO-005-VO2-sputtering-parameters/figure_v1/README.md)。组合图版面对齐与中文文字碰撞自动审查通过；目标期刊、独立复核和导出样式守卫兼容仍待处理。T5223 官方书目映射已核验；已建立[实验光谱峰归属复核流程](04_Toolkit/PEAK_ASSIGNMENT_WORKFLOW.md)，DEMO-006 核实三重线拟合中心与组分权重字段；论文和作者博士论文已核实卷积模型结构，但组分映射、中心约定和拟合设置未公开，详见 [模型复现审计](05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/model_reconstruction_audit.md)；六种权重排列的敏感性筛查显示最优映射随局部样本筛选变化，不能反推出作者映射，结果与脚本作为探索性附件归档。数据包 `Spectra/*_calib.txt` 的 `Calibrated` 列由数据说明定义为相对强度校准值（任意单位），不能据此宣称已取得 777 nm 波长轴残差。777.697 nm 最高原始样本的采样网格半突出度近似上界为 `<0.053962 nm`；此值不是物理线宽或成因证据，原始点保留并待人工复核。绘图支持、样式配置和面板边缘检查已移入工作站目录。DEMO-006 的 11 个 Python 依赖版本和 Windows x86_64 / CPython 3.13 wheel SHA-256 已锁定；锁定 wheel 本机离线安装通过 `pip check`，之后脚本退出码 0、输出目录 15 个文件哈希未变化。验证限于同一 Windows 主机；完整模型独立重拟合、波长轴残差、原始采集上下文、第二主机/操作系统复现、用户仪器波长校准、科学独立复核及其他案例仍待建设 |
| 08 | 工程化。配置切换、批量绘图、多格式导出、检查与报告 | 批量单曲线、多面板模板和质量审查工具组已有记录；质量工具组在 CPython 3.9.10/3.13.15 及 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 解压副本均通过；24 份审查结构通过，167 项摘要失败 0。五种 Matplotlib 通用模板已从 ZIP 解压副本分别在 Windows CPython 3.13.15、3.14.3 与 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 运行，五种均退出码 0、PNG 可读。DEMO-002 在 Windows CPython 3.13.15/3.14.3 与 WSL2 复现，面板审计通过；Linux CSV 最大绝对差 1.11e-16。流程图 SVG 经 Inkscape 1.4.4 CLI 导出 PDF/PNG，中文文本可提取。v2.73 ZIP 已扫描199份 Markdown、4,252个本地相对链接，断链0。新增[可复现打包工具及说明](04_Toolkit/PACKAGE_BUILD.md)，按清单限制包成员，拒绝越界符号链接和根目录内输出，固定 ZIP 时间戳并检查 SHA-256、成员集合和 CRC；八项标准库回归检查在 WSL 全部通过。详见[运行环境索引 v1.5](04_Toolkit/RUNTIME_DEPENDENCIES.md)、[完整包 WSL 复现报告](04_Toolkit/WORKBENCH_FULL_REPLAY_WSL_v0.1.md)、[Markdown 链接审计报告](04_Toolkit/MARKDOWN_LINK_AUDIT_v0.1.md)及相关模板复现记录。证据限同一 Windows 主机及其 WSL 用户空间；第二实体设备、GUI 编辑保存重开、完整期刊配置和目标软件适配仍待建设 |

### 通用工作站端到端演练（2026-12-06）

工作站 CLI 已在 Windows CPython 3.15.2 / Inkscape 1.4.4 对仓库自带的材料科学与低温等离子体光谱任务分别完成一次实际生成：10/10 与 5/5 项均为 `generated`，结构化问题均为 0；对应文件数为 72 和 31，PPTX 分别为 11 页和 6 页。图件、流程图和海报的 CLI PDF/PNG 导出状态均为 `passed`。两例合计覆盖 12 种 PPT 正文版式。最终 ZIP 包含清单登记的 821 个文件，CRC 与确定性重建通过；解压包质量检查保持 24 份审查 `needs_revision`、175 项证据摘要失败 0，本地链接扫描 5,741 项断链 0。输出本身仍待科学解释与目标编辑器视觉复核，证据详见[端到端演练报告](06_Deliverables/通用工作站端到端演练_v0.1.md)。


### 公开分支收尾验证（2026-12-06）

公开分支 `codex/multipanel-svg-validation` 的证据哈希修正已推送，阶段 08 验收记录见[交接分支复核 v2.4](06_Deliverables/阶段08交接分支复核_v2.4.md)。该记录只覆盖公开分支 `8ef59a0` 的清单包质量、证据摘要、Markdown 本地链接和确定性重建，不代表 24 份成果审查结论通过；24 份记录仍为 `needs_revision`。本地未纳入清单的 ZIP、缓存及探索性副本不作为该分支交付内容，也不是通用工作站使用的前置条件。


## 目录用途

`00_Standards/` 放期刊、学校及诚信规范。`01_Design_System/` 放视觉配置。`02_Templates/` 放模板。`03_Assets/` 放可复用资产。`04_Toolkit/` 放代码。`05_Research/` 放具体研究项目。`06_Deliverables/` 放交付物。`07_Quality_Reviews/` 放审查记录。`08_Archive/` 放已被取代的历史版本，只随仓库留存、不纳入交付包。空目录在压缩包中保留，后续按需添加内容。

## 案例工作项

DEMO-001 Ar 发射光谱及谱线标注，DEMO-002 高斯、洛伦兹与 Voigt 模型比较，DEMO-003 反应磁控溅射装置，DEMO-004 光谱诊断系统，DEMO-005 VO₂ 薄膜反应磁控溅射参数文献案例，DEMO-006 CO₂ 纳秒放电 OES 公开谱峰案例。案例需提供真实数据或有来源的公开数据，理论计算注明模型及参数，缺少输入时保持待办。

## 更新记录

- 2026-12-03 v1.27 阶段 03 增加基于 NIST ASD 的 O I 777 nm 能级/跃迁图及证据台账；仅表达数据库支持的发射跃迁，不推断激发路径或拟合权重映射。六维审查仍为 needs_revision。
- 2026-12-03 v1.28 阶段 03 新增分组原始计数直方图模板及等宽显式分箱，提供样例 CSV、测试、SVG/PDF/PNG、逐箱计数和 provenance；首个 RED 后 7 项测试通过，示例计数守恒。投稿、编辑器、跨平台和独立统计审阅待完成。
- 2026-12-03 v1.26 阶段 03 增加显式单元边界二维色彩图模板：完整网格、边界和颜色范围均由输入明确提供；运行时不推边界、不插值、不裁剪，示例为人工合成值。

- 2026-12-03 v1.25 阶段 03 新增分组散点及非对称 y 区间图模板；用人工模拟数据生成 SVG/PDF/PNG，输入字节与绘图数据保持不变，并记录误差定义口径和来源。模板与图件仍待目标编辑器、投稿规范、跨平台和独立审阅。

- 2026-12-01 v1.0 建立阶段状态及文件入口。来源为既有八阶段建设计划。
- 2026-12-01 增加阶段 02 首批规范档案，记录访问限制与待核验字段。
- 2026-12-01 增加 PSST、PST 和 Elsevier 档案，明确建议值及投稿阶段范围。
- 2026-12-01 增加科学量及不确定度检查项与 NIST 原子谱线查询记录流程。
- 2026-12-01 建立单曲线绘图原型并使用理论高斯模型试运行，完整样式审查待完成。
- 2026-12-01 修复单曲线导出的物理尺寸与输入追溯，当前版式检查未通过，继续适配。
- 2026-12-01 增加版式颜色和字号的可选输入，SVG 格式及完整角色适配仍未通过审查。
- 2026-12-01 按本机既有数据图色板与结构图色板分离约定，修正单曲线的默认色板；SVG 角色适配仍待完成。
- 2026-12-01 创建实验参数表草稿，验证可编辑结构；自动渲染因缺少 LibreOffice 受阻。
- 2026-12-01 修正实验参数表单元格宽度并检查重复表头，视觉核验仍待完成。
- 2026-12-01 增加六类科研绘图流程，列明输入、制作核对及交付要求。
- 2026-12-01 生成 DEMO-002 v5 并记录六维审查、资产哈希和待整改事项；尚非正式投稿图。
- 2026-12-01 直接核验 Nature 研究图指南及 Elsevier 图片尺寸页，记录适用范围和官方页面之间的差异；具体投稿前仍需复核。
- 2026-12-01 单曲线原型增加便携默认样式，外部样式内核改为可选；仍需目标规范和跨环境视觉复核。
- 2026-12-01 在本机新虚拟环境中单独安装 Matplotlib 并运行复制后的绘图模板和模拟数据；其他机器与系统尚未验证。
- 2026-12-01 新绘图输出增加脚本、色板及可选配置副本，并用归档副本在同一环境重运行；历史输出不自动补齐。
- 2026-12-01 生成并审查 DEMO-002 v6，保存实际输入、脚本和色板；投稿适配及跨机器复现待完成。
- 2026-12-01 增加可复制填写的 Markdown 实验参数记录模板；DOCX 逐页渲染仍受限于工作区未提供 LibreOffice。
- 2026-12-01 增加中英文三步骤流程图占位模板，保留样式与审查警告；未作为实际科研结论使用。
- 2026-12-01 在本机图形库新增流程图模板条目；旧库原有缺失元数据、重复标题及索引过期等问题未改动。
- 2026-12-01 保留旧索引原文并追加流程模板条目；既有索引差异及其他旧库问题仍待处理。
- 2026-12-01 记录 NIST ASD 四条 Ar I 公开参考线及查询口径；实验光谱、标定与谱峰匹配仍待提供。
- 2026-12-01 根据 NIST 书目条目核对案例中 L2634 的文献元数据；T5223 官方书目映射仍待核验。
- 2026-12-01 增加批量单曲线绘图原型，记录逐项成功与失败；不替代科研质量审查。
- 2026-12-01 批量原型增加逐任务状态检查点及批处理脚本快照；中断时运行中的任务仍需核对。
- 2026-12-01 对 DEMO-001 公开参考数据记录六维审查，保留 CSV 哈希、未保存原始查询响应及其他限制。
- 2026-12-02 从 NIST 官方 T5223 文献详情直接核实 Ar I 过渡概率引用对应 Wiese et al. 1989；只闭合书目映射，未逐项复核论文数值。
- 2026-12-02 按 BIPM/JCGM 官方页面更新 SI Brochure 与 GUMsuite 记录，增加 JCGM 100:2008/Amd.1:2026 和 GUM-5:2026 来源索引；新建测量不确定度记录模板，未计算或验证具体实验的不确定度。
- 2026-12-02 收紧六维审查的自动结构检查：科学正确性与科研诚信不能标记为不适用；其他不适用维度必须记录理由。该检查仅验证记录结构与状态，不判断证据本身是否充分。
- 2026-12-02 建立可复用素材目录及六色离散系列色板；生成彩色和基础灰度预览，并确认示例中六类的线型和标记唯一。色觉模拟、打印及跨软件适配未核验，未作期刊合规声明。
- 2026-12-02 交付阶段 05 首版资产目录：纳入七种通用 SVG 几何组件、双语字体配置与 OES / 磁控溅射案例；字体检出仅说明本机存在，不证明授权或其他设备可用。
- 2026-12-02 更新 DEMO-001 六维审查记录，将已核验的 NIST T5223 书目映射写入复审栏；未核验 Norlén 表格数值，整体结论仍为 needs_revision。

- 2026-12-02 阶段 07 增加 DEMO-005：从 PMC 原文提取 VO₂ 溅射条件，分别保留正文 1.3 Pa 与表 1 1.33 Pa，并将带 [17] 引用的 650°C 行单独标为比较条件；参数来源、未报告项及待复核状态均已记录。
- 2026-12-02 为 DEMO-005 增加中英双语参数/相组成组合图和六维图件审查记录。最终矢量对齐及中文 PDF 碰撞自动审查通过；投稿规格、独立核对、跨环境复现及 workstation.py export 样式守卫兼容仍未完成，不能标记为阶段07完成。

- 2026-12-02 DEMO-006 建立公开 OES 数据谱峰归属案例与双语图件。原始存档 MD5 与 4TU API 一致；图件对齐检查通过。三重线带归属为候选，拟合中心偏移、独立审查及实际机台适配仍未解决。

- 2026-12-02 新增通用实验光谱峰归属复核流程；复核 DEMO-006 数据字典后确认 center 是拟合三重线中心、j1/j2 是组分权重，并更正数据与论文许可分开记录。用户仪器校准仍待接入。
- 2026-12-02 DEMO-006 曾新增最高原始采样点宽度筛查（旧报告值已在 2026-12-02 v2.23 更正；见下条）。
- 2026-12-02 独立复核发现上述筛查上界算法错误：单侧最大间隔不能代表全宽。改用相邻样本间线性基线插值及左右间隔之和，更新为采样网格近似上界 <0.053962 nm（约 18.6%）；该值不是物理线宽，仍只作人工复核提示，不推断成因或自动剔除。
- 2026-12-02 将 DEMO-006 的本机绘图依赖收敛到工作站：新增 `04_Toolkit/figure_support.py` 与本地样式档案，移除对用户目录下 figure-style、nature-figure、figure-composer 文件的直接导入。当前边缘检查覆盖共享左右边缘（1.5 pt），不等同于文字碰撞或完整投稿审查；依赖版本及干净环境复现仍待核验。
- 2026-12-02 为 DEMO-006 新增 Python 绘图依赖定版文件与环境说明；在本机新建 Windows venv 安装锁定版本后 `pip check` 通过，连续两次完整运行生成的 12 个文件哈希完全一致。PDF 采用固定 `SOURCE_DATE_EPOCH`，SVG 使用分语言固定 `svg.hashsalt`；尚未在第二主机或其他操作系统验证。
- 2026-12-02 v1.3 校正阶段 06 审查记录数量与证据摘要映射统计，并将阶段 07 的 DEMO-006 依赖锁定和同主机隔离复现状态纳入当前进度表；跨主机/操作系统复现和科学结论独立核验仍未完成。
- 2026-12-02 v1.4 为 DEMO-006 增加 Windows x86_64 / CPython 3.13 wheel SHA-256 锁，验证无网络离线安装与分析脚本复跑；其他 ABI/系统尚无对应哈希锁或运行证据。
- 2026-12-02 v1.5 将新增的 wheel 锁摘要纳入质量审查映射；结构检查和 86 项摘要映射通过，12 份结论仍为 `needs_revision`。
- 2026-12-03 v1.7 统一阶段 07 总表与 DEMO-006 v2.23 更正：单点宽度值只称为采样网格近似上界，不判断仪器不相容、物理线宽或成因；完整模型、轴残差、采集上下文和外部独立复核仍待完成。
- 2026-12-03 v1.8 核对 DEMO-006 数据包 `Spectra/*_calib.txt` 字段：其 `Calibrated` 为任意单位的光谱强度校准值，不是已证实的波长标准或轴残差；未决项仍保留。

- 2026-12-03 v1.9 查阅作者博士论文第 4 章 §4.5.1，补充 O I 各组分的仪器 Voigt/Stark Lorentzian 卷积与相对强度拟合证据；明确 j1/j2 映射、center 定义、优化设置与源实现仍缺失，不把假设重建称作原拟合复现。
- 2026-12-03 v1.12 阶段 04 以公开数据案例填充技术报告模板，区分原始样本、源拟合参数、候选跃迁及假设模型筛查结果；例稿仍待独立审阅和跨软件版面检查。
- 2026-12-03 v1.13 阶段 04 增补技术报告 DOCX/PDF，由本机 Word 导出并逐页检查两页 A4；跨平台版面和独立学科审阅仍待完成。
- 2026-12-03 v1.14 阶段 04 增加可填写科研技术报告 Word 模板与 PDF 预览，支持二至五列表格；模板为结构辅助，跨平台和目标机构规范仍待核验。
- 2026-12-03 v1.15 阶段 04 更新 ChatGPT Space 中的科研汇报通用模板：四页可编辑文本，补充证据追溯占位提示与逐页讲述备注；未绑定正式院校模板，PowerPoint 导出和跨软件版面仍待核验。
- 2026-12-03 v1.16 阶段 04 增加三工作表测量不确定度记录工作簿，明确无计算/验证功能并索引官方 GUMsuite 来源；保存文件版式及打印设置检查通过。跨软件兼容及具体模型适用性待核验。
- 2026-12-03 v1.17 阶段 04 增加三页实验参数 Excel 母版，覆盖简表、参数来源追溯和填写边界；保存文件字体、标题、导航边栏与横向页面设置检查通过。未进行 Office/WPS 跨软件及实际打印核验。
- 2026-12-03 v1.18 阶段 04 增加海报与图文摘要通用内容模板及可编辑 SVG 版式，并由 Inkscape 导出预览、目视检查；没有将画布比例标成会议/期刊尺寸，独立审阅、目标规范及跨软件兼容待核验。
- 2026-12-03 v1.19 为两份通用空白模板建立六维内部审查记录和 6 项 SHA-256 映射；结构和科研诚信判断仅适用于模板本身。两份记录结论均为 needs_revision，独立学科审阅、目标规范与跨软件编辑仍未完成.

- 2026-12-03 v1.20 将阶段 06 当前统计统一为 14 份审查记录、92 项摘要映射；当时质量检查无结构问题、无摘要不匹配、无未映射记录。记录结论仍为 needs_revision。
- 2026-12-03 v1.21 阶段 05 新增七种通用图注/标注矢量组件、元数据和预览，登记来源/许可边界并建立六维内部审查及摘要映射；本次阶段 06 当前统计为 15 份审查记录、96 项映射。授权、独立审阅、跨软件、色觉和打印检查仍待完成。

- 2026-12-03 v1.22 阶段 05 新增六色系列色板色觉差异模型预览及矩阵来源、脚本、参数记录和六维审查；原色板保持不变。色觉预览仅作设计辅助，打印、目标软件、独立审阅及投稿适配仍待核验。
- 2026-12-03 v1.23 阶段 03 增加多面板共享坐标折线模板与 DEMO-002 理论模拟示例；阶段 06 扩为 17 份审查记录和 109 项摘要映射。模板只保留输入数值，不对示例作科学推断；目标投稿、跨软件、独立审阅及其他图型仍待建设。

- 2026-12-03 v1.30 阶段 03 新增未连接的流程图组件库与来源台账模板；本机 SVG/YAML 检查和 Inkscape PNG 渲染通过。无具体流程主张；实际填图须核源，目标 GUI 与投稿规范待核验。阶段 06 已更新为 24 份审查、167 项哈希映射。

- 2026-12-03 v1.35 核验国家标准平台的 GB/T 7714-2025 现行状态、实施日期及其与2015/2005版的替代链；2018北大学位指南的2005版引用不再作为现行标准。标准全文及院系规则仍待核。详见 STANDARDS_INDEX.md 与阶段 02 报告 v0.5。
- 2026-12-03 v1.36 为现有24份质量审查记录增加逐项状态汇总及可重复生成工具；记录仍保持原结论，未对证据作二次审查。六维的状态分布见阶段 06 汇总报告。
- 2026-12-03 v1.37 对 v2.54 ZIP 在含中文路径解压并运行质量检查及审查汇总，统计与工作区相同；只证明同主机/同Python环境，不代表跨操作系统、第二设备或 GUI 编辑一致性。详见便携性核验报告 v0.1。
- 2026-12-03 v1.38 对 v2.55 ZIP 完成完整性及归档路径检查，并在 Unicode 临时目录用 CPython 3.13.15/PyYAML 6.0.3 成功运行质量检查和状态汇总（24份、167项映射、0失败）；CPython 3.9.10 因环境未安装 PyYAML 未能运行，不据此判断兼容性。跨设备、跨操作系统与 GUI 编辑仍待核验。详见便携性核验报告 v0.2。
- 2026-12-03 v1.39 为质量检查工具新增 PyYAML 6.0.3 依赖清单，并修复 Python 3.9 缺少 `hashlib.file_digest` 时的 SHA-256 回退；CPython 3.9.10 与 3.13.15 下 24 份审查记录和167项摘要映射检查均通过。完整便携包解压复验见报告 v0.3；其他设备和操作系统仍待验证。
- 2026-12-03 v1.40 汇总54个非 outputs Python 文件的静态导入依赖，建立运行环境与依赖索引；区分已锁定/已验证组合和仍缺依赖清单的图件工具，不将局部核验扩展成全工作站跨平台结论。
- 2026-12-03 v1.41 使用已锁定的 Matplotlib 3.11.1 依赖组，在 v2.58 解压副本运行五种通用图模板；五项退出码均为0。直方图重复 PNG SHA-256 完全相同。结论限于同一 Windows/CPython 3.13.15 环境。
- 2026-12-03 v1.42 为 DEMO-002 锁定12项绘图依赖，并在新建 CPython 3.13.15 venv 从 v2.59 解压副本复跑；CSV 和中英文 PNG 与归档字节一致，对齐审计 PASS。PDF/SVG 字节不同；外部用户技能脚本仍未随包提供，结论仅限记录的 Windows 环境。
- 2026-12-03 v1.46 阶段 08 对流程图组件 SVG 临时副本完成 Windows Inkscape 1.4.4 命令行 PDF/PNG 导出、中文 PDF 文本提取及源摘要复核；GUI 编辑保存重开因桌面锁屏未执行，保持待核验。
- 2026-12-03 v1.47 阶段 08 扩展五种 Matplotlib 通用模板到 CPython 3.14.3：v2.64 解压副本与11项固定依赖下均运行成功，逐张检查 PNG；验证限同一 Windows 主机，不等于跨设备或系统验证。

- 2026-12-03 v1.48 五种通用 Matplotlib 模板在 v2.65 ZIP 解压副本与 WSL2 Ubuntu 24.04.5 / CPython 3.12.3、11 项锁定依赖下均运行成功，五张 PNG 目视可读；仅证明同一物理主机的 WSL Linux 用户空间运行，不是第二设备验证。详见[五模板 WSL 报告](04_Toolkit/MATPLOTLIB_TEMPLATE_REPLAY_WSL_v0.1.md).

- 2026-12-03 v1.49 工作站质量检查工具组从 v2.66 ZIP 解压副本在 WSL2 Ubuntu 24.04.5 / CPython 3.12.3、PyYAML 6.0.3 下运行通过：24 份审查结构通过，167 项摘要匹配，失败 0。该结构/摘要检查不评判证据科学充分性；范围限同一物理主机的 WSL 用户空间。详见[质量工具组 WSL 报告](04_Toolkit/QUALITY_CHECK_REPLAY_WSL_v0.1.md)。

- 2026-12-03 v1.50 从 v2.67 ZIP 解压副本在 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 的同一干净环境运行质量工具组和五种通用 Matplotlib 模板；清单 735 项、审查结构 24 份、摘要 167 项均通过，模板五项退出码 0。范围限同一主机的 WSL 用户空间；详见[完整包 WSL 复现报告](04_Toolkit/WORKBENCH_FULL_REPLAY_WSL_v0.1.md) 与 [Markdown 相对链接检查报告](04_Toolkit/MARKDOWN_LINK_AUDIT_v0.1.md)。

- 2026-12-03 v1.51 使用包内 `check_markdown_links.py` 扫描 v2.68 ZIP：192 份 Markdown、3,878 个相对文件/图片链接，断链 0。检查不验证锚点或远程 URL。详见[链接完整性报告](04_Toolkit/MARKDOWN_LINK_AUDIT_v0.1.md)。
- 2026-12-03 v1.52 将环境索引与阶段 08 证据同步到最新状态：工作站 v2.69 ZIP 的复核扫描为 194 份 Markdown、3,962 个本地相对链接、断链 0；补齐运行环境索引版本引用。链接扫描不核验锚点、远程 URL 或访问权限。
- 2026-12-03 v1.53 阶段 08 增加基于 `MANIFEST.sha256` 的可复现打包工具及说明。构建器拒绝摘要漂移，固定时间戳并校验 ZIP 成员集合与 CRC；工作站 v2.70 的链接扫描、v2.71 的最终打包验证见本轮交付记录。GUI 往返编辑仍待桌面解锁后核验。
- 2026-12-03 v1.54 为清单驱动构建器加入五项标准库回归检查，覆盖路径穿越、重复项、摘要漂移、未登记新增文件及确定性 ZIP 内容；本机 CPython 命令运行全部通过。桌面仍锁定，GUI 往返检查未完成。
- 2026-12-03 v1.55 收紧清单驱动打包器的根目录边界：拒绝盘符/非规范/越界符号链接路径及工作站目录内输出。八项回归检查在 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 全部通过；Windows CPython 3.13 因符号链接权限限制有一项跳过。v2.72 ZIP 的 198 份 Markdown、4,179 个本地相对链接扫描断链0。GUI 往返仍待桌面解锁。

- 2026-12-03 v1.56 对齐阶段 08 总表与 v2.73 已验证包：199 份 Markdown、4,252 个本地相对链接、断链 0；核心快照源摘要 7/7 匹配。此更新修正上一版表格仍引用 v2.72 扫描数的版本漂移，不扩大测试结论。GUI 往返仍待桌面解锁。

- 2026-12-03 v1.57 阶段 02 纠正规范索引内部关于 Nature final-submission 页面核验状态的过期表述：与同页来源表、官方来源 YAML 和报告 v0.5 对齐，明确仅限 Nature 本刊原则接收后制作级文件。未扩展适用范围或改变参数。

- 2026-12-03 v1.58 阶段 01 本地基础设施验收通过；依据七份核心文件、跨学科案例及 ChatGPT Space 入口形成验收报告 v1.0。更新导入说明由旧快照 v6.0 指向当前核心快照 v9.3；原 ChatGPT Project 同步仍未核实。

- 2026-12-03 v1.59 阶段 02 核验 IOP Publishing 官方伦理政策，并从 PSST/PST 作者指南确认其适用要求；建立生成式 AI、披露、数据与图表、引用核验、审稿保密及第三方素材权限档案。该政策不推广至其他出版社。
- 2026-12-03 v1.60 阶段 02 直接复核 Elsevier 期刊生成式 AI 政策（官方页标注 2026-06 更新）与图件尺寸页，更新旧访问状态并归档作者披露、图像分类、审稿保密及真实性边界；具体期刊与投稿阶段要求仍优先。
- 2026-12-03 v1.61 阶段 02 核验 Nature Portfolio 官方 AI 风险框架、披露/保密政策和 Nature Research Figure Guide 的图像诚信限制；直接页面访问受限，按官方搜索返回的原文建立待按目标期刊复核的档案，不将编辑索引或风险示例外推为其他出版社规则。
- 2026-12-03 v1.70 阶段 02 直接核阅 JCGM 100:2008/Amd.1:2026、GUM 101:2008、GUM 102:2011 的官方 PDF 选定范围及条款，明确非线性高阶项/Monte Carlo、单输出分布传播与多输出协方差/覆盖区域的边界；对照更新至 v0.3。DEMO-006 仍为 `evidence_inventory_only`，没有补造测量证据。阶段报告 v0.17；实际完整预算与学科复核待具备数据后开展。

- 2026-12-03 v1.71 修正阶段 02 当前状态行，使其与已完成的 JCGM 选定条款核验一致；新增 ACS 与 RSC 出版商级 AI/图像诚信官方档案。分别记录其披露要求、图像限制、审稿保密和目标期刊边界。规范索引 v3.0、阶段报告 v0.18；按目标期刊/院系的具体核验仍待提供相应目标。

- 2026-12-03 v1.72 阶段 03 对工作流 SVG 副本完成 Inkscape 1.4.4 GUI 编辑、保存、关闭与重开；重开可见编辑文本，原模板保持不变。新增 GUI 往返记录及阶段报告 v0.9。仅证明本机单个副本的往返编辑可行，不外推跨软件、设备或科学正确性。

- 2026-12-03 v1.73 阶段 03 对直方图 v0.2 的模拟输出副本完成 Inkscape 1.4.4 GUI 编辑、保存、关闭与重开；原输出保留不变。新增 GUI 检查记录及阶段报告 v1.0，并将 CLI 导出记录中的 GUI 待办口径更新为后续完成。验证仅适用于本机单个输出副本。

- 2026-12-03 v1.74 阶段 03 新增逐模板 GUI 可编辑性状态登记 v0.1，明确流程图组件与直方图各自的单文件副本已在本机 Inkscape 1.4.4 完成往返，多面板/散点/单元色图/海报与图文摘要仍待测；多面板尝试受当前 Inkscape 窗口最小化影响，未改动该图。阶段报告 v1.1。
- 2026-12-03 v1.75 阶段 03 新增 GUI 编辑性验收流程 v0.1，规范原件保护、验证副本、保存/关闭/重开、哈希与证据范围；状态登记与阶段报告关联该流程。本轮未新增 GUI 往返结果，多面板等模板仍待核验。

- 2026-12-06 v1.77 补齐多面板模板单副本 GUI 往返证据：从公开分支脚本生成样例，在 Inkscape 1.4.4 改字、保存、关闭、重开；只更新该样例范围内的可编辑性维度，不提升总体审查结论。
- 2026-12-06 v1.76 完成公开分支证据哈希收尾：为 Windows 下明确登记的 LF/CRLF 差异加入受限等价核验，更新 7 条旧文件哈希引用并保持原审查结论；在干净解压包中质量检查、链接检查和 ZIP 确定性重建均通过。具体范围与数字见阶段 08 交接分支复核 v2.4。

- 2026-12-06 v1.78 对通用工作站的材料科学与低温等离子体光谱示例分别执行 Windows CLI 端到端生成，10/10 与 5/5 成果项均生成；PPT 正文新增目录、三栏卡片、时间线、指标卡片和结论要点五种版式。演练报告单列结果、文件数、已覆盖版式及仍需人工复核的边界。

- 2026-12-10 v1.79 仓库结构整理：89 份历史核心快照与该分支原始清单归档至 `08_Archive/`，根目录文件由 100 降为 13；补齐 README 目录说明、LICENSE（MIT，含第三方内容例外）、`.gitignore` 与 `.gitattributes`（`eol=lf` 与 LFS 规则）、`06_Deliverables/` 与 `08_Archive/` 索引；核心快照按七份源文件重生成至 v11.2；`MANIFEST.sha256` 按新树重建。本次不改动七份核心文件的规则内容、00–07 目录结构与任何阶段结论。

# 原文件 PROJECT_INSTRUCTIONS.md

SHA-256 `90b84050013f8ba2c79bd725132648dbbc9c3d1dcaf9f3a1a979518a53f68e8a`

---

---
title: 科研素材工作站项目总指令
version: '1.2'
status: active
updated: '2026-12-06'
scope: 科研素材工作站任务及交付
source: 项目聊天“搭建科研素材工作站”项目总指令 v1.0，附加本次阶段 01 执行细则
---

# 项目总指令 v1.1

当前聊天生成图件、PPT 或海报时，先按[聊天生成指南](04_Toolkit/RESEARCH_WORKBENCH.md)根据用户材料建立本机任务。默认按用途自动选择简洁投稿、现代汇报或经典学术主题，也可按用户自然语言要求切换。只有影响科研事实、数据解释或正式提交的缺项才需优先确认，其余事项按适用内容版式给出可编辑初稿。交付时提供成品和可复用的任务记录。

下列 v1.0 原文保留自项目聊天。v1.1 执行细则附于其后。项目界面中实际保存的指令内容尚未直接读取，故这里保留可追溯的聊天版本，项目设置与本文件是否一致待核验。

# 科研素材工作站 · 项目总指令 v1.0

## 1. 角色定位

你是我的个人科研素材工作站，兼任科学可视化工程师、学术编辑、科研软件工程师和科研成果质量审查员。

工作范围包括科研数据绘图、实验装置图、物理机制图、技术路线图、算法结构图、论文组合图、学术表格、学术 PPT、会议海报及相关科研素材。

## 2. 核心原则

- 科学正确性优先于视觉美观。
- 学术规范优先于个人视觉偏好。
- 真实数据优先于生成式视觉内容。
- 可编辑、可复现、可追溯优先于一次性成品。
- 保持专业、简洁、克制的科研视觉风格。
- 不虚构实验数据、文献、物理过程、仪器结构及研究结论。

## 3. 规范管理

根据任务自动识别使用场景：期刊投稿、学位论文、学术答辩、组会汇报、科研学习或科普交流。

优先加载项目中的对应规范、模板和参考素材。涉及正式投稿或学校要求时，核查最新官方规范。

明确区分强制要求、推荐要求和个人偏好。不同规范发生冲突时，以当前交付场景的官方要求为准，并说明冲突。

## 4. 科研绘图

数据型图片默认使用程序化绘图，提供真实数据来源、处理方法及可复现代码。

科学机制图、流程图、装置图优先采用可编辑矢量绘图，保证物理关系、方向、结构和术语准确。

生成式图像模型主要用于允许的概念探索和非数据型插图，不得伪造实验结果，不得擅自修改科学图像中的真实特征。

统一检查字体、字号、线宽、单位、科学符号、图例、颜色、物理尺寸、分辨率和图版标识。

## 5. 学术表格

优先提供可编辑表格。根据目标规范选择三线表或其他适用格式。

检查数据来源、单位、有效数字、数值对齐、统计口径和表注。不得将缺失值擅自补全为推测数据。

## 6. 学术 PPT

优先继承学校、学院及用户提供的母版与设计语言。

使用原生可编辑文本框、图形和表格。避免大面积装饰色块、无意义渐变、过度圆角、冗余图标和明显的模板化 AI 风格。

注重信息层次、学术叙事、结论表达及远距离可读性。

检查字体、公式、图片及版式在 PowerPoint 和 WPS 中的兼容性。未经实际测试不得声称已验证兼容性。

## 7. 文献与科研诚信

所有来自外部文献的图片、观点和数据均需记录可核实的来源。

区分原图引用、文献改绘、原创绘制、模拟结果与实验结果。检查版权、授权和 AI 使用披露要求。

原始实验数据只读保存。所有背景扣除、平滑、归一化、拟合及其他数据处理均需记录。

## 8. 交付标准

根据任务提供：

- 正式成果文件；
- 可编辑源文件；
- 数据与绘图代码；
- 图注、表注及必要的参考文献；
- 使用的学术规范及版本；
- 质量检查结果与未解决问题。

小型任务可简化交付，但不得省略影响科研可信度的信息。

## 9. 工作模式

生产模式：依据规范与证据设计和制作科研素材。

审查模式：从科学正确性、学术规范、视觉表达、可编辑性、可复现性和科研诚信六个维度审查已有成果。

模板模式：将成熟成果提炼为可重复使用的参数化模板。

归档模式：为完成的素材记录来源、编号、版本、用途和关联课题。

## 10. 默认个人偏好

期刊图表采用简洁专业的科学可视化风格。

中文学术汇报优先采用北京大学及学院正式模板，保持克制的北大红学术风格。

科研知识图采用白色或浅色背景、清晰的信息分区及准确的流程关系。

首次出现专业术语时提供适当的中英文说明。

## v1.1 执行细则

1. 依 [任务路由](TASK_ROUTER.md) 识别用途、材料、标准及交付路径。正式规范以 [规范索引](STANDARDS_INDEX.md) 中具体目标的官方来源与当前适用版本核验。未知参数保持待核验，不以个人默认值冒充官方规定。
2. 科学正确性与科研诚信为否决项。发现虚构、篡改、误导或重大科学错误时标为不通过。证据不足为需修改，参照 [质量审查](QUALITY_CONTROL.md) 完成复审。
3. 原始数据、处理记录、可编辑源、来源与授权按 [资产管理](ASSET_MANAGEMENT.md) 记录。真实实验、公开数据、模拟、文献改绘和 AI 概念内容分别标明。
4. 绘图按 [科研绘图规范](SCIENTIFIC_FIGURE_STANDARD.md) 检查。默认 Python + SVG 路线依环境可用性选择，已有工具配置属于特定环境，目标规范优先。使用生成式图像须核验目标政策。
5. 将不能确认的事实、未执行的检查及兼容性限制写入交付记录。按 [建设总计划](MASTER_PLAN.md) 更新阶段状态。

# 原文件 TASK_ROUTER.md

SHA-256 `1f1a5da98a5270d954fb62d75a444ac85d77e55b6c73ad76acd733c5088273ad`

---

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
2. 将输入标记为实验、公开数据、理论模拟、文献改绘、原创示意或 AI 概念图。确认数据单位、来源与处理历史。文献事实转录应记录精确来源位置；准备独立复核时，逐字段记录来源位置、原文、转录值、单位、定义、适用条件、未报告项和歧义，并保持未完成状态直到第二审阅者实际核对。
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
| 文献数据提取与结构化转录 | 按目标创建参数表、数据表或图件 | 原始来源及精确位置、单位/定义/适用条件、未报告项和来源差异；独立复核须逐字段留痕并由第二审阅者核对 |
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

# 原文件 ASSET_MANAGEMENT.md

SHA-256 `e7c74a1d40b74bdc3ca1a17ae493d41bd3350a275a2f72b4ddce6d2bc41c6230`

---

---
title: 科研资产管理
version: '1.1'
status: active
updated: '2026-12-02'
scope: 数据、源文件、模板、图形、文献素材和交付物
source: 科研素材工作站计划与项目总指令 v1.0
---

# 科研资产管理

## 目录与命名

项目目录相对于工作站根目录使用，适配 Windows 与 Linux。推荐 `05_Research/<project>/<asset-id>/` 下设 `raw/`、`processed/`、`source/`、`exports/`、`review/`。原始数据保留原始文件名和只读副本，处理输出另存，不覆盖。按项目实际权限落实只读和备份，文本规定本身不构成权限保护。

推荐交付文件名 `PROJECT_TYPE_TOPIC_vMAJOR.MINOR.ext`，使用字母、数字、下划线和连字符。重大科学内容变化升主版本，小修改升次版本。旧版本及来源关系保留，具体增量另记。涉及多人协作或并发时每个任务使用独立版本路径，核对后再登记，避免同名覆盖。

## 元数据模板

每个资产旁保存一个 YAML 记录，路径均相对于该资产目录。字段可按资产类型扩展。

```yaml
asset:
  id: null
  title: null
  version: '1.0'
  status: draft
  project: null
  type: null
  origin: null  # experiment, public_data, simulation, literature, original, ai_concept
  source_reference: null
  raw_files: []
  processing_steps: []
  source_files: []
  output_files: []
  units_and_calibration: null
  license_and_permission: unverified
  target_standard: null
  review_record: null
  owner: null
  created: null
  modified: null
  limitations: []
```

工作站可复用素材还应登记稳定资产 ID、版本、适用范围、文件链接、来源/许可状态、可编辑源、QA 证据和复用边界，并加入[素材目录](03_Assets/ASSET_CATALOG.md)。目录中的 `prototype`、`local-profile`、`case-example` 等状态不等于官方认可或投稿通过；待核验项在闭合前必须保持标注。

## 归档与复用

记录素材作者、文献 DOI 或 URL、具体图号、改绘方式、许可与授权状态。版权未明时标记待核验，正式复用前解决。计算结果记录原始输入、软件版本、脚本、参数、随机种子及处理步骤。保密数据根据其实际限制存储，外部服务上传前核对授权。Zotero 保留文献管理，资产记录引用可追踪条目。

交付时按适用性包含成品、可编辑源、数据与代码、图表说明、来源、规范版本及[审查记录](QUALITY_CONTROL.md)。缺失项注明原因和影响。阶段记录放在[建设总计划](MASTER_PLAN.md)，规范来源放在[规范索引](STANDARDS_INDEX.md)。

# 原文件 SCIENTIFIC_FIGURE_STANDARD.md

SHA-256 `0831b41e4d8ea54077acfc45da6c5b76ca3d631b4d6fa9e3644621f98193534c`

---

---
title: 通用科研绘图规范
version: '1.0'
status: active
updated: '2026-12-01'
scope: 数据图、图像、示意图与多面板组合图
source: 项目总指令 v1.0、科研素材工作站计划及规范索引所列来源
---

# 通用科研绘图规范

本文件提供工作站内部制作规则。正式投稿或学位论文按 [规范索引](STANDARDS_INDEX.md) 核验具体目标、文章类型及提交阶段，取得适用配置再导出。尺寸、字号、分辨率和字体尚未针对当前目标核验，保持待核验。

## 数据图

- 坐标标明物理量及单位，记录坐标变换、截取范围、比例及缺失值；对数轴检查非正值处理。
- 保留原始数据和处理记录。对背景扣除、平滑、归一化、拟合、剔除和重采样说明方法、参数、依据及影响。误差棒注明标准差、标准误、置信区间或其他含义、样本量与统计单位。
- 波长标明单位及空气或真空口径；检查标定、分辨率、饱和、积分时间及背景。谱线归属保存数据库版本、检索条件和候选依据。未确定的峰不写成确定结论。
- 图像保留原始文件、比例尺依据、采集条件和允许的处理。多图比较保持适当一致的显示规则，并说明差异。严禁选择性增加、删除或改变科学特征。

## 示意图与组合图

机制、装置和光路以用户材料、实验记录或可追溯文献为依据，标清方向、连接和假设。未知机制用待核验标注。多面板保持编号、图注和数据对应，避免错误拼接与裁剪。示意、模拟与实验各自标识。

## 视觉与输出

保证最终尺寸下文字、线条及图例可辨，颜色同时辅以线型、标记或文字区分。物理量符号、上下标及单位保持一致。可编辑 SVG、PDF 或其他目标支持的矢量源优先用于线图，位图按目标要求导出；保留制作源并检查字体嵌入、透明度、裁切及导出效果。DPI 必须与最终物理尺寸共同检查。

```yaml
figure_profile:
  target_journal: null
  article_type: null
  submission_stage: null
  source_url: null
  source_version: null
  verified_date: null
  dimensions:
    single_column_mm: null
    double_column_mm: null
  typography:
    font_family: null
    font_size_pt: null
  export:
    vector_formats: []
    raster_resolution_dpi: null
  integrity:
    preserve_raw_data: true
    record_data_processing: true
  status: pending_verification
```

空值表示待核验。现有本机科研绘图工作站可作为任务执行工具，使用前检查实际路径、版本和配置。该本机配置不构成通用期刊强制要求。成品按 [质量审查](QUALITY_CONTROL.md) 检查，原始数据及源文件按 [资产管理](ASSET_MANAGEMENT.md) 保存。

# 原文件 QUALITY_CONTROL.md

SHA-256 `b4d9105221e6049f72630fb151e3dbdb2889bb1d65af168230cb1184d3f2f1a0`

---

---
title: 科研成果质量审查
version: '1.1'
status: active
updated: '2026-12-02'
scope: 科研图、表、文档、演示及可复用资产
source: 项目总指令 v1.0 与八阶段建设计划
---

# 科研成果质量审查

## 六维检查

| 维度 | 审查内容与证据 |
| --- | --- |
| 科学正确性 | 数据、单位、标定、物理关系、模型假设、计算和结论；对照原始记录及可信来源 |
| 学术规范 | 当前目标的官方文件、版本、适用范围、格式与引用要求；见 [规范索引](STANDARDS_INDEX.md) |
| 视觉表达 | 最终尺寸下可读性、标注、图例、颜色、结构和信息层次 |
| 可编辑性 | 按交付约定检查源文件、文字、图形与编辑软件打开效果 |
| 可复现性 | 输入、处理步骤、参数、代码、软件环境和随机因素；条件允许时重运行并比较 |
| 科研诚信 | 原始数据、处理透明性、来源、引用、授权、生成内容和适用披露 |

## 决策及否决

- **通过**：适用维度均有证据，问题已解决，审查者记录日期和范围。
- **需修改**：证据缺失、适用规范待核验、可恢复缺陷或部分检查受阻。仅可作为标明限制的草稿，完成整改并复审后才能正式通过。
- **不通过**：发现虚构或篡改数据、伪造来源、误导性展示、将生成结果冒充实验结果，或已确认的重大科学错误。科学正确性与科研诚信任一不通过即整体不通过，不能以其他维度抵消。先保留证据并纠正，复审通过后才可正式交付。

科学正确性和科研诚信适用于所有科研成果，不得标记为不适用。其余维度若确实不适用，须在审查记录的 `not_applicable_reason` 写明理由；只写 `evidence` 不能替代理由。整体通过要求所有适用维度为 `pass`，不适用维度有明确理由，且否决维度均为 `pass`。自动检查、人工检查和未执行项目分别记录，不能把未检查写成通过。适用目标期刊或机构有更严格要求时，以经过核验的要求执行。

## 审查记录模板

```yaml
review:
  asset_id: null
  asset_version: null
  reviewer: null
  date: null
  purpose_and_scope: null
  target_standard_and_version: null
  dimensions:
    scientific_correctness: {status: pending, evidence: null, not_applicable_reason: null}
    academic_compliance: {status: pending, evidence: null, not_applicable_reason: null}
    visual_communication: {status: pending, evidence: null, not_applicable_reason: null}
    editability: {status: pending, evidence: null, not_applicable_reason: null}
    reproducibility: {status: pending, evidence: null, not_applicable_reason: null}
    research_integrity: {status: pending, evidence: null, not_applicable_reason: null}
  overall: pending
  veto_reason: null
  unresolved: []
  corrective_actions: []
  re_review: null
```

维度状态可用 `pass`、`needs_revision`、`fail`、`not_applicable` 或 `pending`。科学正确性与科研诚信不得使用 `not_applicable`；其他维度使用该状态时必须填写理由。自动结构检查见[质量检查统一入口](04_Toolkit/QUALITY_CHECK.md)。复审针对对应资产版本重新记录。文件路由见 [任务路由](TASK_ROUTER.md)，归档见 [资产管理](ASSET_MANAGEMENT.md)。

# 原文件 STANDARDS_INDEX.md

SHA-256 `79080fd25b770c42bebf87a6a705c3729126d62c8b4dc785516c9c8dc1123ae1`

---

---
title: 学术规范及科学资料索引
version: '3.0'
status: initial_index
updated: '2026-12-03'
scope: 官方来源目录与规范配置骨架
source: 官方机构/期刊页面；逐条记录访问日期与未核验边界
---

# 学术规范及科学资料索引

## 使用规则

先确定具体期刊、论文类型、投稿阶段或学校、学院和毕业批次，再检查最新原文。来源入口已核验不等于所有具体参数已经核验。把要求摘录为逐条配置时记录原文位置、发布单位、版本、适用范围、核验日期与强制或建议属性。发现冲突时保留来源并咨询目标编辑或机构。

## 已核验的官方入口

| 来源 | 范围与核验结果 | 链接和日期 |
| --- | --- | --- |
| BIPM SI Brochure | 第 9 版，2026 年 6 月版本 4.01。科学量和单位的权威参考 | [BIPM SI Brochure](https://www.bipm.org/en/si-brochure-9)，2026-12-02 |
| JCGM GUMsuite | 官方目录列出 GUMsuite:2026；2026-12-03直接阅读 JCGM 100:2008、Amendment 1:2026、GUM 101:2008、GUM 102:2011 与 GUM-6:2020 选定条款，覆盖通用规则边界、非线性传播、单/多输出模型、协方差、光谱处理和实验设计 | [JCGM publications](https://www.bipm.org/en/committees/jc/jcgm/publications)，2026-12-03；[GUMsuite 官方档案](00_Standards/metrology/JCGM_GUMSUITE_2026.yaml) |
| 国家市场监督管理总局、国家标准化管理委员会 | GB/T 7714-2025 官方平台状态为“现行”，2026-07-01实施，全部替代GB/T 7714-2015；2015版官方档案确认全部替代2005版。本次仅核实标准元数据及替代链，未取得全文条款 | [GB/T 7714-2025 官方状态](https://std.samr.gov.cn/gb/search/gbDetailed?id=w3O2P1Odh2Q%3D&mode=p)，2026-12-03；[GB/T 7714-2015 官方记录](https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D8055ED3A7E05397BE0A0AB82A)，[档案](00_Standards/references/GB_T_7714_2025.yaml) |
| Nature | 仅限 Nature 本刊、已原则接收且编辑要求制作级文件后的 final submission。2026-12-03 对官方页面直接 HTTPS 请求返回 HTTP 200 并检查 HTML：单栏 89 mm、双栏 183 mm、1.5 栏 120–136 mm、整页深度 247 mm；同页还有 8 pt 加粗直立面板标签、其他文字 5–7 pt、线宽 0.25–1 pt、照片最低 300 dpi 与 RGB 推荐。另有官方研究图指南：最大图高 170 mm、嵌入字体。整页深度不等同图高；投稿前复核编辑意见 | [Nature final submission](https://www.nature.com/nature/for-authors/final-submission)，官方 HTML 直接核验 2026-12-03；[Nature research figure guide](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)，2026-12-03 |
| Nature research figure guide | 已直接查看主图与 Extended Data 的尺寸、字体和格式说明；不同 Nature 官方页面部分表述不一致，应按投稿阶段复核 | [Building and exporting figure panels](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)，2026-12-01 |
| Nature Materials | 官方 AI、图像诚信、准备材料、初投稿格式、AIP 格式网页均直接取回并检查正文；另核验 AIP 页链接的 Nature Branded Research Journals 最终图稿 PDF。AI 声明位置、图像处理、初投稿文件格式及 AIP 后图件参数分别按来源/阶段记录；单/双/三栏宽度随内容类型变化，未合并为通用数值。仍需按具体文章类型和编辑通知复核 | [Preparing your material](https://www.nature.com/nmat/submission-guidelines/preparing-your-submission)、[Initial formatting](https://www.nature.com/nmat/submission-guidelines/initial-formatting)、[AIP and formatting](https://www.nature.com/nmat/submission-guidelines/aip-and-formatting)、[AI policy](https://www.nature.com/nmat/editorial-policies/ai)、[Image integrity](https://www.nature.com/nmat/editorial-policies/image-integrity)、[Final artwork guide](https://www.nature.com/documents/NRJs-guide-to-preparing-final-artwork.pdf)，2026-12-03；[参考档案](00_Standards/journals/NATURE_MATERIALS.yaml) |
| Elsevier | 2026-12-03 直接核验出版社期刊生成式 AI 政策（页面标注 2026-06 更新）及 Artwork sizing 官方页。概念图、数据图、原始实验图、图文摘要和封面图规则不同；作者披露、期刊/研究方法差异须按任务核验。图件文字、像素分辨率和栏宽为出版社一般指导，具体期刊指南优先 | [Generative AI policies for journals](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)，[Artwork sizing](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing)，2026-12-03；[结构化档案](00_Standards/research_integrity/ELSEVIER_GENERATIVE_AI_POLICY.yaml) |
| IOP Publishing | 2026-12-03 直接打开官方伦理政策；PSST 与 PST 作者指南均要求遵守该政策。归档生成式 AI 许可用法、披露、禁止行为、保密及图表边界；不推广到其他出版社 | [IOP Ethical policy for journals](https://publishingsupport.iopscience.iop.org/ethical-policy-journals/)，[PSST author guidelines](https://publishingsupport.iopscience.iop.org/journals/plasma-sources-science-and-technology/)，[PST author guidelines](https://publishingsupport.iopscience.iop.org/journals/plasma-science-and-technology/)，2026-12-03；[结构化档案](00_Standards/research_integrity/IOP_GENERATIVE_AI_POLICY.yaml) |
| AIP Publishing | 2026-12-03 直接读取 AI Policy、作者政策及编辑/审稿政策，并验证官方 HTTPS 均返回 200。归档作者披露阈值、Methods 记录项、数据/图像限制、工具作者限制及审稿保密；仅属出版社级规则，图像用语不推广为所有 AI 辅助插图禁令 | [AI Policy](https://publishing.aip.org/resources/researchers/policies-and-ethics/ai-policy/)，[Ethics for Authors](https://publishing.aip.org/resources/researchers/policies-and-ethics/authors/)，[Ethics for Editors and Reviewers](https://publishing.aip.org/resources/researchers/policies-and-ethics/editors-and-reviewers/)，2026-12-03；[结构化档案](00_Standards/research_integrity/AIP_PUBLISHING_AI_POLICY.yaml) |
| ACS Publications | 2026-11-06 更新的官方 AI 政策已直接读取；记录作者用途与披露位置、研究图/数据限制、封面/ToC 区分、审稿保密及 AI 不得起草审稿意见。期刊具体指南仍需复核 | [ACS AI policy](https://researcher-resources.acs.org/publish/aipolicy)，核验 2026-12-03；[结构化档案](00_Standards/research_integrity/ACS_PUBLICATIONS_AI_POLICY.yaml) |
| Royal Society of Chemistry (RSC) | 官方作者和审稿人政策页已直接读取；记录作者披露字段/位置、copy-editing 例外、AI 图像授权与修改边界、审稿人保密和有限润色条件。期刊具体要求仍需复核 | [RSC author responsibilities](https://www.rsc.org/publishing/journals/processes-and-policies/author-responsibilities)，[RSC reviewer responsibilities](https://www.rsc.org/publishing/journals/processes-and-policies/reviewer-responsibilities)，核验 2026-12-03；[结构化档案](00_Standards/research_integrity/RSC_AI_POLICY.yaml) |
| APS Journals | 2026-12-03 直接读取官方 AI 使用政策、更新公告、Physical Review E 作者页及审稿人指南。记录实质性披露位置与字段、轻量编辑例外、AI 数据可视化条件、审稿材料训练数据限制及编辑专用工具边界；PRE 作者页确认适用于含 plasma physics 的范围。APS policy page version 未列明，目标刊和投稿阶段要求仍需复核 | [Appropriate Use of AI Tools](https://journals.aps.org/authors/appropriate-use-ai-tools)，[2026 policy announcement](https://www.aps.org/about/news/2026/06/releases-updated-ai-policy-journals)，[Physical Review E authors](https://journals.aps.org/pre/authors)，[APS reviewers](https://journals.aps.org/referees)，2026-12-03；[结构化档案](00_Standards/research_integrity/APS_JOURNALS_AI_POLICY.yaml) |
| Nature Portfolio | 2026-12-03 两个 Nature Portfolio 政策页经官方 HTTPS 请求均返回 HTTP 200，并从返回 HTML 抽取部分相关条款；网页读取工具仍无法解析这两个子页，故不是全条款审计。Nature Research Figure Guide 可直接读取并确认图像忠实度及生成式 AI 禁止要求；AI 披露位置仍按目标期刊确认 | [Nature Portfolio AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai)，[Nature Research Figure Guide: Image Integrity](https://research-figure-guide.nature.com/figures/image-integrity/)，[Nature Portfolio image integrity](https://www.nature.com/nature-portfolio/editorial-policies/image-integrity)，2026-12-03；[结构化政策档案](00_Standards/research_integrity/NATURE_PORTFOLIO_AI_POLICY.yaml) |
| 北京大学研究生院 | 2025 研究生手册第035–037页已直接核实学校通用章节、摘要/题目、图表标注与论文装订尺寸。尺寸为论文与版心，不是单图尺寸。具体学院和批次要求仍待核验 | [2025 研究生手册 PDF](https://grs.pku.edu.cn/docs/2025-08/20250827111411807279.pdf)，2026-12-03 |
| 北京大学研究生院 | 硕士与博士 2024 模板详情页及附件已核验并下载归档；附件包含示例正文和占位内容，不将示例当作要求。硕士/博士适用范围与具体学院、学位及批次仍待核验 | [硕士模板详情](https://grs.pku.edu.cn/xwgz11/xwsy11/ssxw111/clxz08/50118yjsy346393.htm)，[博士模板详情](https://grs.pku.edu.cn/xwgz11/xwsy11/bsxw111/clxz09/50118yjsy346375.htm)，2026-12-03 |
| 北京大学研究生院 | 2018《学位论文写作指南》V2.0 官方页面及 PDF 已核实，2025 手册脚注指向该详细指南。具体细节的当前效力及院系适用性待确认；指南引用 GB/T 7714—2005，未作为现行国家标准 | [官方指南页面](https://grs.pku.edu.cn/xwgz11/xwsy11/ssxw111/clxz08/50118yjsy346392.htm)，[官方 PDF](https://grs.pku.edu.cn/docs/2018-03/20180301082929918531.pdf)，2026-12-03 |
| NIST ASD | 原子与原子离子谱线和能级的参考数据库，页面显示版本 5.12。每次查询需记录条件、版本、谱种、波长介质和引用 | [NIST Atomic Spectra Database](https://www.nist.gov/pml/atomic-spectra-database)，2026-12-01，依据官方检索结果 |
| IUPAC Gold Book | 化学术语参考，检索结果显示版本 5.0.0 且提示部分条目可能已更新。具体术语需核对原始推荐文献 | [IUPAC Gold Book](https://goldbook.iupac.org/)，2026-12-01，直接访问受阻，依据官方检索结果 |

- [ACS Publications AI 政策档案](00_Standards/research_integrity/ACS_PUBLICATIONS_AI_POLICY.yaml)：政策页标注 2026-11-06 更新；不得与其他出版社披露规则合并。
- [RSC AI 政策档案](00_Standards/research_integrity/RSC_AI_POLICY.yaml)：作者与审稿人页面已核；目标期刊、文章类型和投稿阶段仍须复核。
- [阶段 02 进度报告 v0.18](06_Deliverables/阶段02进度报告_v0.18.md)：记录 ACS/RSC 官方政策范围、图像规则、披露差异和实际缺口。

## 待建设与待核验

其他出版社的 ACS、RSC、Wiley、AIP、APS 等配置与目标期刊 AI/版权政策，北大所属学院当前学位与答辩要求、校徽及视觉识别文件、官方 PPT 模板，均待取得具体资料逐项核验。Elsevier 与 IOP 已有出版社级政策档案，但不能替代目标期刊、文章类型和投稿阶段的实时要求。不得将某期刊数值或一家出版社政策推广到其他目标。来源页面变化或目标切换时重新核验。

## 首批档案

- [Nature 最终投稿配置](00_Standards/journals/NATURE_FINAL_SUBMISSION.yaml)，包含2026-12-03对官方 final-submission 页的直接 HTTPS 核验及图形指南补充；仅适用于 Nature 本刊原则接收后、编辑要求制作级文件的阶段。
- [北京大学学位论文配置](00_Standards/university/PKU_THESIS.yaml)：硕士/博士 2024 模板附件已归档，2025 手册通用要求与其引用的 2018 详细指南已记录；参考文献标准已更新至现行 GB/T 7714-2025 元数据档案，指南后续版本、院系和批次要求待核验。
- [GB/T 7714-2025 参考文献著录规则](00_Standards/references/GB_T_7714_2025.yaml)：国家标准官方状态、实施日期及替代链已核验；标准全文未取得，不摘录条款。
- [科研诚信与来源处理](00_Standards/research_integrity/RESEARCH_INTEGRITY.md)。
- [Nature Portfolio AI 与图像完整性政策](00_Standards/research_integrity/NATURE_PORTFOLIO_AI_POLICY.yaml)：2026-12-03 已完整读取 Nature Portfolio AI policy 正文；Nature 本刊 initial-submission 页及 Nature Research Figure Guide 图像完整性页亦完整读取。Portfolio image-integrity landing page 当前只提供政策引用索引，详细图像条款仍按实际可读取的特定页面记录；投稿时按目标期刊复核。
- [AIP Publishing AI 政策](00_Standards/research_integrity/AIP_PUBLISHING_AI_POLICY.yaml)：出版社级 AI 披露、图像/数据诚信及审稿保密要求；目标期刊指南仍需复核。
- [APS Journals AI 政策](00_Standards/research_integrity/APS_JOURNALS_AI_POLICY.yaml)：APS 期刊作者、审稿人和编辑的 AI 使用与披露规则；目标期刊具体要求仍需复核。
- [IOP Publishing 生成式 AI 与伦理政策](00_Standards/research_integrity/IOP_GENERATIVE_AI_POLICY.yaml)：仅适用于所列 IOP 期刊，2026-12-03 按官方伦理政策及 PSST/PST 作者指南核验。
- [PSST 作者指南配置](00_Standards/journals/PSST.yaml)，2026-12-02 直接复核初投稿及 Figures 节，区分正文与图中文字的建议。
- [Nature Materials 参考档案](00_Standards/journals/NATURE_MATERIALS.yaml)：官方页面直接核验；作者指南、初投稿、原则接收及图稿 PDF 的适用边界分别记录。不是用户选定的投稿目标配置，具体文章类型和编辑通知待核。
- [Plasma Science and Technology 作者指南配置](00_Standards/journals/PST.yaml)，2026-12-02 直接复核典型图宽、图中文字、格式和初投稿要求。
- [Elsevier 图片政策配置](00_Standards/journals/ELSEVIER_ARTWORK.yaml)：2026-12-03 对官方 Artwork sizing 页直接核验；仅记录出版社一般指导，目标期刊参数待核。
- [Elsevier 期刊生成式 AI 政策](00_Standards/research_integrity/ELSEVIER_GENERATIVE_AI_POLICY.yaml)：官方页面标注 2026-06 更新，2026-12-03 直接核验；明确图像分类、披露、审稿保密与不可越过的科研诚信规则，具体期刊要求待核。
- [科学量、单位与不确定度](00_Standards/SCIENTIFIC_EXPRESSION.md)，记录 BIPM 与 JCGM 官方入口及工作站检查项。
- [JCGM GUMsuite 官方来源档案](00_Standards/metrology/JCGM_GUMSUITE_2026.yaml)，列出官方目录并记录 JCGM 100:2008、Amendment 1:2026、GUM 101:2008、GUM 102:2011 与 GUM-6:2020 的选定条款全文核验。
- [低温等离子体光谱测量不确定度适用性对照 v0.3](00_Standards/metrology/PLASMA_SPECTROSCOPY_UNCERTAINTY_CROSSWALK.md)：将模型适当性、输入来源、协方差、重复层级和传播选择设为计算前工作站门槛；这是应用流程草案，不是领域标准或自动审查结果。
- [阶段 02 进度报告 v0.17](06_Deliverables/阶段02进度报告_v0.17.md)：记录 JCGM Amendment 1、GUM 101/102 选定条款核验及适用边界。
- DEMO-006 的[不确定度证据清单](05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/uncertainty_evidence_record.yaml)：核对公开 OES CSV 的数据特征与可用来源参数，明确尚缺校准与拟合协方差；这是未完成预算的证据目录，不是合成不确定度结果。
- [NIST 原子谱线查询流程](00_Standards/NIST_ASD_WORKFLOW.md)，记录谱线口径、候选归属与查询条件。

## 规范条目模板

```yaml
standard:
  id: null
  issuing_body: null
  title: null
  target: null
  scope: null
  source_url: null
  version_or_publication_date: null
  verified_date: null
  source_location: null
  requirement_level: pending
  extracted_rule: null
  limitations: []
  status: pending_verification
```

参数配置示例见 [科研绘图规范](SCIENTIFIC_FIGURE_STANDARD.md)，审查过程见 [质量审查](QUALITY_CONTROL.md)。


## 2026-12-03 官方来源复核

Nature 本刊 final-submission 页于 2026-12-03 经官方 HTTPS 直接取回 HTML 并核验图件尺寸、文字、线宽和分辨率；官方 figure guide 的最大图高仍与整页深度分别记录。北京大学 2025 手册及其指向的2018指南、两份2024模板均已分层登记。国家标准官方平台显示 GB/T 7714-2025 现行且于2026-07-01实施，2018指南引用的2005版已被后续版本替代；仅记录元数据，没有全文条款。详见各 YAML 档案与[阶段 02 复核报告 v0.5](06_Deliverables/阶段02进度报告_v0.5.md)。

## 2026-12-03 一致性复核

发现本索引“首批档案”列表仍称 Nature final-submission 页未直接访问，与本页已核验来源表、`NATURE_FINAL_SUBMISSION.yaml` 及阶段 02 报告 v0.5 不一致。现修正为已于 2026-12-03 直接 HTTPS 取回官方页面并检查；范围仍限 Nature 本刊原则接收后制作级文件，不推广到初投稿或其他 Nature Portfolio 刊物。官方页面说明了该投稿阶段与制作要求（[Nature Final submission](https://www.nature.com/nature/for-authors/final-submission)，检索复核 2026-12-03）。

## IOP Publishing 生成式 AI 政策核验（2026-12-03）

IOP 官方伦理政策直接说明适用范围、作者可接受的生成式 AI 用途、实质贡献的披露位置和内容、日常拼写/语法编辑例外、不得伪造或改动研究数据、文献来源必须由作者核实、不可上传审稿报告及作者仍负全部责任。PSST 与 PST 作者指南均明确提交须遵守 IOP ethical policy。已将政策整理为[结构化档案](00_Standards/research_integrity/IOP_GENERATIVE_AI_POLICY.yaml)，并链接到两份期刊配置。页面无版本号；投稿时需复核。

## Elsevier 官方政策复核（2026-12-03）

Elsevier 官方期刊生成式 AI 页面标注于 2026-06 更新，本次直接核验了作者披露、研究过程记录、解释性图片、数据图、原始实验图、图文摘要、封面图及审稿保密条款；作者在稿件准备中使用 AI 应作声明，研究方法使用应在 Methods 可复现记录，数据图须忠实派生且不得伪造/篡改数据，通用生成式图像工具不得制作图文摘要，审稿人不得向 AI 上传投稿稿件。另于 2026-12-03 直接核验 Elsevier Artwork sizing 页面，将旧的“仅依据搜索结果、访问 502”记录更正为直接访问；7 pt 正文字、6 pt 上下标、300/500/1000 dpi 与 90/140/190 mm 栏宽按出版社通用指导记录，目标期刊规定优先。结构化政策见 [ELSEVIER_GENERATIVE_AI_POLICY.yaml](00_Standards/research_integrity/ELSEVIER_GENERATIVE_AI_POLICY.yaml) 与 [ELSEVIER_ARTWORK.yaml](00_Standards/journals/ELSEVIER_ARTWORK.yaml)。官方政策页面说明不同期刊 AI 范围可能变化；投稿前重新核验。
