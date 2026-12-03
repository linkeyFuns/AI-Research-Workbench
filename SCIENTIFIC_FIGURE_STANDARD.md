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
