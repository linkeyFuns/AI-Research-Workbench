# DEMO-006 输出说明

- `figure_zh.*`、`figure_en.*`：中文/英文 PNG、PDF、SVG。
- `selected_profile_105ns.csv`：选定显示窗口内原始强度，不做基线扣除或平滑。
- `analysis_summary.json`：筛选窗口、实测最大位置、源拟合字段与解释边界。
- `raw_sample_audit_105ns.json`：777.697 nm 原始最高样本的邻点宽度上界审计；标记待复核，不自动判定噪声或删点。
- `panel_tasks.md`、`geometry_checks.json`、`alignment_render_*.json/.svg`：图稿任务说明、尺寸和面板对齐证据。
- `../../../../04_Toolkit/figure_support.py`：工作站本地绘图样式和共享面板边缘检查实现；对齐报告仅检查左右边缘，不检查文字碰撞。
- 图件尺寸 150.5 × 91.0 mm；PNG 1778 × 1075 px，300 dpi。对齐工具 strict 检查运行通过。

结果仅支持候选带级归属示范。按相邻样本间线性基线插值与两侧采样间隔之和计算，777.697 nm 最高原始样本的半突出度宽度采样网格近似上界为 `<0.053962 nm`（约为论文报告仪器 triplet response FWHM `0.29 ± 0.01 nm` 的 18.6%）。该值不是测得的物理线宽；图中标为待人工复核，数据保持未修改。其成因和窗口最大值与源拟合混合中心的差异都尚未解释；禁止据此报告单条跃迁测量波长或声称分辨三重线。

拟合摘要额外记录数据字典定义的 center、j1、j2；这些拟合字段不等价于局部最大点或单条跃迁波长。

运行分析脚本使用案例目录中的 `requirements-demo-006.txt` 固定 Python 绘图依赖及当前传递依赖。`requirements-demo-006-win-cp313-hashed.txt` 记录 Windows x86_64 / CPython 3.13 wheel 的 SHA-256；该平台范围的哈希锁已在本机离线安装并通过 `pip check`，之后脚本退出码为 0，`outputs/` 中 15 个文件（含本说明）的哈希未变。PDF 时间戳和 SVG ID 已固定以便相同环境重复生成；SVG 不同语言采用不同 ID salt，降低合并时的 ID 碰撞风险。其他主机、操作系统和 Python ABI 未验证。
