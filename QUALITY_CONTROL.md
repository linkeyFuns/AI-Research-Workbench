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
