---
title: DEMO-006 加权三重线模型复现可行性审计
version: '0.3'
updated: '2026-12-03'
status: pending_model_mapping
scope: 判断公开论文、博士论文与数据包是否足以重建原始 O I 777 nm Stark 拟合
source: Ceppelli et al. 2021 article; Ceppelli 2022 University of Trento doctoral thesis; 4TU dataset README
---

# DEMO-006 加权三重线模型复现可行性审计

## 结论

公开论文与作者博士论文已足以还原**模型结构**：把 O I 三条精细结构分量分别以 Lorentzian Stark 线形和仪器 Voigt 响应卷积，再按相对强度加权求和；论文还给出仪器 Voigt 的 Gaussian 与 Lorentzian 参数。数据包同时保存 `gamma`、`j1`、`j2`、`center`、`amplitude` 和 `offset`。

但现有公开说明仍不足以声称复现了原始拟合程序。数据字典没有说明 `j1/j2` 各指向哪条跃迁、三分量中哪一个作为归一化参考；`center` 是三重线的何种中心/坐标约定也未说明；公开材料没有给出拟合区间、损失函数与采样权重、参数约束及边界、背景项、初值或完整实现。故本案例保持 `needs_revision`，不以自行选择的约定替代原始方法。

## 已有来源支持的模型事实

- 期刊论文 Appendix A 将孤立线形描述为仪器函数与 Stark broadening 的卷积；O I 各分量的相对强度作为拟合参数，固定细结构强度比仅用于 normal/unweighted 对照。仪器函数为 Voigt：Gaussian 标准差 `σ = 85.7 ± 0.5 pm`、Lorentzian 半高半宽 `γ = 71.4 ± 0.6 pm`，总 FWHM `0.29 ± 0.01 nm`。
- 作者博士论文第 4 章 §4.5.1 另述每个 O I 三重线分量使用 Lorentzian（natural）与 Voigt（instrumental）卷积拟合，并让各分量相对强度作为拟合参数；对测量的孤立原子线，则将已知仪器函数与 Lorentzian Stark 线形卷积，通过变化 Lorentzian 宽度匹配实测谱。
- 4TU 数据集 `Stark/README.md` 将 `gamma` 定义为 Lorentzian gamma、`Stark` 定义为 Stark FWHM、`j1/j2` 定义为相对三重线强度权重，并定义 `center` 为三重线拟合中心波长。105 ns 源表记录 `gamma = 0.3166216593 nm` 与 `Stark = 0.6332433186 nm`，满足 `Stark = 2 × gamma`。

## 待原始拟合定义或来源方确认

1. 三个组分的归一化方式及 `j1`、`j2` 与 O I 777.194/777.417/777.539 nm 组分的具体映射。
2. `center` 的数学定义：参考分量位置、未加权/加权中心，或共同平移参数；以及数据库空气波长如何进入拟合坐标。
3. 拟合的实际输入列/强度缩放，以及背景 `offset` 和 `amplitude` 的函数定义。
4. 实际拟合区间、目标函数/采样权重、初始值、参数上下界、优化器/停止准则与仪器参数固定或可调策略。
5. 105 ns 例行异常的原始采集、波长轴处理与质量筛选上下文。

## 可做与不可做

可基于公开参数编写一份**明确标为独立重建**的三重线 Voigt-convolution 拟合，枚举 `j1/j2` 映射及中心约定并报告灵敏度/残差；这只能说明假设模型在现有采样数据上的表现，不能称为源作者原拟合复现或独立验证其电子密度结果。取得来源方确认映射和拟合设置前，禁止把某个排列当成已证实模型、用拟合中心代替单条跃迁波长，或据此覆盖原始表值。

## 原拟合程序的公开来源追查（2026-12-03）

检查了 4TU 数据集关联的 TU/e 官方研究门户条目和本包保留的完整数据存档。门户将数据描述为四类数据文件夹，包含 O/C 时间分辨线形、Stark 拟合参数及计算电子密度，并说明相邻 README 解释文件格式；没有列出独立的拟合软件仓库。归档解压后的可见交付文件共 40 个：35 个 `.txt` 和 5 个 `.md`，没有 `.py`、`.m`、`.ipynb` 或可执行代码文件。针对论文标题、特有原始拟合文件名及作者/领域关键词进行公开代码搜索，未找到可验证的原拟合仓库。

这只是对该版本存档、官方门户元数据和本次检索范围的核查，不能证明作者从未发布过其他代码，也不能取代向作者核实。核查依据和范围记录于 `sources.yaml` 的 `code_discovery_audit`。当前尚无可供独立运行的源拟合实现。

## 探索性数值敏感性筛查（非原模型复现）

为检查现有数据是否足以反推出 `j1/j2`，另运行脚本 `scripts/model_mapping_screen.py`。它使用 105 ns 原始谱、776.4–779.2 nm 窗口，枚举 6 种相对强度权重排列，并在原始样本全部保留及距窗口最大样本 0.01、0.04、0.08 nm 三种敏感性筛查中分别拟合。采用三分量 Voigt 表达、公开仪器参数、常数基线、非加权最小二乘；拟合约定和边界完整列于脚本，机器结果见 `outputs/model_mapping_screen_2026-12-03.json`。运行环境为 Python 3.13.14、NumPy 2.5.3、SciPy 1.18.1。

结果不支持唯一映射：全数据时最优排列为 `[0,1,2]`；0.04 nm 与 0.08 nm 筛查时最优排列分别变为 `[0,2,1]` 与 `[1,2,0]`，各排列的 RMSE 几乎并列。拟合 Stark HWHM 也从全数据约 `0 nm`、0.01 nm 筛查约 `0.0057 nm` 变为较宽筛查约 `0.286–0.297 nm`。可见结论高度依赖局部样本和所设模型，残差解释力有限；筛查不说明原作者使用该模型实现，不识别异常样本成因，也不授权删除样本。**不得据此选择或宣称 `j1/j2` 的真实跃迁映射。**原始数据与拟合表未改动。

## 来源和权限

- 期刊论文：Ceppelli et al. (2021), *Plasma Sources Science and Technology* 30, 115010, DOI [10.1088/1361-6595/ac2411](https://doi.org/10.1088/1361-6595/ac2411)，Appendix A。
- 作者博士论文：Matteo Ceppelli (2022), *Time-resolved optical diagnostics for plasma dissociation of CO2*, University of Trento repository, DOI [10.15168/11572_336722](https://hdl.handle.net/11572/336722)，第 4 章 §4.5.1。仓储页面标注 all rights reserved；只记录书目信息和方法摘要，未将论文 PDF 复制进工作站或交付包。
- 数据字典：本包 `source/PSST_Ceppelli_2021_Data/Stark/README.md`，来源数据 DOI [10.4121/20254665.v1](https://doi.org/10.4121/20254665.v1)。
