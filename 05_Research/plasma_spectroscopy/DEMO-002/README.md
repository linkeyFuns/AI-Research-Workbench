---
title: 理论高斯谱线绘图验证
version: '0.1'
status: prototype
updated: '2026-12-01'
scope: 阶段 03 单曲线模板试运行
source: 自行构造的数学模型
---

# 理论高斯谱线绘图验证

阶段 07 的完整模型对比见 [DEMO-002 高斯、洛伦兹和 Voigt 线形](line_shape_comparison/README.md)，包含双语图、模拟数据与验证记录。本页归档单曲线试运行。

本例为无噪声数学模拟，不代表实际物种、谱线或测量。波长取 495–505 nm，间隔 0.1 nm，强度计算为 exp(-0.5 × ((波长 - 500) / 0.8)²)。峰中心 500 nm，标准差 0.8 nm，峰高为 1，空气或真空口径未指定。无背景扣除、归一化、拟合、实验仪器响应或谱线归属。

输入 [theoretical_gaussian.csv](theoretical_gaussian.csv)，历史 v3 结果为 [SVG](output_v3/spectrum.svg)、[PDF](output_v3/spectrum.pdf)、[PNG](output_v3/spectrum.png) 和 [输入记录](output_v3/provenance.txt)。output 和 output_v2 为先前运行结果。环境发现结果见 [environment.json](environment.json)，v3 PDF 碰撞检查见 [collision_report_v3.json](collision_report_v3.json)。

新增的 [output_v4](output_v4/spectrum.png) 使用版式配置的部分颜色和字号进行试验。PDF 碰撞检查 [v4 报告](collision_report_v4.json) 为 0 fail、0 warn，但 [style_guard v4](style_guard_v4.json) 仍为 FAIL，包含 SVG 样式格式及字体声明不匹配；目视检查显示字体相对绘图区偏大。该版本继续作为适配试验，不能视作正式版式通过。v3 保留为此前的原型结果。

当前代码以数据图配色重新生成了 [v5](output_v5/spectrum.png)，[碰撞检查](collision_report_v5.json)为 0 fail、0 warn；[六维审查记录](../../../07_Quality_Reviews/DEMO-002-v5-review.yaml)结论为需修改。v5 未运行 style_guard；其适用范围和数据图配色的兼容性仍待解决。上述结果均为试运行，不是投稿合规证明。

v5 审查中的脚本哈希记录生成当时的版本；脚本此后已增加便携样式，当前脚本不能视作 v5 的同一版本。2026-12-01 用更新后的脚本、复制到临时目录的色板和本模拟 CSV，在本机新建虚拟环境并单独安装 Matplotlib 3.11.1 后试运行成功；这次临时输出未归档为 v5 的复现结果，也未完成投稿样式审查。详情见 [使用说明](../../../02_Templates/figures/SPECTRUM_USAGE.md)。

最新 [v6 图像](output_v6/spectrum.png) 随输出保存了输入、脚本和色板副本；使用这些副本在同一环境重运行得到像素一致的 PNG。[v6 碰撞报告](collision_report_v6.json)为 0 fail、0 warn，[六维审查](../../../07_Quality_Reviews/DEMO-002-v6-review.yaml)仍为需修改，不能作为投稿合规证明。

## 本次检查与限制

- 指定隔离 Python 运行成功，101 行输入中峰值位于 500 nm，峰值为 1。
- 验证重复波长、非有限数值和额外列会被拒绝。SVG 保留文字对象，PDF 可提取坐标标签。
- PDF 碰撞审查为 0 fail、0 warn，PNG 已目视检查。PDF 实测 150 × 85 mm，PNG 为 1771 × 1003 px。模型仅为单个示例，不构成真实实验数据验证。
- 当前版式的 [style_guard 报告](style_guard_v3.json) 为 FAIL，检测到颜色、字体和 SVG 属性不匹配；图形资产库尚未归档。审查结论为需修改，不能作为正式投稿图。
- v2 因自动裁边实测页面宽约 148.743 mm，已修正 v3 的导出设置，保留旧结果以便追溯。
- 目标期刊及其图宽、字号、格式尚未选定。150 mm、300 dpi 为本机初始设置，并非投稿规范。
