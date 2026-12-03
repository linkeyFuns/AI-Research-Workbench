---
title: NIST Ar I 摘录复核与参考文献线索
version: '1.0'
verified_date: '2026-12-02'
status: verified_reference_identity
scope: 四条人工摘录的网页字段及跃迁概率来源线索；不确认实验谱线归属
---

# NIST Ar I 摘录复核与参考文献线索

## 四条摘录

2026-12-02 通过联网检索工具重看 [NIST ASD 查询结果](https://physics.nist.gov/cgi-bin/ASD/lines1.pl?A_out=0&I_scale_type=1&J_out=on&allowed_out=1&bibrefs=1&conf_out=on&en_unit=0&enrg_out=on&forbid_out=1&format=0&g_out=on&intens_out=on&line_out=0&low_w=690&order_out=0&output=0&output_type=0&page_size=15&plot_out=0&show_av=2&show_calc_wl=1&show_obs_wl=1&spectra=Ar&submit=Retrieve+Data&term_out=on&tsb_value=0&unc_out=1&unit=1&upp_w=920)，人工逐行比对本地 [CSV](nist_ar_i_selected.csv)。四行的物种、观测及 Ritz 波长、能级和 `L2634`／`T5223` 编号一致；两类波长不确定度在所见结果页均为空。页面标注此区间使用空气波长；这里不把空值解释为零。以下为核查定位：

| Ar I 观测波长（空气，nm） | Ritz 波长（空气，nm） | 下能级（cm⁻¹） | 上能级（cm⁻¹） |
| --- | --- | --- | --- |
| 696.5431 | 696.54300 | 93143.7600 | 107496.4166 |
| 706.7218 | 706.72175 | 93143.7600 | 107289.7001 |
| 750.3869 | 750.38680 | 95399.8276 | 108722.6194 |
| 763.5106 | 763.51054 | 93143.7600 | 106237.5518 |

该工作站未保存这次网页的完整原始响应；这是页面人工复核记录，不是自动比较或原始数据快照。结果为四条摘录，不代表完整谱线列表。

## T5223 的官方文献映射

在 NIST ASD 光谱结果中，四条摘录均将跃迁概率文献标为 `T5223`。点击结果页中的 `T5223` 后，NIST 官方[过渡概率文献详情页](https://physics.nist.gov/cgi-bin/ASBib1/get_ASBib_ref.cgi?db=tp&db_id=5223&comment_code=&element=Ar&spectr_charge=1&ref=5223&type=)显示“Transition Probabilities Bibliographic Reference # 5223”，并列出 W. L. Wiese、J. W. Brault、K. Danzmann、V. Helbig 和 M. Kock，题名 *Unified set of atomic transition probabilities for neutral argon*，*Phys. Rev. A* **39**, 2461–2471 (1989)，DOI [10.1103/PhysRevA.39.2461](https://doi.org/10.1103/PhysRevA.39.2461)。因此，**T5223 与该论文的书目映射已由 NIST 官方详情页直接核验**。

核验日期：2026-12-02。此前群组来源线索现由 NIST 单条引用详情取代。此项只核实引用身份和书目字段；没有从论文逐条复核四条谱线的跃迁概率数值，也没有把论文数值写入本案例。NIST ASD 结果和引用详情仍应在复用前重新访问确认。
