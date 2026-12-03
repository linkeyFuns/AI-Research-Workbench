---
title: 批量光谱绘图原型
version: '0.4'
status: prototype
updated: '2026-12-01'
scope: 使用单曲线模板顺序处理多个独立 CSV
source: 工作站单曲线绘图原型
---

# 批量光谱绘图原型

在工作站根目录，使用安装 Matplotlib 的 Python 运行：

```text
python 04_Toolkit/batch_spectrum.py --manifest 05_Research/plasma_spectroscopy/DEMO-002/batch_example.json --out ./batch-output
```

输出目录必须不存在。JSON `jobs` 是非空数组，每项须有唯一 `id`、`input`、`wavelength_unit`、`medium`、`intensity_label` 和 `source_kind`；样例见 [模拟任务清单](../05_Research/plasma_spectroscopy/DEMO-002/batch_example.json)。相对输入路径以清单文件所在目录为基准。`id` 只允许英文字母、数字、下划线和连字符，且不区分大小写重复；`medium` 为 `air`、`vacuum` 或 `unspecified`，`source_kind` 为 `experiment`、`simulation` 或 `public`。

先检查清单结构与编号，再创建新目录。各任务调用现有单曲线脚本；成功结果位于各自编号目录，包含输入、脚本、色板和来源记录。输出根目录保存清单、批处理脚本副本及其 SHA-256；该脚本副本用于追溯，独立运行仍需相应工作站目录结构。`batch_report.json` 在各任务启动及结束时更新，记录 `pending`、`running`、`success` 或 `failed`、退出码和错误信息；批次正常结束时 `state` 为 `completed`。成功不等于通过科学、视觉或投稿审查。

单项失败不阻断后续任务；全成功退出码为 0，至少一项失败为 1，清单或目录错误为 2。中断时报告可能停留在 `running`，该任务结果须人工核对，不能当作成功或失败；发生系统或磁盘故障时即使有检查点也不能保证最后状态已写入。保留原目录并另选新目录重跑，不覆盖旧结果。

本版本使用单图工具内置样式和默认数据色板，不支持批量传入独立 profile 或外部样式内核。输入数据仍需按 [资产管理](../ASSET_MANAGEMENT.md) 保存原件；所有图形仍须按 [质量审查](../QUALITY_CONTROL.md) 检查。样例是数学模拟，不构成实验数据或真实谱线。

## 逐任务尺寸与字号

每个任务可选填数值字段 `width_mm`、`height_mm` 和 `text_size_pt`。尺寸及字号须为正的有限数值。缺省宽、高分别为 150 mm 和 85 mm，缺省字号沿用已有样式。显式字号统一应用于坐标文字和刻度，输出 `provenance.txt` 保存实际尺寸与选择的字号。示例字段为：

```json
{"width_mm": 85, "height_mm": 60, "text_size_pt": 8}
```

85 mm 和 8 pt 可作为 PST 或 PSST 作者指南中的典型宽度与图中文字目标试运行。60 mm 高度是示例设置。图像裁切、字号实际呈现、字体、目标文章类型和投稿阶段仍需复核，输出成功不代表期刊合规。按 [PST](../00_Standards/journals/PST.yaml) 或 [PSST](../00_Standards/journals/PSST.yaml) 当前官方来源检查适用性。历史批次继续以自身归档的脚本和记录为准。

## 选择期刊典型宽度

任务可填写 `journal` 为 `PST` 或 `PSST`，同时填写 `column` 为 `single` 或 `double`。程序读取对应档案中已记录的典型宽度，分别为 85 mm 和 150 mm。期刊任务不可同时填写 `width_mm`，如需自定义宽度可使用前述尺寸字段。`height_mm` 和 `text_size_pt` 按任务自行填写或使用原有默认值。

```json
{"journal": "PST", "column": "single", "height_mm": 60, "text_size_pt": 8}
```

需要 PyYAML 读取期刊档案。批次目录 `journal_sources/` 保存实际读取的 YAML 原件，`batch_report.json` 保存其 SHA-256、官方链接、核验日期及每项选用的宽度。[模拟示例](../05_Research/plasma_spectroscopy/DEMO-002/batch_journal_demo_v1/README.md)同时运行 PST 单栏与 PSST 双栏。程序只切换宽度，不会自动核验现行官网、完整稿件规范或期刊投稿合规。
