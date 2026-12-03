---
title: Ar I 参考谱线查询案例
version: '0.2'
status: reference_data_only
updated: '2026-12-02'
scope: NIST ASD 公开数据的四条示例记录；非实测谱图及非完整谱线表
source: NIST Atomic Spectra Database 查询结果
---

# Ar I 参考谱线查询案例

本案例展示如何记录可追溯的公开谱线数据，不是用户实验数据，也不完成实验谱峰归属。[四条记录](nist_ar_i_selected.csv)由 NIST ASD 结果页人工选取，保留原页观测波长、Ritz 波长、上下能级及引用编号；不代表此区间的完整谱线。空的波长不确定度字段表示该结果页相应位置未显示值，不表示不确定度为零。

## 查询与来源

- 数据库：NIST Atomic Spectra Database (ASD)，查询结果页显示版本 **5.12**，引用为 Kramida、Ralchenko、Reader 和 NIST ASD Team（2024），DOI [10.18434/T4W30F](https://doi.org/10.18434/T4W30F)。本工作站核验日期 2026-12-01；所见页面的引用示例日期为 2026-11-30，二者分别记录。
- [完整查询链接](https://physics.nist.gov/cgi-bin/ASD/lines1.pl?A_out=0&I_scale_type=1&J_out=on&allowed_out=1&bibrefs=1&conf_out=on&en_unit=0&enrg_out=on&forbid_out=1&format=0&g_out=on&intens_out=on&line_out=0&low_w=690&order_out=0&output=0&output_type=0&page_size=15&plot_out=0&show_av=2&show_calc_wl=1&show_obs_wl=1&spectra=Ar&submit=Retrieve+Data&term_out=on&tsb_value=0&unc_out=1&unit=1&upp_w=920)：查询 `Ar` 全部电离态，690–920 nm；结果页标注此范围为**空气波长**。本表仅选取其中 `Ar I` 的四行。查询链接保留了页面输出及筛选参数。
- 本次通过联网检索工具直接查看 NIST 结果页；从本机 Python 下载同一页面返回 HTTP 403，因此未保存原始完整网页。四行是手工整理的摘录，未来复用前应重新打开官方查询结果核对版本、行数据和来源。
- 结果中的谱线引用 `L2634` 对应 [NIST 能级及波长文献编号 2634](https://physics.nist.gov/cgi-bin/ASBib1/get_ASBib_ref.cgi?db=el&db_id=2634&element=Ar&spectr_charge=1)：G. Norlén, *Physica Scripta* **8**, 249–268 (1973)，[DOI 10.1088/0031-8949/8/6/007](https://doi.org/10.1088/0031-8949/8/6/007)。已核验 NIST 文献元数据；未逐行核验原文表格。
- 跃迁概率引用 `T5223` 已通过 NIST 官方[单条文献详情页](https://physics.nist.gov/cgi-bin/ASBib1/get_ASBib_ref.cgi?db=tp&db_id=5223&comment_code=&element=Ar&spectr_charge=1&ref=5223&type=)核实为 Wiese 等人 1989 年的 Ar I 过渡概率论文，见[复核记录](REFERENCE_CHECK_2026-12-02.md)。本案例没有摘录或使用论文中的跃迁概率值。

2026-12-02 重新对照 NIST 网页，四行的已摘录波长、能级与编号一致；又从 NIST `T5223` 官方详情直接核实了 Wiese et al. 1989 的书目映射，并以 APS 出版页核对论文元数据。尚未从论文逐行复核跃迁概率值。详见[复核记录](REFERENCE_CHECK_2026-12-02.md)。

## 使用与限制

观测与 Ritz 波长分别保留，不应混为一列。这里的能级是 ASD 查询页的能级数值，单位 cm⁻¹；未对强度做比较，也未计算理论谱形。若将参考线用于实验谱峰，先记录仪器校准、波长口径、分辨率、气体条件与处理过程，并在完整查询结果中检查其他物种与可能的重叠线；峰位相近本身不足以确认归属。见 [NIST 查询流程](../../../00_Standards/NIST_ASD_WORKFLOW.md)。

本案例尚缺实验光谱、仪器分辨率和标定证据；因此实验匹配与正式图谱交付均为待办。公开数据库记录不能替代用户的实验测量。

案例的 [六维审查记录](../../../07_Quality_Reviews/DEMO-001-reference-review.yaml) 对应当前 CSV 哈希；总体结论为需修改，不能替代对后续实验谱图的审查。

## 模拟候选筛选

[模拟峰输入](simulated_peaks.csv)及[候选输出](candidate_demo_v1/candidates.csv)展示如何在明确空气波长及指定窗口后，列出附近参考线和无候选峰。数字仅为程序示例，不是实验结果；窗口不构成仪器精度或归属判断。[工具说明](../../../04_Toolkit/CANDIDATE_LINES.md)记录命令、输入条件和限制。
