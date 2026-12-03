from __future__ import annotations
import csv,json,math,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

CASE=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
OUT=HERE/'outputs'
PROFILE_PATH=Path(r'C:\Users\15418\WorkBuddy\AI for plasmas\figures\profiles\academic-compact-color.json')
PALETTE_PATH=CASE.parents[2]/'01_Design_System'/'series_palette_6.json'
KERNEL=Path(r'C:\Users\15418\.workbuddy\skills\figure-style\kernel.py')
ALIGNMENT=Path(r'C:\Users\15418\.workbuddy\skills\nature-figure\scripts\audit_panel_alignment.py')
import importlib.util
spec=importlib.util.spec_from_file_location('figure_style_kernel',KERNEL); style=importlib.util.module_from_spec(spec); spec.loader.exec_module(style)
aspec=importlib.util.spec_from_file_location('panel_alignment_audit',ALIGNMENT); alignment=importlib.util.module_from_spec(aspec); aspec.loader.exec_module(alignment)
profile=json.loads(PROFILE_PATH.read_text(encoding='utf-8')); roles=profile['roles']
palette=json.loads(PALETTE_PATH.read_text(encoding='utf-8'))
colors={item['id']:item['hex'] for item in palette['colors']}
outline=json.loads((HERE/'figure_outline.json').read_text(encoding='utf-8-sig'))
fig_width_mm=150.5
fig_height_mm=sum(outline['row_heights_mm'])+4
assert outline['width_mm']==fig_width_mm and fig_height_mm==111
with (HERE/'phase_data.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
current=[r for r in rows if r['origin']=='current_study']
reference=[r for r in rows if r['origin']=='cited_comparison']
assert len(current)==6 and len(reference)==1
W=int(fig_width_mm*300/25.4); H=sum(int(h*300/25.4) for h in outline['row_heights_mm'])+int(4*300/25.4)
results={}
for lang in ('zh','en'):
    font='SimHei' if lang=='zh' else 'Times New Roman'
    style.apply_figure_style(frame='open',font=font,sizes=(8,7,6),grid=False)
    matplotlib.rcParams.update({'font.family':'sans-serif','svg.fonttype':'none','pdf.fonttype':42,'savefig.bbox':None})
    fig=plt.figure(figsize=(fig_width_mm/25.4,fig_height_mm/25.4),dpi=300,facecolor=roles['canvas']['fill'])
    top_bottom_mm=65+4
    top_height_mm=42
    top_base=top_bottom_mm/fig_height_mm
    top_h=top_height_mm/fig_height_mm
    bottom_h=65/fig_height_mm
    ax_a=fig.add_axes([0,top_base,1,top_h]); ax_a.set_axis_off()
    ax_b_frame=fig.add_axes([0,0,1,bottom_h]); ax_b_frame.set_axis_off()
    ax_a.set_facecolor(roles['canvas']['fill'])
    ax_a.text(.055,.875,'制备条件摘要' if lang=='zh' else 'Reported deposition conditions',transform=ax_a.transAxes,color=roles['heading']['fill'],fontsize=8,fontweight='bold',ha='left',va='center')
    groups=[
        ('气体流量' if lang=='zh' else 'Gas flow','Ar 100 · O2 1.3 sccm'),
        ('直流功率' if lang=='zh' else 'DC power','100 W'),
        ('工作压力' if lang=='zh' else 'Pressure','正文 1.3 Pa · 表1 1.33 Pa' if lang=='zh' else 'Methods 1.3 Pa · Table 1 1.33 Pa'),
        ('沉积时长' if lang=='zh' else 'Duration','2 h'),
        ('靶材' if lang=='zh' else 'Target','V, 99.95%'),
        ('基片' if lang=='zh' else 'Substrates','p-Si (100) · r-cut sapphire'),
    ]
    xs=[.055,.38,.705]; ys=[.595,.20]
    for idx,(label,value) in enumerate(groups):
        col=idx%3; row=idx//3; x=xs[col]; y=ys[row]
        ax_a.text(x,y+.115,label,transform=ax_a.transAxes,color=roles['secondary']['fill'],fontsize=6.5,ha='left',va='center')
        ax_a.text(x,y,value,transform=ax_a.transAxes,color=roles['body']['fill'],fontsize=7.1,ha='left',va='center')
    bottom_title='当前研究六个温度点对应两类物相' if lang=='zh' else 'The six current-study settings map to two reported phases'
    fig.text(.105,bottom_h*.94,bottom_title,color=roles['heading']['fill'],fontsize=8,fontweight='bold',ha='left',va='center')
    legend_items=[
        Line2D([0],[0],marker='s',color='none',markerfacecolor=colors['orange'],markeredgecolor=colors['orange'],markersize=4.5,label='V2O5'),
        Line2D([0],[0],marker='o',color='none',markerfacecolor=colors['blue'],markeredgecolor=colors['blue'],markersize=4.5,label='VO2 (本研究)' if lang=='zh' else 'VO2 (current study)'),
        Line2D([0],[0],marker='s',color='none',markerfacecolor='white',markeredgecolor=colors['blue'],markersize=4.5,label='650°C 引用对照 [17]' if lang=='zh' else '650°C cited [17]'),
    ]
    fig.legend(handles=legend_items,loc='upper right',bbox_to_anchor=(.97,bottom_h*.86),ncol=3,frameon=False,fontsize=6,handletextpad=.45,columnspacing=1.1,borderaxespad=0)
    ax=fig.add_axes([.18,.25*bottom_h,.77,.48*bottom_h])
    ax.set_xlim(330,670); ax.set_ylim(-.48,1.48)
    ax.set_xticks([350,400,450,500,550,600,650]); ax.set_yticks([0,1],labels=['V2O5','VO2'])
    ax.set_xlabel('基片温度 Ts (°C)' if lang=='zh' else 'Substrate temperature Ts (°C)',fontsize=7)
    ax.set_ylabel('论文报告物相' if lang=='zh' else 'Reported phase',fontsize=7,labelpad=5)
    ax.grid(axis='y',color=roles['node']['stroke'],alpha=.22,linewidth=.5); ax.set_axisbelow(True)
    for side in ['bottom','left']: ax.spines[side].set_color(roles['node']['stroke'])
    ax.tick_params(colors=roles['secondary']['fill'],pad=2)
    ax.scatter([int(r['temperature_C']) for r in current[:3]],[0]*3,s=30,marker='s',color=colors['orange'],edgecolors=colors['orange'],linewidths=.55,zorder=3)
    ax.scatter([int(r['temperature_C']) for r in current[3:]],[1]*3,s=30,marker='o',color=colors['blue'],edgecolors=colors['blue'],linewidths=.55,zorder=3)
    ax.scatter([650],[1],s=34,marker='s',facecolors='white',edgecolors=colors['blue'],linewidths=.9,zorder=4)
    ax.margins(x=.04,y=.12)
    # Panel letters match figure-composer's top-left anchors.
    fig.text(1.5/fig_width_mm,.99,'a',fontsize=9,fontweight='bold',ha='left',va='top',color='#000000')
    fig.text(1.5/fig_width_mm,bottom_h-1/fig_height_mm,'b',fontsize=9,fontweight='bold',ha='left',va='top',color='#000000')
    fig.canvas.draw(); renderer=fig.canvas.get_renderer(); texts=[]
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip(): continue
        b=t.get_window_extent(renderer)
        if b.width<=0 or b.height<=0: continue
        if b.x0 < -1 or b.y0 < -1 or b.x1 > fig.bbox.width+1 or b.y1 > fig.bbox.height+1:
            raise RuntimeError(f'{lang} text clipped: {t.get_text()!r}')
        texts.append((t.get_text(),b))
    overlaps=[]
    for i,(a,ba) in enumerate(texts):
        for b,bb in texts[i+1:]:
            if ba.overlaps(bb): overlaps.append([a,b])
    if overlaps: raise RuntimeError(f'{lang} text overlaps: {overlaps}')
    alignment.require_matplotlib_panel_alignment(fig,axes=[ax_a,ax_b_frame],panel_ids=['a','b'],column_groups=[['a','b']],json_out=OUT/f'alignment_render_{lang}.json',overlay_svg=OUT/f'alignment_render_{lang}.svg',strict=True)
    prefix=f'figure_{lang}'
    fig.savefig(OUT/f'{prefix}.svg',format='svg',transparent=True)
    fig.savefig(OUT/f'{prefix}.pdf',format='pdf',transparent=False)
    fig.savefig(OUT/f'{prefix}.png',format='png',dpi=300,transparent=False)
    Image.open(OUT/f'{prefix}.png').verify()
    results[lang]={'width_px':W,'height_px':H,'visible_text_boxes':len(texts),'text_text_overlaps':0,'text_clipped':0,'axes_bbox_pt':[list(map(float,ax_a.get_position().extents)),list(map(float,ax.get_position().extents))]}
    plt.close(fig)
(OUT/'final_geometry_checks.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Backend-neutral alignment gate measures the two intended panel regions, not subplot interiors.
width_pt=fig_width_mm*72/25.4; height_pt=fig_height_mm*72/25.4
panels=[{'id':'a','grid_id':'figure','row_start':0,'row_stop':1,'col_start':0,'col_stop':1,'bbox_pt':[0,(65+4)/fig_height_mm*height_pt,width_pt,height_pt]},
        {'id':'b','grid_id':'figure','row_start':1,'row_stop':2,'col_start':0,'col_stop':1,'bbox_pt':[0,0,width_pt,65/fig_height_mm*height_pt]}]
layout={'schema_version':1,'figure':{'width_pt':width_pt,'height_pt':height_pt},'panels':panels,'column_groups':[['a','b']],'row_groups':[],'notes':['Panels a and b are stacked in one column; their outer panel bounds have equal left and right edges. Panel a is a condition summary, so data-axes alignment is not applicable.']}
(OUT/'alignment_layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'outputs':[f'figure_{l}.{ext}' for l in ('zh','en') for ext in ('svg','pdf','png')],'geometry':results},ensure_ascii=False))
