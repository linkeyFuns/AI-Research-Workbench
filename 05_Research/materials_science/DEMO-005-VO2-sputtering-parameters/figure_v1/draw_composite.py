from __future__ import annotations
import copy, csv, json, math, re, sys
from pathlib import Path
from lxml import etree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

CASE=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent/'outputs'
OUT.mkdir(exist_ok=True)
PROFILE_PATH=Path(r'C:\Users\15418\WorkBuddy\AI for plasmas\figures\profiles\academic-compact-color.json')
PALETTE_PATH=CASE.parents[2]/'01_Design_System'/'series_palette_6.json'
KERNEL=Path(r'C:\Users\15418\.workbuddy\skills\figure-style\kernel.py')
COMPOSER=Path(r'C:\Users\15418\.workbuddy\skills\figure-composer\kernel.py')
import importlib.util
spec=importlib.util.spec_from_file_location('figure_style_kernel',KERNEL); style=importlib.util.module_from_spec(spec); spec.loader.exec_module(style)
profile=json.loads(PROFILE_PATH.read_text(encoding='utf-8'))
palette=json.loads(PALETTE_PATH.read_text(encoding='utf-8'))
colors={item['id']:item['hex'] for item in palette['colors']}
roles=profile['roles']
outline=json.loads((Path(__file__).parent/'figure_outline.json').read_text(encoding='utf-8-sig'))
fig_width_mm=150.5
assert outline['width_mm']==fig_width_mm
# Validate the outline against the required schema fields from figure-composer/kernel.py.
assert outline['width_mm']==150.5 and outline['ncol']==12
assert len(outline['panels'])==2 and outline['row_heights_mm']==[42,65]
for panel in outline['panels']:
    assert {'letter','role','message','chart_family','row','col','colspan','ask'} <= panel.keys()
    assert panel['row'] in (0,1) and panel['col']==0 and panel['colspan']==12
# Persist the exact per-panel maker prompts and composer geometry for audit.
sys.path.insert(0,str(COMPOSER.parent))
from kernel import panel_task, panel_px, panel_xy, compose_figure, compose_crops
(OUT/'panel_tasks.md').write_text('\n\n---\n\n'.join(panel_task(outline,p['letter'],fig_label='Figure 1') for p in outline['panels']),encoding='utf-8')
with (CASE/'figure_v1'/'phase_data.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
current=[r for r in rows if r['origin']=='current_study']
comparator=[r for r in rows if r['origin']=='cited_comparison']
assert len(current)==6 and len(comparator)==1
assert [int(r['temperature_C']) for r in current]==[350,400,450,500,550,600]
assert [r['phase'] for r in current]==['V2O5','V2O5','V2O5','VO2','VO2','VO2']
W=panel_px(outline,'a')[0]; H=panel_px(outline,'a')[1]
Wb,Hb=panel_px(outline,'b')
mm=300/25.4
assert W==Wb==int(outline["width_mm"]*mm)

def geometry_check(fig, panel_key):
    fig.canvas.draw(); renderer=fig.canvas.get_renderer(); box=fig.bbox
    visible=[]
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip(): continue
        b=t.get_window_extent(renderer)
        if b.width<=0 or b.height<=0: continue
        if b.x0 < -1 or b.y0 < -1 or b.x1 > box.width+1 or b.y1 > box.height+1:
            raise RuntimeError(f'{panel_key} text clipped: {t.get_text()!r} {b.bounds} canvas={box.bounds}')
        visible.append((t.get_text(),b))
    overlaps=[]
    for i,(a,ba) in enumerate(visible):
        for b,bb in visible[i+1:]:
            if ba.overlaps(bb): overlaps.append([a,b])
    if overlaps: raise RuntimeError(f'{panel_key} text-text overlaps: {overlaps}')
    return {'visible_text_boxes':len(visible),'text_text_overlaps':0,'text_clipped':0}

def save_panel(lang,letter):
    panel_dir=OUT/lang; panel_dir.mkdir(exist_ok=True)
    font='SimHei' if lang=='zh' else 'Times New Roman'
    style.apply_figure_style(frame='open',font=font,sizes=(8,7,6),grid=False)
    matplotlib.rcParams.update({'font.family':'sans-serif','svg.fonttype':'none','pdf.fonttype':42,'savefig.bbox':None})
    p=next(p for p in outline['panels'] if p['letter']==letter)
    w,h=panel_px(outline,letter); fig=plt.figure(figsize=(w/300,h/300),dpi=300)
    fig.patch.set_facecolor(roles['canvas']['fill'])
    if letter=='a':
        title='制备条件摘要' if lang=='zh' else 'Reported deposition conditions'
        fig.text(.055,.875,title,color=roles['heading']['fill'],fontsize=8,fontweight='bold',ha='left',va='center')
        groups=(
            [('气体流量' if lang=='zh' else 'Gas flow','Ar 100 · O2 1.3 sccm'),('直流功率' if lang=='zh' else 'DC power','100 W'),('工作压力' if lang=='zh' else 'Pressure','1.3 Pa (text) · 1.33 Pa (Table 1)'),
             ('沉积时长' if lang=='zh' else 'Duration','2 h'),('靶材' if lang=='zh' else 'Target','V, 99.95%'),('基片' if lang=='zh' else 'Substrates','p-Si (100) · r-cut sapphire')]
        )
        xs=[.055,.38,.705]; ys=[.595,.20]
        for idx,(label,value) in enumerate(groups):
            col=idx%3; row=idx//3; x=xs[col]; y=ys[row]
            if idx==2: value=('正文 1.3 Pa · 表1 1.33 Pa' if lang=='zh' else 'Methods 1.3 Pa · Table 1 1.33 Pa')
            fig.text(x,y+.115,label,color=roles['secondary']['fill'],fontsize=6.5,ha='left',va='center')
            fig.text(x,y,value,color=roles['body']['fill'],fontsize=7.1,ha='left',va='center')
    else:
        title=('当前研究六个温度点对应两类物相' if lang=='zh' else
               'The six current-study settings map to two reported phases')
        fig.text(.105,.94,title,color=roles['heading']['fill'],fontsize=8,fontweight='bold',ha='left',va='center')
        legend_items=[
            Line2D([0],[0],marker='s',color='none',markerfacecolor=colors['orange'],markeredgecolor=colors['orange'],markersize=4.5,label='V2O5'),
            Line2D([0],[0],marker='o',color='none',markerfacecolor=colors['blue'],markeredgecolor=colors['blue'],markersize=4.5,label='VO2 (本研究)' if lang=='zh' else 'VO2 (current study)'),
            Line2D([0],[0],marker='s',color='none',markerfacecolor='white',markeredgecolor=colors['blue'],markersize=4.5,label='650°C 引用对照 [17]' if lang=='zh' else '650°C cited [17]'),
        ]
        fig.legend(handles=legend_items,loc='upper right',bbox_to_anchor=(.97,.86),ncol=3,frameon=False,fontsize=6,handletextpad=.45,columnspacing=1.1,borderaxespad=0)
        ax=fig.add_axes([.18,.25,.77,.48])
        ax.set_xlim(330,670); ax.set_ylim(-.48,1.48)
        ax.set_xticks([350,400,450,500,550,600,650])
        ax.set_yticks([0,1],labels=['V2O5','VO2'])
        ax.set_xlabel('基片温度 Ts (°C)' if lang=='zh' else 'Substrate temperature Ts (°C)',fontsize=7)
        ax.set_ylabel('论文报告物相' if lang=='zh' else 'Reported phase',fontsize=7,labelpad=5)
        ax.grid(axis='y',color=roles['node']['stroke'],alpha=.22,linewidth=.5)
        ax.set_axisbelow(True)
        for side in ['bottom','left']:
            ax.spines[side].set_color(roles['node']['stroke'])
        ax.tick_params(colors=roles['secondary']['fill'],pad=2)
        ax.scatter([int(r['temperature_C']) for r in current[:3]],[0]*3,s=30,marker='s',color=colors['orange'],edgecolors=colors['orange'],linewidths=.55,zorder=3)
        ax.scatter([int(r['temperature_C']) for r in current[3:]],[1]*3,s=30,marker='o',color=colors['blue'],edgecolors=colors['blue'],linewidths=.55,zorder=3)
        ax.scatter([650],[1],s=34,marker='s',facecolors='white',edgecolors=colors['blue'],linewidths=.9,zorder=4)
        ax.margins(x=.04,y=.12)
    check=geometry_check(fig,letter)
    fig.savefig(panel_dir/f'panel_{letter}.png',dpi=300,transparent=True)
    fig.savefig(panel_dir/f'panel_{letter}.svg',format='svg',transparent=True)
    plt.close(fig)
    im=Image.open(panel_dir/f'panel_{letter}.png')
    if im.size!=(w,h): raise RuntimeError(f'{lang}/{letter}: expected {(w,h)}, got {im.size}')
    return check

qa={}
for lang in ['zh','en']:
    qa[lang]={letter:save_panel(lang,letter) for letter in ('a','b')}
    paths={letter:str(OUT/lang/f'panel_{letter}.png') for letter in ('a','b')}
    comp=OUT/f'composer_figure_{lang}.png'
    compose_figure(outline,paths,str(comp),dpi=300,gutter_mm=4,letter_case='lower',letter_font=r'C:\Windows\Fonts\timesbd.ttf',letter_pt=8)
    im=Image.open(comp)
    expected_w=int(outline['width_mm']*mm); expected_h=sum(int(h*mm) for h in outline['row_heights_mm'])+int(4*mm)
    if im.size!=(expected_w,expected_h): raise RuntimeError(f'{lang}: composite size {im.size} != {(expected_w,expected_h)}')
    for L,box in compose_crops(outline,dpi=300,gutter_mm=4).items():
        im.crop(box).save(OUT/lang/f'crop_{L}.png')
    qa[lang]['composite_pixels']=list(im.size)
(OUT/'geometry_checks.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Save machine-readable alignment input for the two full-width stacked panels.
width_pt=outline['width_mm']*72/25.4; total_h_mm=sum(outline['row_heights_mm'])+4; height_pt=expected_h/mm*72/25.4
panels=[]
for L in ('a','b'):
    x,y=panel_xy(outline,L,dpi=300,gutter_mm=4); w,h=panel_px(outline,L,dpi=300,gutter_mm=4)
    panels.append({'id':L,'grid_id':'figure','row_start':0 if L=='a' else 1,'row_stop':1 if L=='a' else 2,'col_start':0,'col_stop':12,'bbox_pt':[x/mm*72/25.4,(expected_h-y-h)/mm*72/25.4,(x+w)/mm*72/25.4,(expected_h-y)/mm*72/25.4],'panel_label_anchor_pt':[(x+int(1.5*mm))/mm*72/25.4,(expected_h-y-int(3*mm))/mm*72/25.4]})
layout={'schema_version':1,'figure':{'width_pt':width_pt,'height_pt':height_pt},'panels':panels,'column_groups':[['a','b']],'row_groups':[],'comparison_groups':[],'notes':['Panels a and b occupy a common single-column width; their outer panel rectangles align by construction. Panel a is a condition summary and has no data axes.']}
(OUT/'alignment_layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'outline':outline,'qa':qa,'outputs':[str(p.name) for p in OUT.iterdir() if p.is_file()]},ensure_ascii=False))












