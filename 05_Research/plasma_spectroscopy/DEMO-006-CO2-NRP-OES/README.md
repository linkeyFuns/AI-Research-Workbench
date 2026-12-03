---
title: DEMO-006 CO2 纳秒重复脉冲放电 OES 峰归属示例
version: '1.2'
status: literature_dataset_analysis_pending_review
updated: '2026-12-03'
scope: 使用公开 CC BY 4.0 实测 OES 数据示范 O I 777 nm 三重线候选归属和分辨率限制；不代表本项目实验
source: Salden et al. 4TU.ResearchData DOI 10.4121/20254665.v1; Ceppelli et al. 2021 DOI 10.1088/1361-6595/ac2411
---

# DEMO-006：CO2 纳秒放电时分辨 OES 与 O I 三重线

## 目的与适用边界

这个案例用公开放电光谱展示“实测峰形—论文归属—NIST 候选谱线—仪器/等离子体线宽”如何并排核对。焦点是数据集标记为 E72、首个脉冲、延迟 105 ns 的 O I 777 nm 区间。论文将该带归属于中性氧 O I 的 777.194、777.417、777.539 nm 三重线；本示例不把展宽后的实测包络或论文拟合中心误当成其中某条跃迁的精确实测波长。

这是公开研究数据的重绘和流程示范，不是 AI 科研工作站用户的实测值，也不据此推出 CO2 转化率或通用电子密度。不同延迟、脉冲、能量设置及仪器分辨率不得混合解释。

## 来源与许可

原始数据集：Salden, A.; Martini, L. M.; Dilecce, G.; Tosi, P.; Ceppelli, M. (2022), *Data underlying the publication: Time-resolved optical emission spectroscopy in CO2 nanosecond pulsed discharges*, 4TU.ResearchData, version 1, DOI [10.4121/20254665.v1](https://doi.org/10.4121/20254665.v1)。下载日：2026-12-02。4TU.ResearchData 元数据将数据标为 CC BY 4.0，原始存档及数据集 README 随案例保留，并在 `source/README_source.md`、`source/source_record.json` 记录引用和文件摘要。

对应论文：Ceppelli, M.; Salden, T. P. W.; Martini, L. M.; Dilecce, G.; Tosi, P. “Time-resolved optical emission spectroscopy in CO2 nanosecond pulsed discharges.” *Plasma Sources Science and Technology* 30 (2021), 115010. DOI [10.1088/1361-6595/ac2411](https://doi.org/10.1088/1361-6595/ac2411)。论文附录说明三重线拟合权重和仪器 Voigt 响应；正文提及相对辐照度校准，不把它等同于波长校准。数据包还含 `Spectra/*_calib.txt`；随包说明将 `Calibrated` 列定义为光谱仪校准强度（任意单位），未说明为波长标准线或轴残差数据，因此本案例仍没有可用来量化 777 nm 轴偏差的校准记录。TU/e 仓储页将所取论文 PDF 标为 TAVERNE；该文件不随本工作站包重新分发。

许可证边界：4TU 数据集条目标注 CC BY 4.0；论文是独立文献，当前访问的 TU/e 仓储 PDF 条款标识为 TAVERNE。两种许可不互相继承；不把论文 PDF 包含在工作站内。`sources.yaml` 记录核验依据。

原子线参考：NIST ASD（version 5.12）O I lines query。空气中观测波长为 777.194、777.417、777.539 nm。查询链接与核验日期见 `sources.yaml`。NIST 条目未给所选波长的不确定度，因此这里不为其补造误差。

## 本轮分析口径

- 输入保留完整 4TU `.7z` 原始档案、原始下载说明与完整提取目录。分析脚本读取 `source/PSST_Ceppelli_2021_Data/Stark/` 中的 72% 能量、首脉冲 O I 校正光谱及配对拟合表。
- 仅筛取 105 ns 延迟和 776.4–779.2 nm 显示窗口。没有重采样、平滑、背景扣除或套用峰值阈值；图中强度为该窗口内的相对归一化值，只用于比较形状。
- 数据集拟合表在 105 ns 报告中心 777.846 nm、Stark FWHM 0.633 nm。随附 `Stark/README.md` 明确定义 `center` 为拟合三重线中心，`j1`/`j2` 为相对组分强度权重。因此它既不是窗口内实测最大点，也不是某条 NIST 跃迁波长。论文附录说明各精细结构线权重会参与拟合。当前案例未复现完整卷积模型，且未取得该轴校准残差，不能定因窗口最大点与拟合中心的数值差异。
- 最高原始采样点位于 777.697 nm。按相邻样本间线性基线插值，并在峰值两侧合计采样间隔，得到半突出度宽度的采样网格近似上界 `<0.053962 nm`，约为论文报告仪器三重线响应 FWHM `0.29 ± 0.01 nm` 的 18.6%。这是依赖局部线性插值的采样筛查值，不是测得的物理线宽，也不能单独判定噪声或探测器伪影。原文说明形状不符合仪器三重线响应的窄线须人工复核；本案例仅标记待复核，不自动剔除、不平滑、不替换，成因未分类。原始波形及采样 CSV 保持不变。详见 `outputs/raw_sample_audit_105ns.json` 和图中橙色倒三角。
- 论文报告的仪器 O I triplet response FWHM 为 0.29 ± 0.01 nm；三重线整体跨度为 0.345 nm，两个相邻间隔为 0.223 与 0.122 nm。线间距与仪器线宽处于同一量级，单凭此图不声称三条线均被光谱仪分辨。
- 数据集、论文拟合参数、NIST 候选位置之间仍需要独立复核。若实测峰位明显偏离候选，应检查波长轴、空气/真空波长约定、仪器校准、展宽与背景，再作新归属。

## 文件

- `source/PSST_Ceppelli_2021_Data.7z`：4TU 原始 CC BY 4.0 数据档案。
- `source/README_source.md`、`source/source_record.json`：原数据说明与 API 元数据快照。
- `source/PSST_Ceppelli_2021_Data/`：已解压完整数据及各目录格式说明。
- `sources.yaml`：论文、数据、NIST 来源及核验范围。
- `requirements-demo-006.txt`：绘图依赖及传递依赖的精确版本清单。
- `requirements-demo-006-win-cp313-hashed.txt`：Windows x86_64 / CPython 3.13 兼容 wheel 的 SHA-256 安装锁；其他平台须使用对应 wheel 哈希。
- `environment-demo-006.yaml`：环境复现范围、安装与输出一致性记录。
- `data/NIST_OI_777_triplet.csv`：绘图用候选线映射，保留空气波长和跃迁项。
- `scripts/analyze_triplet.py`：筛选、摘要计算、作图和审查输出。
- `../../../04_Toolkit/figure_support.py` 与 `../../../01_Design_System/figure_style_profile_v1.json`：工作站本地样式和面板边缘检查实现；脚本不再加载用户目录下的技能内核。
- `outputs/`：重绘图件和机器可读摘要。
- `outputs/raw_sample_audit_105ns.json`：窗口最高原始采样点的邻点宽度上界及响应宽度对照；不是自动峰检或噪声判定。
- `scripts/model_mapping_screen.py` 与 `outputs/model_mapping_screen_2026-12-03.json`：六种相对强度排列的假设敏感性筛查；不是原作者拟合复现或跃迁映射证据。
- `sources.yaml` 与模型审计记录了原拟合程序来源追查范围：4TU 存档不含代码文件，本轮公开查询未找到可核验的拟合仓库；该结论限定于已查来源，不是对代码从未发布的断言。
- `outputs/oi_777_transition_map.svg` 与 `outputs/oi_777_transition_map.png`：由 NIST ASD O I 条目生成的精细结构能级/发射跃迁图；来源映射及限制见 `evidence_ledger_atomic_transitions.yaml`。只显示数据库支持的跃迁，不推断碰撞激发或粒子布居路径，不把 `j1/j2` 强配到谱线。
- `scripts/build_atomic_transition_map.py`：可移植的 SVG 生成脚本，输出不依赖工作站外部路径；PNG 预览由 Inkscape 导出。本机完成渲染预览，其他平台与编辑器未核验。
- 六维记录见 `07_Quality_Reviews/DEMO-006-review.yaml`。

## 状态

`literature_dataset_analysis_pending_review`：来源和数据许可已核验，分析文件由脚本生成；还需要独立审阅者核对文件映射、线型解释和 NIST 条目。案例可用于验证数据溯源及峰候选工作流，不能替代用户实验的波长/响应标定或物种判定。

## 本机运行方式与依赖

从工作站根目录执行 `python 05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/scripts/analyze_triplet.py`。脚本只从工作站目录读取图形支持模块、样式配置、色板及案例数据，不需要访问个人目录。`requirements-demo-006.txt` 固定绘图依赖及当前 Matplotlib/NumPy/Pillow 传递依赖版本。`requirements-demo-006-win-cp313-hashed.txt` 另为 Windows x86_64 / CPython 3.13 兼容 wheel 记录 SHA-256；使用 `python -m pip install --require-hashes -r 05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/requirements-demo-006-win-cp313-hashed.txt` 可按这些摘要校验安装文件。该锁不适用于其他操作系统或 Python ABI。锁定 wheel 在本机新建 venv 离线安装并通过 `pip check` 后，分析脚本退出码为 0，`outputs/` 目录中 15 个文件（含输出说明）的 SHA-256 均未变化。验证仍局限于同一台 Windows 11 / CPython 3.13.14 主机；第二台机器和其他操作系统尚未复现。PDF 元数据日期固定为 2026-12-02 UTC，SVG ID 使用每种语言独立的固定 salt。面板检查只验证声明的共享左右边缘，容差 1.5 pt；不检查标签碰撞、字号或投稿合规。

## 生成图件

![DEMO-006 中文预览](outputs/figure_zh.png)

- [中英图件和机器可读检查](outputs/README_outputs.md)
- [审查记录](../../../07_Quality_Reviews/DEMO-006-review.yaml)


通用复核步骤见[实验光谱峰归属复核流程](../../../04_Toolkit/PEAK_ASSIGNMENT_WORKFLOW.md)。该流程把原始观测量、拟合参数和候选跃迁分开记录。




## 拟合模型复现边界

论文和作者博士论文支持加权 O I 三重线卷积模型的结构，但数据字段到组分、拟合中心定义与优化设置仍未完全公开。当前不能称为原始拟合的独立复现。具体证据、已知模型参数和未决定义见 [模型复现可行性审计](model_reconstruction_audit.md)。

## 不确定度证据清单

[DEMO-006 O I 777 nm 不确定度证据记录](uncertainty_evidence_record.yaml)将已归档 CSV 的 104 点采样事实、数据集拟合值与论文报告的仪器响应分开登记，并列出缺失的波长轴校准、拟合协方差、重复采集及采集上下文。该记录不是完整不确定度预算；数据集的 `Calibrated` 字段表示任意单位的强度校准，不能据此声明波长轴校准残差。


## 科研技术报告示例

[DEMO-006 技术报告 v1.1](technical_report_v1.md) · [DOCX 可编辑版](technical_report_v1_1.docx) · [PDF 阅读版](technical_report_v1_1.pdf)按工作站报告模板整理公开数据、处理步骤、数值证据和审查边界；这是内部演示稿，待独立审阅，不是用户实验报告。DOCX 由 `scripts/build_technical_report_docx.py` 从 Markdown 主稿生成；Word 导出 PDF 后对两页进行本机版面检查。
