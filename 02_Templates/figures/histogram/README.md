---
title: 分组原始计数直方图模板
version: '0.1'
status: prototype_needs_review
updated: '2026-12-03'
scope: 1–6 组一维观测值；使用相同、明示且等宽的区间输出原始计数
source: 工作站原创 Python 模板；随附数值为人工模拟数据
---

# 分组原始计数直方图

模板接收每条观测的一维数值和离散组名，以同一组明示分箱边界统计每个组的原始条数。它输出 SVG、PDF、300 dpi PNG、逐箱计数 CSV、输入副本、脚本副本、色板副本和 `provenance.json`。

## 输入和计数约定

- 输入为 UTF-8 CSV，必须包含 `series,value`。一行表示一条观测；值必须为有限数值，组名不可为空。最多支持 6 组。
- `--bin-edges` 必须由使用者显式提供，至少 2 个有限数值，严格递增且等间隔。所有组共享完全相同的边界。选择分箱宽度会影响显示结果，应在方法或图注中报告，不将它说成数据本身唯一确定的分组。
- 区间按左闭右开 `[left,right)` 计数，最右端区间额外包含最终边界；边界值不丢失、不重复。
- 边界必须覆盖所有输入观测；超界值导致报错，不会被静默剔除。相等宽度要求避免不同箱宽下原始计数图造成视觉面积误读。
- 纵轴为每箱原始计数；脚本不输出概率、频率、密度或累计分布，不拟合、不平滑、不重采样、不变换或过滤观测。缺箱会显示为零计数。
- 合成演示样本不是实验值。样本量、数据来源、单位和分箱依据由研究者解释；不因直方图自动推断正态性、显著性或总体分布。

## 运行示例

从工作站根目录运行：

```powershell
python 02_Templates/figures/histogram/histogram.py `
  02_Templates/figures/histogram/example_observations.csv `
  --out 02_Templates/figures/histogram/example_output_run `
  --bin-edges "0,1,2,3,4,5" `
  --value-label "Synthetic response (arbitrary units)" `
  --title "Synthetic grouped observations (illustration only)" `
  --source-kind simulation `
  --source-reference "values invented for this template demonstration" `
  --source-note "Synthetic values only; no physical interpretation"
```

输出目录必须尚不存在，避免覆盖既有结果。默认画布 120 × 82 mm、字号 8 pt 仅为模板演示参数，不是任何期刊规定。`histogram.py` 与运行使用的色板随输出复制；除 Matplotlib 与其所需运行环境外，不依赖个人目录。运行目录中的来源路径和 SHA-256 只用于追溯，不证明数据有效。

## 当前验收边界

本机脚本测试覆盖 CSV 保序、有限值、等宽分箱、边界约定和全范围校验；人工模拟示例的计数会与输入行数逐组守恒。目标编辑器、第二设备、其他操作系统、目标投稿规格、打印及独立统计/学科审阅仍待核验。使用真实数据前须按研究设计选择并说明分箱方案，严禁为了形成预期形状而选择或排除观测。
