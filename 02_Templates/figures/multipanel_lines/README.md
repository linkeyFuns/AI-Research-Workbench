---
title: 多面板共享坐标折线图模板
version: '0.1'
status: prototype
updated: '2026-12-03'
scope: 1–6 组已对齐采样数据的纵向小面板折线图
source: 工作站模板；示例数据取自 DEMO-002 已归档的理论模拟 CSV
---

# 多面板共享坐标折线图模板

将宽表 CSV 的第一列作为 x，后续 1–6 列作为各面板 y。每列一个面板，共享 x 与 y 轴，直接使用 CSV 中的行和数值；不排序、不归一化、不拟合、不插值、不删点。输出 SVG、PDF、PNG、输入副本、脚本副本、色板副本及 `provenance.json`。SVG 导出保留文本对象，便于在矢量编辑器中逐项修改标签；实际软件/版本和具体样例仍须按[GUI 验收流程](../GUI_EDITABILITY_PROTOCOL.md)记录。模板目录中的 `series_palette_6.json` 是工作站建议色板的归档副本，生成时记录摘要。

公开分支脚本生成的一个模拟样例已在 Windows/Inkscape 1.4.4 完成文字编辑、保存、关闭和重开；范围仅限该副本，详见[GUI 往返记录](GUI_ROUNDTRIP_CHECK_v0.1.md)。

## 输入约定

- UTF-8 CSV，首行是唯一、非空的列名；第一列为数值型 x，后续最多六列为数值型系列。
- 所有数据均须为有限数值，不接受缺失值；至少两行，x 必须严格递增。
- 各系列必须按相同行逐行对齐。不同采样网格或不等长数据不能直接放入同一输入文件。
- 单位、坐标含义和数据来源由操作者确认；脚本不会推断这些信息。
- 输出目录必须尚不存在，避免覆盖已有文件。

## 复现示例

从工作站根目录执行。示例输入是数学模拟，不是实验测量：

```powershell
python 02_Templates/figures/multipanel_lines/multipanel_lines.py `
  02_Templates/figures/multipanel_lines/example_profiles.csv `
  --out 02_Templates/figures/multipanel_lines/example_output `
  --titles Gaussian,Lorentzian,Voigt `
  --x-label "Offset from center (nm)" `
  --y-label "Normalized intensity (a.u.)" `
  --source-kind simulation `
  --source-reference "DEMO-002 theoretical line-shape simulation" `
  --source-note "Existing data copied unchanged; no recalculation"
```

宽度 150 mm、每面板高度 38 mm、文字 8 pt 是示例默认值，不是期刊或院校要求。示例图共享 y 范围以便比较；如不同系列量纲不同或需要不同 y 范围，应先重新设计图型及图注，不能悄悄改成独立缩放。

## 科研使用边界

输入来源、处理、单位和科学含义须由研究者核对。`provenance.json` 记录输入、脚本和色板摘要、图标题、共享轴及无数据变换声明；哈希只证明文件字节对应，不证明数据可信或结论正确。示例使用 [DEMO-002 归档的理论模拟曲线数据](../../../05_Research/plasma_spectroscopy/DEMO-002/line_shape_comparison/output_v2/profiles.csv)，不构成实验结果、线型判断或仪器参数建议。

面板标签 A–F、颜色与线型帮助区分系列，但不替代图注。导出尺寸、字号、字体、色彩、打印、跨软件编辑、目标期刊规范、独立科学审阅均待按具体用途核验。默认样式是模板参数，不是正式出版规范。
