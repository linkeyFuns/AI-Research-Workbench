---
title: 分组散点与非对称纵向不确定度模板
version: '0.1'
status: prototype_needs_review
updated: '2026-12-03'
scope: 1–6 组二维观测点，可选非对称 y 方向区间
source: 工作站原创绘图脚本；示例 CSV 为明确标注的人工模拟数据
---

# 分组散点与非对称区间模板

此模板将 CSV 中的 x、y 和可选 `yerr_low` / `yerr_high` 数值直接画为分组散点与竖直区间。点之间不连线。它不对输入排序、拟合、聚合、筛选、归一化或重采样，并在输出目录保留输入 CSV、脚本、色板副本和 `provenance.json`。

## 输入约定

- UTF-8 CSV 至少包含 `series,x,y` 三列；可选列 `yerr_low,yerr_high` 必须成对出现。
- 每行是一条观测。系列名不可为空；x、y 必须是有限数值。每个系列最多六组，且输入至少一行。
- 区间列是 y 方向的**非负误差幅值**，不是上下端点。两列表示点值下方和上方的幅值；无区间的行可同时留空，但同一系列不能混合有/无区间行。
- 如果填入任一 y 区间，命令必须同时提供 `--uncertainty-meaning` 与 `--uncertainty-reference`。例如填写 SD、SEM、CI 或其他定义，并指向数据字典、计算记录或来源。脚本不推断这些统计含义，也不换算置信水平。
- 单位、坐标含义、来源和数据是否可发表由研究者核对。缺少轴定义时脚本会使用显式待补标签。
- 输出目录必须尚不存在，以免覆盖已有结果。默认宽 120 mm、高 82 mm、字号 8 pt 仅是模板预览参数，不是期刊要求。

## 示例运行

从工作站根目录运行。示例数据为人工构造的示意值，不是实验测量、统计结果或材料参数：

```powershell
python 02_Templates/figures/scatter_uncertainty/scatter_uncertainty.py `
  02_Templates/figures/scatter_uncertainty/example_observations.csv `
  --out 02_Templates/figures/scatter_uncertainty/example_output_run `
  --title "Synthetic observations (illustration only)" `
  --x-label "Control value (arbitrary)" `
  --y-label "Response (arbitrary)" `
  --uncertainty-meaning "synthetic asymmetric interval; no probability interpretation" `
  --uncertainty-reference "values invented for this software demonstration" `
  --source-kind simulation `
  --source-reference "workbench template illustration" `
  --source-note "All values are synthetic placeholders"
```

脚本输出 SVG、PDF、300 dpi PNG、输入副本、脚本副本、色板副本和机器可读来源摘要。`--out` 指定的目录必须尚不存在；工作站内置演示结果位于 `example_output/`。

## 科研诚信与质量边界

哈希和运行摘要用于追踪文件字节与绘图参数，不证明源数据有效或结论正确。若误差幅值的定义、样本量或计算来源未知，不得仅凭图形外观称为标准差、标准误或置信区间。不得删除不利点以改善趋势；应先对照原始记录，并在数据和图注中透明说明任何经批准的排除理由。具体投稿规范、目标软件编辑、打印、跨平台复现和独立学科审阅待按用途核验。
