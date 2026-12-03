---
title: DEMO-002 三种理论谱线形状对比
version: '1.0'
status: internal_demo
updated: '2026-12-01'
scope: 阶段 07 数学模型验证，可作低温等离子体光谱教学示例
source: 自行构造的数学模拟；Voigt 定义取自 SciPy 官方文档
---

# 高斯、洛伦兹和 Voigt 线形对比

三条理论曲线的中心偏移为 0 nm，峰值归一化到 1，半高全宽统一为 1 nm。横轴是相对中心的数学偏移量，没有设定真实波长、空气或真空介质、物种、仪器分辨率或拟合参数。采样范围为 −4 至 +4 nm，步长 0.005 nm，共 1601 个采样点。

| 模型 | 参数 | 偏移绝对值 2 nm 处的归一化强度 |
| --- | --- | --- |
| 高斯 | 标准差 σ = 0.4246609001 nm | 0.0000152588 |
| 洛伦兹 | 半高半宽 γ = 0.5 nm | 0.0588235294 |
| Voigt | σ = γ = 0.2776901760 nm | 0.0306048521 |

Voigt 曲线按高斯分布与柯西分布的卷积计算。本例为直观比较选取 σ/γ = 1，并数值求解 σ 与 γ 的共同尺度，使归一化曲线在偏移 0.5 nm 处达到半峰值。参数比可随研究问题变化。定义与参数口径于 2026-12-01 核验。[SciPy `voigt_profile` 官方文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.voigt_profile.html)

## 发布文件

| 语言 | 可编辑矢量 | 矢量预览 | 300 dpi 预览 |
| --- | --- | --- | --- |
| 中文 | [SVG](output_v2/line_profiles_zh.svg) | [PDF](output_v2/line_profiles_zh.pdf) | [PNG](output_v2/line_profiles_zh.png) |
| 英文 | [SVG](output_v2/line_profiles_en.svg) | [PDF](output_v2/line_profiles_en.pdf) | [PNG](output_v2/line_profiles_en.png) |

[完整模拟 CSV](output_v2/profiles.csv)｜[生成参数与来源哈希](output_v2/provenance.json)｜[验证结果](output_v2/verification.json)｜[六维质量审查](../../../../07_Quality_Reviews/DEMO-002-line-shapes-v1-review.yaml)

## 图注

**中文**　理论高斯、洛伦兹和 Voigt 线形。各模型峰值归一化为 1，半高全宽为 1 nm。a 为线性强度坐标，b 为对数强度坐标，显示下限为 10⁻⁵。曲线为数学模拟。

**English**　Theoretical Gaussian, Lorentzian, and Voigt line profiles with unit peak intensity and a full width at half maximum of 1 nm. Panels a and b use linear and logarithmic intensity scales, respectively. The display floor in b is 10⁻⁵. All curves are mathematical simulations.

## 复现

在本目录运行下列 PowerShell 命令。样式和面板对齐审计默认使用工作站包内的固定副本，无需用户目录下的 `.workbuddy/skills`。输出目录 `replay` 必须尚不存在。

```powershell
$py = 'python'
& $py plot_profiles.py --out replay
```

目标系统缺少案例默认字体时，可仅对本次运行替换字体；实际字体会写入 `provenance.json`，不会改动 `data_style.json`。例如 Linux 可在确认本机存在该字体后使用：

```bash
python3 plot_profiles.py --out replay_linux --font-zh "DejaVu Sans" --font-en "DejaVu Sans"
```

脚本与[数据图色板](data_style.json)一并保存。使用 Python 3.13.14、NumPy 2.5.3、SciPy 1.18.1 和 Matplotlib 3.11.1 验证。默认中文使用 Microsoft YaHei，英文使用 Arial；`--font-zh` 和 `--font-en` 可覆盖单次运行字体。150 × 67 mm 和 300 dpi 是本例的导出设置。其他系统字体、指定矢量编辑软件、数据图完整样式审查与具体投稿要求待验证。`output_v1` 保留初版及碰撞检查供追溯，交付版本为 `output_v2`。包内辅助脚本来源与摘要见 [`04_Toolkit/vendor/README.md`](../../../../04_Toolkit/vendor/README.md)。
