# 在聊天里生成科研图件、PPT 和海报

在当前工作站聊天中发来数据、提纲或已有图件，并说明想要的成品。例如：

> 用附件里的数据做可编辑散点图，横轴是温度（°C），纵轴是膜厚（nm），误差棒是 SD。再用这张图做一份中文组会 PPT，并保留绘图设置，方便下次换数据。

> 用上一轮的结果和图注做 A0 纵向海报。结论只用我发来的内容。下次把第二张图替换掉。

AI 读取材料，把需求写入任务 JSON 并在本机运行。日常组会和内部展示使用通用学术版式。正式投稿、答辩或会议提交时，请说明目标期刊、学校或会议，AI 再核对当前官方要求。单位、误差含义、文献来源或设备连接关系缺失时，由 AI 集中确认会影响科学表达的问题。可先生成的版面或图件照常交付，未确认项目写入检查报告。

工作站提供“简洁投稿”“现代汇报”“经典学术”三套视觉主题。AI 根据用途自动匹配，也可以在任务顶层写 `theme`，或在单个成果上覆盖主题。PPT 自动生成封面，正文有 12 种版式：普通内容、章节过渡、结果强调、图文并列、双栏比较、流程步骤、总结、目录、三栏卡片、时间线、指标卡片和结论要点。海报有三栏研究展示、图文摘要和故事叙事版式。除普通内容外，PPT 正文版式用每页的 `layout` 明确指定；省略时仍根据内容自动匹配既有类型。

## 给执行任务的 AI

1. 用 [项目总指令](../PROJECT_INSTRUCTIONS.md) 和 [科研绘图规范](../SCIENTIFIC_FIGURE_STANDARD.md) 处理用户材料。需要整列重排或从 Excel 导出时，保留来源文件，另存准备给绘图器的 UTF-8 CSV，并将转换记录在 `source_note`。
2. 从下表或两个示例新建任务，填写用户已提供的信息，再调用本入口。使用新的输出目录。用户给出的 PPTX 空白母版可作为输入。要使用学术会议模板时应读取它的尺寸与版式；报告中写清实际采用的格式。
3. 读取 `report.json` 或 `report.md`。检查目标版面中图表文字、尺寸、引用、图注及需要人工确认的事实，向用户提供成果文件和任务记录的链接。只有实际打开或渲染过的软件才写为已检查。
4. 同类任务用上次交付目录里的 `task.json`。只换数据时用 `--replace-input ID=新路径`。同时换实验条件、来源或图注时，复制任务并更新对应字段。重复构建总是写入新目录。

## 本机入口

安装一次。已有可用的工作站 Python 环境时，使用其解释器安装缺失依赖。Windows 示例：

```powershell
py -3 -m venv .local_validation/workbench-env
$python = '.\.local_validation\workbench-env\Scripts\python.exe'
& $python -m pip install -r 04_Toolkit/requirements-research-workbench.txt
& $python -X utf8 04_Toolkit/research_workbench.py 04_Toolkit/workbench_examples/plasma.json --out .local_validation/delivery/plasma-01
& $python -X utf8 04_Toolkit/research_workbench.py .local_validation/delivery/plasma-01/task.json --out .local_validation/delivery/plasma-02 --replace-input 'profiles=C:\data\new-profiles.csv'
```

示意图、组合图和海报用 Inkscape CLI 导出 PDF 与 PNG。使用可执行文件路径作为 `--inkscape` 参数，或把可执行文件放入 PATH。程序也会识别本工作区已有的便携版。生成中文成果需要 Microsoft YaHei、Noto Sans CJK SC、SimHei 或 Arial Unicode MS 中的一种。可选的本机 PyMuPDF 用于测量导出 PDF 页面。

## 任务 JSON

顶层填写 `schema_version: 1`、`title`、`outputs`，可填写 `purpose`、`audience`、`language`、`authors` 和 `target`。中文默认为 `zh-CN`。 `inputs` 中每项有 `id` 和 `path`，路径相对于任务 JSON 或为绝对路径。输入可有 `source_kind`、`source_reference`。生成项通过输入 ID 或已生成图件 ID 引用材料。

| `outputs[].type` | 提供给生成器的信息 |
| --- | --- |
| `line` / `multipanel` | `input` 引用宽表 CSV。第一列是 x，后面是一到六列序列，普通折线使用一个序列。提供 `x_label`、`x_unit`、`y_label`、`y_unit`，可给每列指定 `titles`。|
| `scatter` | `input` 引用 `series,x,y[,yerr]` CSV。提供 x/y 的名字与单位。有误差列时提供 `uncertainty_meaning` 和 `uncertainty_reference`。 |
| `histogram` | `input` 引用 `series,value` CSV。提供 `bin_edges` 等宽区间边界，以及 `value_label`、`value_unit`。 |
| `heatmap` | `input` 引用 `x_left,x_right,y_bottom,y_top,value` CSV。提供 x/y/color 的名字和单位，以及 `color_min`、`color_max`。 |
| `bar` | `input` 引用宽表 CSV：第一列为类别，其余一到六列为系列数值。提供 `category_label`、`category_unit`、`value_label`、`value_unit`；`bar_mode` 可设 `grouped` 或 `stacked`。原值直接绘制，不自动求均值或汇总。 |
| `boxplot` / `violin` | `input` 引用 `series,value` 原始观测 CSV。提供 `value_label`、`value_unit`。箱线图显示中位数、四分位数和离群点；小提琴图显示核密度、中位数和输入观测点。 |
| `flow` / `roadmap` / `mechanism` / `device` | 提供 `title`、`nodes`、`edges` 和 `source_reference`。节点字段为 `id`、`label`，可指定从 0 起的 `row`、`column`。连线字段为 `from`、`to`，可给出 `label`，并用 `directed: false` 关闭箭头。装置、机制和路线按提供的节点及关系绘制。 |
| `asset` | 用 `input` 引用 SVG、PNG、JPEG 或 TIFF，再用生成项的 ID 把已有图加入 PPT、海报或组合图。SVG 须自包含，保留 `viewBox`，可用内部 ID 引用。 |
| `composite` | 用 `figures` 按顺序引用前述图件，`columns` 默认 2。面板标号、图注和来源随组合图导出。 |
| `ppt` | `slides` 中每页提供 `title`，可给 `bullets`、`notes`、`figures`、`table`。正文 `layout` 可设 `content`、`section`、`result`、`figure_text`、`comparison`、`process`、`summary`、`agenda`、`three_column`、`timeline`、`metric` 或 `takeaway`；省略时从内容判断。目录页用 `items`（字符串或含 `title`/`detail` 的对象）；三栏卡片用恰好 3 个 `columns` 对象（可含 `heading`、`body`、`bullets`）；时间线用 2–8 个 `events`（`date`、`title`、`detail`）；指标卡片用 1–4 个 `metrics`（必须提供有来源的 `value`，可含 `label`、`unit`、`context`）；结论要点页用 `key_result` 或 `takeaway` 加 `bullets`。图文页在左侧放 1–4 张图、右侧放结论和要点；双栏对比页使用 `left` / `right` 对象，流程页使用 `steps`，结果页可给 `key_result`。封面自动生成。默认 16:9，可提供空白 PPTX 母版。 |
| `poster` | `sections` 中每节有 `heading` 和 `paragraphs`，可用 `figures` 加图。`layout` 可设 `three_column`、`graphical_abstract` 或 `story`；省略时图文摘要标题自动选图文摘要布局，其余默认三栏。竖版故事型将图件纵向排布，横版图文摘要按多列并排。默认 A0 纵版，`size_mm: [420, 297]` 可生成 A3 横版。 |

每个生成项有唯一 `id`。任务顶层 `theme` 可设 `auto`、`submission`、`modern` 或 `classic`；单个成果可覆盖。自动选择根据用途匹配投稿、汇报或经典学术主题。数据图使用 `experiment`、`public` 或 `simulation`，图件还可用 `diagram`、`literature`、`original`、`ai_concept`。无量纲填 `1`，未知单位留空。图件用 `caption` 写用户需要看到的图注。绘图和示意图可指定 `width_mm`。数据图可指定 `text_size_pt`，散点、直方图和热图可指定 `height_mm`，折线类可指定 `panel_height_mm`。

指定期刊、机构或会议时，`target` 填 `name`、`official_url`、`checked_on`（ISO 日期）、已核对的 `requirements`，以及适用的 `figure_width_mm`、`poster_size_mm`。程序会采用尺寸默认值并报告不一致。其他要求由 AI 按来源逐项检查。未查到适用规则时可只记录名称，交付记录保留待核验状态。

## 示例与输出

- [光谱示例](workbench_examples/plasma.json)使用仓库中的理论线形，生成中文数据图、流程图、组会 PPT 和 A0 海报。
- [材料示例](workbench_examples/materials.json)使用公开材料案例的装置简图和参数摘录，另用明确标明的模拟数据演示散点、柱形图、直方图、箱线图、小提琴图、热图和组合图。

每次生成保留 `task.json`、`inputs/` 输入副本和摘要、`outputs/` 可编辑源及导出文件，以及 `report.md` 和 `report.json`。状态 `generated` 表示文件已生成，`draft` 表示有待确认项，`partial` 表示部分成果或格式未生成，`failed` 表示生成失败。进入正式科研用途前，依据本次具体成果完成 [质量审查](../QUALITY_CONTROL.md)。

端到端复核命令为 `python -m unittest discover -s 04_Toolkit -p test_research_workbench.py -v`。测试覆盖跨成果共用图件、数据替换、缺失来源时的部分交付、图表家族、三套主题，以及 PPT 页面结构和 SVG 海报版式。
