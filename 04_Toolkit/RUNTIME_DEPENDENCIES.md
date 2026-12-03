---
title: 工作站 Python 运行环境与依赖索引
version: '1.5'
updated: '2026-12-03'
status: partial_inventory
scope: 工作站当前主要 Python 工具组的直接依赖、锁定来源和已验证环境；不表示所有脚本均可在同一环境运行
source: 56 个非 outputs Python 文件的静态 import 扫描及各工具 README/环境记录
---

# Python 运行环境与依赖索引

本索引按任务选择环境，不提供单一的“全工作站安装”命令。静态扫描只统计源码中的直接 import；不会发现运行时动态加载、可选插件、外部可执行软件、字体或操作系统能力。示例输出目录里的复制脚本会造成计数重复。新资产应在自己的 README 中记录输入、命令、Python 与依赖版本、外部工具、输出摘要及实际验证环境。

## ZIP 相对链接检查

新增 [check_markdown_links.py](check_markdown_links.py)，可对工作站 ZIP 内的 Markdown 相对文件和图片目标做存在性扫描。v2.68 ZIP 的归档报告结果为 192 份 Markdown、3,878 个相对链接、断链 0。另对最终交付包 v2.69 直接复扫：194 份 Markdown、3,962 个相对链接、断链 0。后者是本轮复核结果，不代表 ZIP 内报告记录了同一快照；范围与限制见 [Markdown 链接完整性报告](MARKDOWN_LINK_AUDIT_v0.1.md)。扫描不解析 CommonMark 全部语法，也不核验标题锚点或远程 URL。

## ZIP 基础包构建

[build_workbench_package.py](build_workbench_package.py) 使用 Python 标准库，根据 `MANIFEST.sha256` 的显式文件清单构建 ZIP。它校验路径及 SHA-256，拒绝未登记文件，构建后检查 ZIP CRC 和成员集合；过程不要求安装第三方 Python 包。新文件登记与清单刷新规则见 [PACKAGE_BUILD.md](PACKAGE_BUILD.md)。

打包器的标准库 `unittest` 回归脚本见 [tests/test_build_workbench_package.py](tests/test_build_workbench_package.py)，覆盖路径穿越、Windows 盘符路径、越界符号链接、根目录内输出保护、重复清单路径、摘要漂移、隐式文件新增拒绝、显式登记和确定性归档。WSL2 Ubuntu 24.04.5 / CPython 3.12.3 下 8 项全部通过；Windows CPython 3.13 下 7 项通过，符号链接用例因系统权限跳过。运行命令见 PACKAGE_BUILD.md。

## 已登记的运行配置

| 配置 / 用途 | 直接依赖 | 版本与依赖来源 | 已验证范围 | 缺口 |
| --- | --- | --- | --- | --- |
| 质量检查、审查状态汇总、证据摘要核验 | PyYAML（导入名 `yaml`） | [requirements-quality-check.txt](requirements-quality-check.txt)，PyYAML 6.0.3 | CPython 3.9.10、3.13.15；v2.66 ZIP 解压副本 / WSL2 Ubuntu 24.04.5 / CPython 3.12.3 已运行；v2.67 ZIP 解压副本又在同一临时环境中与五种绘图模板一并复现。PyYAML 6.0.3、uv pip check 通过，24 份审查结构通过、167 项摘要匹配；详见[完整包 WSL 复现记录](WORKBENCH_FULL_REPLAY_WSL_v0.1.md) | 本索引不覆盖科学绘图脚本 |
| 单曲线光谱、直方图、多面板、散点区间、显式单元图 | Matplotlib | 使用 DEMO-006 的精确依赖组（Matplotlib 3.11.1 等11项固定版本） | v2.58 ZIP / Windows CPython 3.13.15、v2.64 ZIP / Windows CPython 3.14.3、v2.65 ZIP / WSL2 Ubuntu 24.04.5 / CPython 3.12.3 分别运行五种模板；各轮五项退出码均为 0 并生成 SVG/PDF/PNG 与来源记录。Windows 3.14 `pip check` 与 WSL `uv pip check` 通过，后两轮 PNG 均逐张目视检查；详见[3.14 复现记录](MATPLOTLIB_TEMPLATE_REPLAY_PY314_v0.1.md)和[WSL 复现记录](MATPLOTLIB_TEMPLATE_REPLAY_WSL_v0.1.md) | 两次运行均为同一 Windows 主机；非第二设备或跨操作系统验证。字体替代、GUI 编辑和目标投稿仍待核验；不覆盖可选外部内核 |
| Palette 6 灰度 / CVD 预览 | Matplotlib、Pillow（导入名 `PIL`）；CVD 还使用 NumPy | 各素材 README 写明工具依赖 | Palette 6 在 Matplotlib 3.11.1 隔离环境检查；部分本机预览已生成 | 无集中版本锁；跨平台和字体替代未验证 |
| DEMO-002 理论线形比较 | Matplotlib、NumPy、SciPy | [requirements-demo-002-lines.txt](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/requirements-demo-002-lines.txt)，12 项固定版本；样式与面板审计源码随包归档于 [`vendor/`](vendor/README.md) | Windows CPython 3.13.15 与 3.14.3、WSL2 Ubuntu 24.04.5 / CPython 3.12.3 均从 ZIP 解压副本运行，未传外部辅助脚本参数；三环境面板审计 PASS。CPython 3.14.3 的 CSV/PNG/审计 JSON 与基准摘要相同；Linux 输出 CSV 为 1601×4，最大绝对差 1.11e-16，中文 PNG 已目视检查 | PDF/SVG 与图像不要求跨系统字节一致；字体需在目标系统安装；跨实体设备、其他系统、GUI 编辑及投稿适配未验证。详见[Windows CPython 3.14 复现 v0.1](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_WINDOWS_PY314_REPLAY_v0.1.md)、[Windows 3.13 复现 v0.2](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_CLEAN_ENV_REPLAY_v0.2.md)和[WSL Linux 复现 v0.1](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_CROSS_PLATFORM_REPLAY_v0.1.md) |
| DEMO-006 OES 公开数据案例分析 | Matplotlib、NumPy、Pillow 及传递依赖 | `requirements-demo-006.txt` 精确版本；`requirements-demo-006-win-cp313-hashed.txt` 是 Windows x86_64 / CPython 3.13 专用 wheel 哈希锁 | CPython 3.13.14 Windows 离线安装、`pip check`、案例运行及 15 个输出文件摘要复核 | 哈希锁不能移用于其他 OS 或 Python ABI；另有模型敏感性脚本使用 SciPy，未包含在绘图锁内 |
| 材料科学图 / PDF 审阅辅助 | Matplotlib、Pillow、PyMuPDF（导入名 `fitz`）；个别图件外部加载 figure-style 内核 | 依具体案例 README；暂无全局锁 | DEMO-003 的 SVG 生成器只用 Python 标准库；部分 PDF 检查和 DEMO-005 图件在本机运行 | 不同脚本依赖不同；PDF/PNG 还可能依赖 Inkscape、字体或外部样式内核 |
| 技术报告 DOCX 构建 | `python-docx`（导入名 `docx`，并含 lxml 传递依赖） | 当前未登记独立 requirements 文件 | 有现成 DOCX / PDF 产物及本机导出记录 | 独立安装清单、干净环境重建尚待补充 |

## 本机代表性模板复现

2026-12-03 使用 DEMO-006 精确依赖组，在 v2.58 ZIP / Windows CPython 3.13.15、v2.64 ZIP / Windows CPython 3.14.3、v2.65 ZIP / WSL2 Ubuntu 24.04.5 / CPython 3.12.3 各运行五种通用模板；后两轮的隔离环境依赖检查通过。结果和范围见[3.13.15 复现记录](MATPLOTLIB_TEMPLATE_REPLAY_v0.1.md)、[3.14.3 复现记录](MATPLOTLIB_TEMPLATE_REPLAY_PY314_v0.1.md)与[WSL 复现记录](MATPLOTLIB_TEMPLATE_REPLAY_WSL_v0.1.md)。DEMO-002 使用专用 12 项依赖锁；样式与面板审计脚本随包保存，已在 Windows CPython 3.13.15/3.14.3 与 WSL2 Ubuntu 24.04.5 / CPython 3.12.3 运行。跨系统输出差异、字体选择与运行范围见[Windows CPython 3.14 复现 v0.1](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_WINDOWS_PY314_REPLAY_v0.1.md)、[Windows 3.13 复现 v0.2](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_CLEAN_ENV_REPLAY_v0.2.md)和[WSL Linux 复现 v0.1](../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/DEMO002_CROSS_PLATFORM_REPLAY_v0.1.md)。以上不代表在第二台实体设备或全工作站上的跨平台验收。

## 导入名与安装包名

| Python 导入名 | 常用发行包名 |
| --- | --- |
| `yaml` | `PyYAML` |
| `PIL` | `Pillow` |
| `fitz` | `PyMuPDF` |
| `docx` | `python-docx` |

Matplotlib、NumPy、SciPy 与 lxml 的导入名和发行包名基本同名。DEMO-002 将其使用的辅助脚本按来源与摘要归档在工作站；字体及 Inkscape 等外部可执行软件不属于 Python requirements 文件能够完整表达的依赖。

## 依赖安装原则

- 先选用具体工具或案例文档中的环境清单，不要把 DEMO-006 的 CPython 3.13 Windows wheel 哈希锁用于其他平台。
- 质量检查工具组可在工作站根目录执行 `python -m pip install -r 04_Toolkit/requirements-quality-check.txt`。
- 若某脚本没有锁定依赖，安装当前可用版本不等于复现了历史输出；应将实际 Python、发行包版本、操作系统、字体、外部工具及输出摘要写入案例记录。
- 可复现性结论只适用于明确记录且实际运行过的组合。未写入清单或未实测的组合标为待核验。

## 静态依赖扫描边界

2026-12-03 对 54 个非顶层 `outputs/` 的 Python 文件扫描 AST 导入语句，识别出 Matplotlib、PyYAML、NumPy、SciPy、Pillow、PyMuPDF、python-docx、lxml 等第三方模块，没有语法解析错误。扫描不会自动修改或补齐依赖，也不判定某依赖是否可以删除；新增脚本后应更新本索引和对应运行记录。
