---
title: 科研资产管理
version: '1.1'
status: active
updated: '2026-12-02'
scope: 数据、源文件、模板、图形、文献素材和交付物
source: 科研素材工作站计划与项目总指令 v1.0
---

# 科研资产管理

## 目录与命名

项目目录相对于工作站根目录使用，适配 Windows 与 Linux。推荐 `05_Research/<project>/<asset-id>/` 下设 `raw/`、`processed/`、`source/`、`exports/`、`review/`。原始数据保留原始文件名和只读副本，处理输出另存，不覆盖。按项目实际权限落实只读和备份，文本规定本身不构成权限保护。

推荐交付文件名 `PROJECT_TYPE_TOPIC_vMAJOR.MINOR.ext`，使用字母、数字、下划线和连字符。重大科学内容变化升主版本，小修改升次版本。旧版本及来源关系保留，具体增量另记。涉及多人协作或并发时每个任务使用独立版本路径，核对后再登记，避免同名覆盖。

## 元数据模板

每个资产旁保存一个 YAML 记录，路径均相对于该资产目录。字段可按资产类型扩展。

```yaml
asset:
  id: null
  title: null
  version: '1.0'
  status: draft
  project: null
  type: null
  origin: null  # experiment, public_data, simulation, literature, original, ai_concept
  source_reference: null
  raw_files: []
  processing_steps: []
  source_files: []
  output_files: []
  units_and_calibration: null
  license_and_permission: unverified
  target_standard: null
  review_record: null
  owner: null
  created: null
  modified: null
  limitations: []
```

工作站可复用素材还应登记稳定资产 ID、版本、适用范围、文件链接、来源/许可状态、可编辑源、QA 证据和复用边界，并加入[素材目录](03_Assets/ASSET_CATALOG.md)。目录中的 `prototype`、`local-profile`、`case-example` 等状态不等于官方认可或投稿通过；待核验项在闭合前必须保持标注。

## 归档与复用

记录素材作者、文献 DOI 或 URL、具体图号、改绘方式、许可与授权状态。版权未明时标记待核验，正式复用前解决。计算结果记录原始输入、软件版本、脚本、参数、随机种子及处理步骤。保密数据根据其实际限制存储，外部服务上传前核对授权。Zotero 保留文献管理，资产记录引用可追踪条目。

交付时按适用性包含成品、可编辑源、数据与代码、图表说明、来源、规范版本及[审查记录](QUALITY_CONTROL.md)。缺失项注明原因和影响。阶段记录放在[建设总计划](MASTER_PLAN.md)，规范来源放在[规范索引](STANDARDS_INDEX.md)。
