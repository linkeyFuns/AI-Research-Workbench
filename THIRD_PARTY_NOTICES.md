# 第三方内容与许可登记

本仓库的原创代码与文档适用 [LICENSE](LICENSE)（MIT）。本文件登记**不属于**该许可范围的内容。
未核验授权的内容一律标为“待核验”，不得自行标记为 MIT 或其他开源许可。

登记字段：来源、作者、URL 或 DOI、原始许可、允许使用范围、是否允许再分发、是否需要署名、待核验事项。

## 1. 公开科研数据集

| 项目 | 内容 |
| --- | --- |
| 位置 | `05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/source/` |
| 名称 | Data underlying the publication: Time-resolved optical emission spectroscopy in CO2 nanosecond pulsed discharges |
| 作者 | Salden, A.; Martini, L. M.; Dilecce, G.; Tosi, P.; Ceppelli, M. |
| DOI | [10.4121/20254665.v1](https://doi.org/10.4121/20254665.v1) |
| 原始许可 | CC BY 4.0（4TU.ResearchData 元数据标注） |
| 允许使用范围 | 研究与再分发，须署名 |
| 允许再分发 | 是（依 CC BY 4.0） |
| 需要署名 | 是 |
| 待核验 | 下载日 2026-12-02；许可标注取自 4TU 元数据快照，详见案例 `source/source_record.json` 与 `sources.yaml` |
| 存储方式 | Git LFS |

## 2. 学术出版机构规范摘录

| 位置 | `00_Standards/` |
| --- | --- |
| 内容 | 期刊投稿指南、图件规范、学位论文规范、出版机构 AI 使用政策的摘录与结构化整理 |
| 权利人 | 各出版社、期刊与院校 |
| 原始许可 | 各机构自有条款，未授予本仓库再分发许可 |
| 允许使用范围 | 内部参考与核验 |
| 允许再分发 | **待核验** |
| 需要署名 | 是 |
| 待核验 | 逐份核验原始条款；对外发布前需确认是否可保留这些摘录 |

涉及机构：Nature Portfolio、IOP Publishing（PSST / PST）、Elsevier、ACS、AIP、APS、RSC、北京大学、NIST、JCGM、GB/T 7714。

## 3. 随包辅助脚本（授权待核验）

| 项目 | 内容 |
| --- | --- |
| 位置 | `04_Toolkit/vendor/figure-style/kernel.py`、`04_Toolkit/vendor/nature-figure/audit_panel_alignment.py` |
| 来源 | 用户本机 `%USERPROFILE%\.workbuddy\skills\` 下的原始 Python 文件，2026-12-03 按字节复制 |
| SHA-256 | `d60f25bc9a4f80e568b3a1ccf2a266de26d90e1821b4efb6b60ca4c93569a16b`、`3fd6426506e7a72326899b90cdce0fb4e3b80ba51b75d61a7fe25266578eed13` |
| 原始许可 | **源文件未包含许可证声明** |
| 允许再分发 | **待核验** |
| 待核验 | 对外发布本仓库前必须确认这两份脚本的使用与再分发授权；未确认前不得视为已授权内容 |

> 风险说明：这两份脚本位于**公开仓库**中且未附许可声明。在授权核验完成前，建议不要随交付包对外分发。

## 4. 第三方字体

本仓库**不打包、不再分发**任何字体文件。模板仅声明字体族名称与回退顺序（如 Times New Roman、SimSun、SimHei、Microsoft YaHei）。
字体授权、嵌入许可与目标期刊要求需逐环境核验。

## 5. 站内原创但未声明开放许可的素材

以下素材为工作站内原创，但素材说明中明确“未声明开放许可”或“再分发许可待核验”，因此不自动适用仓库级 MIT 许可：

| 素材 | 位置 | 状态 |
| --- | --- | --- |
| 七种通用论文图标注矢量组件 | `03_Assets/science_figure_annotation_kit_v0.1/` | 未声明开放许可 |
| 六色系列色板 CVD 预览 | `03_Assets/palette_series_6_cvd/` | 依据 Machado et al. (2009) 模型与 Colorspacious 文档实现；参数来源见素材说明 |
| 各图件模板与示例输出 | `02_Templates/figures/` | 再分发许可待核验 |
| 案例示意与输出 | `05_Research/` | 按案例记录 |

逐项状态以 [素材目录](03_Assets/ASSET_CATALOG.md) 为准。

## 6. 依赖软件（不随仓库分发）

| 依赖 | 用途 | 许可 |
| --- | --- | --- |
| Pydantic | 数据契约与校验 | MIT |
| PyYAML | YAML 读写 | MIT |
| Matplotlib | 科学绘图 | PSF 风格许可（Matplotlib License） |
| Pillow | 图像处理 | MIT-CMU |
| python-pptx | PPTX 生成 | MIT |
| PyMuPDF | PDF 检查 | AGPL-3.0 |
| Inkscape | SVG 导出（外部可执行程序） | GPL-2.0-or-later |
| LibreOffice | Office 转换（外部可执行程序） | MPL-2.0 |

> PyMuPDF 为 AGPL-3.0。若将本仓库代码与 PyMuPDF 组合成单一衍生作品分发，需评估 AGPL 义务。
> 本仓库仅通过可选依赖调用其 API，未复制其代码。

## 登记规则

1. 新增第三方内容前必须先登记，禁止先提交后补登记。
2. 授权未核验的内容保持“待核验”，不得改写为任何具体许可。
3. 发现疑似敏感信息或未授权内容进入 Git 历史时，只报告位置与风险，**不得**未经授权清理历史或强制推送。
4. 变更已有登记时保留旧条目并注明日期，不静默覆盖。
