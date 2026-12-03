---
title: 质量检查统一入口
version: '1.4'
status: prototype
updated: '2026-12-03'
scope: 审查记录结构与显式映射证据摘要
source: 工作站已有审查记录汇总与证据摘要核验工具
---

# 质量检查统一入口

在工作站根目录使用 Python 环境运行。先安装本工具组的依赖：

```powershell
python -m pip install -r 04_Toolkit/requirements-quality-check.txt
```

再执行质量检查：

```powershell
python -X utf8 04_Toolkit/quality_check.py
```

程序依次运行[审查记录汇总](REVIEW_INVENTORY.md)和[证据摘要核验](EVIDENCE_HASH_VERIFICATION.md)，将各自的完整结果放入同一份 JSON。审查汇总还检查科学正确性与科研诚信不能标记为不适用，且其他不适用维度需写明理由。`passed` 表示对应自动检查无异常，`findings` 表示该检查报告了问题，`error` 表示检查无法正常运行。即使一项失败也继续运行另一项。

`summary` 同时给出审查记录的整体结论计数与没有映射摘要检查的记录清单。摘要检查失败或无法运行时，未映射清单为 `null`，表示覆盖范围无法确认。计数反映记录本身的结论，不自动修改或批准这些结论。

退出码 0 表示两项检查无异常，1 表示至少一项报告问题，2 表示至少一项无法正常运行。`--root` 可指定解压后的工作站目录。摘要检查只覆盖映射清单中的文件，记录状态可能仍为 `needs_revision`。科学内容、来源真实性、授权及投稿适配仍须按照 [质量审查](../QUALITY_CONTROL.md) 复核。

## 审查状态盘点

要查看每份审查记录的六维状态和未决项数量，可另行运行：

```powershell
python -X utf8 04_Toolkit/summarize_quality_reviews.py --root .
```

该工具只读统计 `07_Quality_Reviews/*.yaml` 并生成日期化 Markdown 汇总，不改写审查记录、不验证引用证据，也不提升或降低任何资产的审查结论。使用 `--as-of YYYY-MM-DD` 可指定汇总日期；使用 `--output path` 可指定输出文件。
