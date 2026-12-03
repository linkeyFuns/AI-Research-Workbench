---
title: 明确单元边界二维色彩图模板
version: '0.1'
status: prototype_needs_review
updated: '2026-12-03'
scope: 由明示 x/y 单元边界和单一数值构成的完整矩形网格色彩图
source: 工作站原创脚本；随附数据为人工模拟网格
---

# 明确单元边界二维色彩图

此模板适用于每个矩形单元都有明示边界和一个有限数值的网格。它直接用输入边界和颜色值绘制矩形，不从中心点推算边界，不进行插值、平滑、汇总、排序或裁剪。脚本要求所有 x 区间与 y 区间组合齐全；稀疏网格和缺失单元会被拒绝，不会被静默补值。

## CSV 约定

至少包含唯一列名 `x_left,x_right,y_bottom,y_top,value`。区间边界表示单元的实际边缘，不是中心坐标。边界均须有限且递增；同一坐标轴区间不得重叠，组合网格须完整且无重复单元。间隔不相等时仍按输入边界绘制，空白间隔会保留。

## 颜色映射与科学口径

- 运行时必须显式指定 `--color-min` 和 `--color-max`。两者应包住全部输入值；超出时脚本报错，不截断或饱和显示。
- `--color-label`、`--x-label`、`--y-label` 为必填字段。颜色范围、色图名称和线性归一化由运行参数固定并写入 `provenance.json`。
- 示例色图为人工模拟占位值，仅示范单元显示，不代表任何材料或等离子体测量。若使用真实数据，研究者须核对边界定义、测量量、单位、缺失单元和允许的颜色范围。
- 默认色图 `viridis`、画布宽高和字号均为工作站原型值，不是期刊、学校或学院的正式规定。`--aspect equal` 只在 x/y 几何比例有明确意义时使用。

## 运行示例

从工作站根目录执行。输入示例是人工合成的 2×3 网格：

```powershell
python 02_Templates/figures/cell_map/cell_map.py `
  02_Templates/figures/cell_map/example_cells.csv `
  --out 02_Templates/figures/cell_map/example_output_run `
  --x-label "x coordinate (arbitrary)" `
  --y-label "y coordinate (arbitrary)" `
  --color-label "Synthetic value (arbitrary)" `
  --color-min 0 `
  --color-max 8 `
  --source-kind simulation `
  --source-reference "values invented for this template demonstration" `
  --source-note "Synthetic rectangular cells; no physical interpretation"
```

输出 SVG、PDF、300 dpi PNG、原始 CSV 副本、脚本副本与 JSON 来源摘要。输出目录必须尚不存在。

## 审查边界

哈希用于确认文件字节对应，不证明输入数据可信。真实项目中需说明每格代表面积平均、点测量、模型值或其他量；图型不会自行赋予统计或物理意义。目标编辑器修改/保存/重开、打印、跨软件、跨平台、目标投稿和独立学科审阅仍须按用途核验。
