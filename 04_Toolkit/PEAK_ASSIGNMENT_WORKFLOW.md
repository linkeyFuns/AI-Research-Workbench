---
title: 实验光谱峰归属复核流程
version: '1.0'
status: operational_guidance
updated: '2026-12-02'
scope: 通用实验发射光谱、吸收光谱及公开光谱数据的候选谱峰归属；首批示例 OES
source: NIST ASD 与 DEMO-006 数据/论文来源定义；具体学科数据库与测量模型须按任务补充
---

# 实验光谱峰归属复核流程

本流程用于把“观察到的特征”与“候选跃迁/振动转动带”分开记录。输出是有证据的候选归属，是否能定量测量或唯一确认由仪器分辨率、校准不确定度、模型适用性和独立复核共同决定。

## 1. 固定原始证据

- 保留原始文件字节、文件名、下载/采集日期、仪器、采集条件、数据列含义、单位和软件版本；保存 SHA-256。不得覆盖或只保存处理后的数据。
- 写明处理链：波长映射、响应校正、暗场/背景处理、平滑、重采样、基线扣除、归一化、滤波。未做的处理也明确写 `false`。
- 明确波长介质约定（air/vacuum/other）及其来源；明确该轴是仪器原始读数、校准输出还是二次转换。不得自行套用空气-真空转换或常数平移来“对齐”候选线。

## 2. 先审校准，再找线

记录波长标准/校准灯、校准日期、覆盖范围、拟合阶数或映射方法、拟合残差、参考线不确定度及组合后的波长不确定度。校准范围未覆盖候选区间、残差异常、轴定义不清或存在疑似漂移时，标记 `pending`，不得给单线精确归属。

相对辐照度校准只说明响应校正，不能代替波长校准。仪器线展宽或响应函数也要单独记录；未实测时不能把理论光谱线宽当成仪器分辨率。

## 3. 建立候选线/带表

从适用的官方原子、分子或数据库来源查询候选，并保存查询条件、版本、访问日期和原始链接。每个候选至少记：物种/离化态、波长或波数、air/vacuum 标记、观测值/计算值、跃迁项、来源等级、不确定度（来源未提供时记 `not_reported`）。

候选表必须允许“一条观察特征对应多条精细结构线/多个分支”，也允许“一个候选对应多条未分辨成分”。先比较候选线间隔与实际仪器响应，不能因为数据库存在单条跃迁值就声称仪器测到了该条跃迁。

## 4. 分开记录观察量和模型量

- **观察量**：局部最大值、积分面积、半高宽、原始波长样本点等。必须附计算窗口和处理口径；单个最大点不是自动成立的“跃迁中心”。
- **模型量**：拟合中心、线宽、组分权重、振动/转动温度、电子密度等。附模型表达式/来源、仪器响应卷积、拟合窗口、权重、约束、初值、残差和拒绝规则。
- 阅读数据字典，逐个确认 `center`、`peak`、`shift`、`gamma`、`FWHM`、`amplitude` 等字段在该文件中的定义。禁止仅凭字段名猜测。
- 对多重线，保存各分量固定/自由参数、相对线强权重及中心参考定义。拟合中心、质心、最大值和单条跃迁波长不是可互换量。

## 5. 解析能力判定

列出候选组分间隔、校准不确定度、采样间隔、仪器响应 FWHM/线形及谱线本征/环境展宽。若候选间隔未明显超过组合不确定度和响应宽度，采用“候选带/未分辨复合特征”口径；不要凭高采样点数声称高光谱分辨率。

若拟合依赖相对权重、非对称谱形、背景项或卷积，请同时报告未加权/受约束对照模型、残差或适配性证据。只保存拟合参数表而没有模型定义与残差时，归属状态保持 `pending`。

## 6. 决策与科研诚信否决

`confirmed` 需要校准、单位/air-vacuum 约定、候选来源、仪器分辨能力和拟合定义都可追溯，并通过独立核查。证据不齐时选择 `candidate` 或 `pending`。明显矛盾不得靠隐去数据点、移动波长轴或调低检出标准消除。

禁止伪造峰、把模拟/文献谱称为本实验测量、把数据集模型参数冒充原始测量，或隐去不利残差。若矛盾可能改变物种或机理解释，暂停该解释并记录否决原因。

## 推荐记录字段

```yaml
feature_id: OES-peak-001
source_file: raw/spectrum.csv
source_sha256: pending
observed_feature:
  definition: local_maximum
  wavelength_nm: pending
  processing_window_nm: [pending, pending]
  processing: {baseline_subtraction: false, smoothing: false, normalization: false}
axis:
  medium: pending  # air | vacuum | other
  calibration_standard: pending
  calibration_date: pending
  calibration_residual_nm: pending
  combined_wavelength_uncertainty_nm: pending
instrument:
  response_function: pending
  response_fwhm_nm: pending
candidates: []
fit:
  model: pending
  center_semantics: pending
  component_weights: pending
  residual_check: pending
assignment_status: pending  # candidate | confirmed | rejected | pending
reviewer: pending
review_date: pending
unresolved: []
```

## 来源与示例

- [NIST Atomic Spectra Database](https://physics.nist.gov/asd)：原子线查询；按查询页标明的波长约定和误差可用性记录。
- [DEMO-006 O I 三重线案例](../05_Research/plasma_spectroscopy/DEMO-006-CO2-NRP-OES/README.md)：真实公开 OES 数据示例，展示多重线候选、混合拟合中心、响应宽度和未分辨边界。该示例不替代用户仪器的校准。
- 本流程是工作站内部工作方法，不宣称等同于期刊、学校、计量或学科协会的正式标准。
