#!/usr/bin/env python3
"""Build an editable, evidence-linked O I 777 nm term-transition diagram."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-labelledby="title desc">
<title id="title">O I 777 nm fine-structure transitions</title>
<desc id="desc">Three NIST-listed spontaneous emission transitions from the 3p 5P fine-structure levels to the common 3s 5S degree level. This term diagram does not establish excitation pathways or the mapping of dataset weights j1 and j2.</desc>
<defs>
  <marker id="arrow" viewBox="0 0 12 12" refX="6" refY="6" markerWidth="12" markerHeight="12" orient="auto-start-reverse"><path d="M 1 1 L 11 6 L 1 11 z" fill="#147D88"/></marker>
  <style>
    text { font-family: "Arial", "Noto Sans", "DejaVu Sans", sans-serif; fill: #172B3A; }
    .small { font-size: 19px; fill: #506273; }
    .body { font-size: 23px; }
    .level { stroke: #213D53; stroke-width: 5; }
    .arrow { stroke: #147D88; stroke-width: 4; marker-end: url(#arrow); }
  </style>
</defs>
<rect width="1600" height="900" fill="#FFFFFF"/>
<text x="90" y="78" font-size="38" font-weight="700">O I 777 nm 精细结构跃迁</text>
<text x="90" y="116" class="small">NIST ASD v5.12 · 空气中观测波长 · 术语能级按 NIST 数据列示</text>
<rect x="72" y="155" width="1000" height="645" rx="20" fill="#F5F8FA" stroke="#D4E0E7" stroke-width="2"/>
<text x="112" y="207" class="small">上能级：2s² 2p³(⁴S°)3p ⁵P<tspan baseline-shift="sub" font-size="14">J</tspan></text>
<text x="112" y="706" class="small">共同下能级：2s² 2p³(⁴S°)3s ⁵S°₂ · 73 768.200 cm⁻¹</text>
<!-- Upper levels and observed emission arrows -->
<line x1="245" y1="310" x2="485" y2="310" class="level"/>
<text x="245" y="280" class="body" font-weight="700">J = 3 · 86 631.454 cm⁻¹</text>
<line x1="245" y1="390" x2="485" y2="390" class="level"/>
<text x="245" y="360" class="body" font-weight="700">J = 2 · 86 627.778 cm⁻¹</text>
<line x1="245" y1="470" x2="485" y2="470" class="level"/>
<text x="245" y="440" class="body" font-weight="700">J = 1 · 86 625.757 cm⁻¹</text>
<line x1="245" y1="645" x2="485" y2="645" class="level"/>
<line x1="365" y1="315" x2="365" y2="635" class="arrow"/>
<line x1="405" y1="395" x2="405" y2="635" class="arrow"/>
<line x1="445" y1="475" x2="445" y2="635" class="arrow"/>
<text x="530" y="330" class="body" font-weight="700">777.1944 nm</text><text x="530" y="360" class="small">3p ⁵P₃ → 3s ⁵S°₂</text>
<text x="530" y="420" class="body" font-weight="700">777.4166 nm</text><text x="530" y="450" class="small">3p ⁵P₂ → 3s ⁵S°₂</text>
<text x="530" y="510" class="body" font-weight="700">777.5388 nm</text><text x="530" y="540" class="small">3p ⁵P₁ → 3s ⁵S°₂</text>
<text x="112" y="754" class="small">实线与向下箭头只表示 NIST 列出的发射跃迁，不表示碰撞激发、粒子输运或反应因果链。</text>
<!-- Evidence boundary -->
<rect x="1100" y="155" width="430" height="645" rx="20" fill="#FBFCFD" stroke="#D4E0E7" stroke-width="2"/>
<text x="1140" y="210" font-size="27" font-weight="700">证据边界</text>
<text x="1140" y="265" class="body" font-weight="700" fill="#147D88">已由数据库支持</text>
<text x="1140" y="307" class="small">• 三条空气波长与跃迁终态</text>
<text x="1140" y="343" class="small">• 三个上能级及共同下能级</text>
<text x="1140" y="405" class="body" font-weight="700" fill="#B76B18">仍未确定</text>
<text x="1140" y="447" class="small">• 数据集 j1 / j2 的跃迁映射</text>
<text x="1140" y="483" class="small">• OES 拟合 center 的数学定义</text>
<text x="1140" y="519" class="small">• 激发机制与粒子布居路径</text>
<text x="1140" y="585" class="small">本图不把拟合权重分配给某条</text>
<text x="1140" y="615" class="small">跃迁，也不声称观测光谱已将</text>
<text x="1140" y="645" class="small">三条分量彼此分辨。</text>
<line x1="1140" y1="680" x2="1490" y2="680" stroke="#D4E0E7" stroke-width="2"/>
<text x="1140" y="722" class="small">来源：NIST ASD O I line query</text>
<text x="1140" y="752" class="small">查询日期：2026-12-02</text>
<text x="90" y="850" class="small">DEMO-006 · 证据型能级示意 · 内部研究示例 · 目标期刊及独立科学复核待定</text>
</svg>'''

(OUT / "oi_777_transition_map.svg").write_text(svg, encoding="utf-8", newline="\n")
