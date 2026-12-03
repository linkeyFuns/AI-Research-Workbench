---
title: 光谱峰与参考线候选对照
version: '0.1'
status: prototype
updated: '2026-12-02'
scope: 空气波长的距离窗口候选筛选；不执行谱线归属
source: 工作站 NIST ASD 摘录与模拟数据案例
---

# 光谱峰与参考线候选对照

输入峰位 CSV 必须含唯一的 `peak_id` 和正的有限数值 `wavelength_nm`。参考表必须含 `species` 和指定的 `observed_air_nm` 或 `ritz_air_nm`。空参考波长会跳过并计数；空物种、重复峰 ID、无效数值及未知介质会拒绝执行。现仅支持空气波长，程序不会转换空气与真空波长，用户必须先核验两个输入使用同一口径。

在工作站根目录使用 Python 3 运行：

```powershell
python -X utf8 04_Toolkit/candidate_lines.py --peaks 05_Research/plasma_spectroscopy/DEMO-001/simulated_peaks.csv --references 05_Research/plasma_spectroscopy/DEMO-001/nist_ar_i_selected.csv --medium air --reference-kind observed --window-nm 0.02 --output 05_Research/plasma_spectroscopy/DEMO-001/candidate_demo_v1
```

示例峰位是人为构造的数值，并非实验；0.02 nm 仅用于展示，非建议阈值或仪器不确定度。输出目录必须不存在。每个峰输出窗口内全部候选，按绝对波长差排列；没有候选时记录 `no_candidate`。`peak_minus_reference_nm` 为峰波长减参考波长。程序不会选择唯一谱线、推断离子态或进行波长校正。

输出保留输入 CSV、脚本快照与 SHA-256、所用波长口径及窗口。输入实际是否属于空气波长、数据来源是否可靠不能由程序自动判定。使用实测数据时，应依据标定误差、分辨率、峰拟合与不确定度合理选择窗口，同时查完整数据库中的其他物种及重叠线。候选结果不等于确认归属；四条 NIST 摘录也不是完整参考表。查询与限制见 [案例说明](../05_Research/plasma_spectroscopy/DEMO-001/README.md)。
