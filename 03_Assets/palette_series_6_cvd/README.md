---
title: 六色系列色板色觉差异模型预览
version: '0.1'
status: prototype_reviewed_locally
updated: '2026-12-03'
scope: 对工作站六色离散类别色板生成模型辅助预览；不用于临床或无障碍合规结论
source: Machado et al. (2009) 及 Colorspacious 官方文档说明的 sRGB1+CVD 模型定义；矩阵数值来自公开补充表
---

# 六色系列色板色觉差异模型预览

本目录对[六色原色板](../../01_Design_System/series_palette_6.json)生成原色、protanomaly、deuteranomaly、tritanomaly 四列对照。原色板值和线型/标记没有修改。

- [PNG 对照预览](preview_cvd.png)
- [生成脚本](render_cvd_preview.py)：Python 3、NumPy、Matplotlib；采用相对路径，不绑定本机解释器。
- [矩阵来源与参数](cvd_matrices_severity_100.json)
- [生成记录、颜色值和 SHA-256](cvd_simulation.json)

## 方法与来源

使用 Machado、Oliveira 与 Fernandes (2009) 的生理模型所提供的 3×3 变换矩阵，矩阵取 severity=100。将输入 sRGB 颜色转换到线性光 sRGB，按矩阵正向变换，裁剪线性通道至 [0,1] 后转回显示用 sRGB。此计算方向与 [colorspace `simulate_cvd` 文档](https://colorspace.r-forge.r-project.org/reference/simulate_cvd.html)说明的 `linear=TRUE` 实现一致。公开的 [Colorspacious 参考文档](https://colorspacious.readthedocs.io/en/latest/reference.html)说明模型类型、severity 范围和补充矩阵来源；severity=100 表示模型中的完全二色视觉。结果是模型近似，不代表个体体验。矩阵值由 [colorspace 的公开转换表](https://colorspace.r-forge.r-project.org/reference/cvd.html)逐项转录，文件保留了转录内容。

论文：Machado, G. M., Oliveira, M. M., & Fernandes, L. A. (2009). A Physiologically-Based Model for Simulation of Color Vision Deficiency. *IEEE Transactions on Visualization and Computer Graphics*, 15(6), 1291–1298. [DOI: 10.1109/TVCG.2009.113](https://doi.org/10.1109/TVCG.2009.113).

## 结果解释和限制

- 这是模型辅助的图形设计预览，不代表任何真实个体的视觉经验，不作诊断或无障碍合规认证。
- 色觉类型的模拟输出仅用来发现可能的类别混淆；用户仍应搭配线型、标记、直接标注等非颜色线索。本色板将线型与标记保留为冗余通道。
- Colorspacious 文档指出 tritanomaly 类型的详细效果及发生率并不确定，severity=100 也不应过度解释。本图仍单独标出这一模型列以便设计检查。
- 显示器、背景、线宽、图像缩放、印刷和编辑软件可能改变最终效果；这张图不能替代打印打样或在目标软件中的复核。
- 未据模拟结果修改原色。目标期刊/机构规范、独立视觉审阅与打印验证仍待完成。

## 复现

在工作站根目录运行：

```powershell
python -X utf8 03_Assets/palette_series_6_cvd/render_cvd_preview.py
```

或在安装 NumPy 与 Matplotlib 的 Python 3 环境运行。审查摘要映射见 `../../04_Toolkit/evidence_hashes.yaml`。

