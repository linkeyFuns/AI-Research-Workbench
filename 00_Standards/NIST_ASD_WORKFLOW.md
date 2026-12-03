---
title: NIST 原子谱线数据查询与记录
version: '1.0'
status: active
updated: '2026-12-01'
scope: 原子与原子离子谱线候选查询
sources:
  - https://www.nist.gov/pml/atomic-spectra-database
  - https://physics.nist.gov/PhysRefData/ASD/Html/lineshelp.html
verified_date: '2026-12-01'
---

# NIST 原子谱线数据查询与记录

NIST ASD 提供原子和原子离子能级、谱线和部分跃迁数据。该资源属于科学参考数据，谱线匹配还须结合仪器校准、分辨率及实际实验条件。分子谱线、未收录的物种或跃迁须寻找其他可信来源。

1. 保存数据库版本、查询日期和入口，记录物种与电离态、查询区间及单位。
2. 明确输出波长使用空气还是真空口径，保存检索设置。NIST 帮助文档说明可以在高级设置选择口径，并说明默认口径与转换边界。
3. 记录候选波长、能级、跃迁概率、参考文献和数据库给出的不确定度，保留完整查询结果或可重现的参数。
4. 将波长标定和仪器分辨率纳入匹配，检查重叠线、背景及其他可能物种。单条峰位匹配只能支持候选归属，证据不足时保留多个候选。
5. 数据库相对强度不能直接替代特定实验中的定量强度。记录实验条件和额外依据，按 [质量审查](../QUALITY_CONTROL.md) 留存未解决事项。

```yaml
line_search:
  database_version: null
  accessed: null
  species_and_ionization: null
  range: null
  unit: null
  wavelength_medium: null
  query_settings: null
  result_file: null
  calibration_and_resolution: null
  candidates: []
  attribution_status: pending
```
