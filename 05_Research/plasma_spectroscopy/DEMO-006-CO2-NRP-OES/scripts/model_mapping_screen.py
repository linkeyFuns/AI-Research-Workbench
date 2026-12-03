from __future__ import annotations
"""Assumption-based sensitivity screen, not the source authors' fitting code."""
import csv, hashlib, itertools, json, platform
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import least_squares
from scipy.special import voigt_profile
CASE=Path(__file__).resolve().parents[1]
SOURCE=CASE/'source/PSST_Ceppelli_2021_Data/Stark'
SPEC=SOURCE/'Stark_E72_1st_pulse_oxygen_corrected_[20201125].txt'
FIT=SOURCE/'Stark_E72_1st_pulse_oxygen_corrected_fits_[20201125].txt'
OUT=CASE/'outputs/model_mapping_screen_2026-12-03.json'
with SPEC.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.reader(f))
idx=rows[0].index('105'); raw=np.array([[float(r[0]),float(r[idx])] for r in rows[1:]])
raw=raw[(raw[:,0]>=776.4)&(raw[:,0]<=779.2)]; x0,y0=raw.T
peak_x=float(x0[np.argmax(y0)]); peak_y=float(np.max(y0))
with FIT.open(encoding='utf-8-sig',newline='') as f: fr=next(r for r in csv.DictReader(f) if r['Delays']=='105')
src={k:float(fr[k]) for k in ('gamma','j1','j2','center','amplitude','offset','Stark')}
lines=np.array([777.194,777.417,777.539]); rel=lines-lines.mean(); weights0=np.array([1.,src['j1'],src['j2']]); sigma=.0857; gi=.0714
bounds=([776.,0.,1e-8,1e-8,0.,-np.inf],[780.,3.,50.,50.,1e5,np.inf]); start=[src['center'],src['gamma'],src['j1'],src['j2'],4.,1.]
screens=[]
for radius in (None,.01,.04,.08):
 keep=np.ones(len(x0),bool) if radius is None else np.abs(x0-peak_x)>radius
 x,y=x0[keep],y0[keep]; maps=[]
 for perm in itertools.permutations(range(3)):
  def res(t):
   c,g,j1,j2,a,b=t; w=weights0.copy(); w[1:]=[j1,j2]; w=w[list(perm)]; w=w/w.sum()
   prof=np.array([voigt_profile(x-(c+d),sigma,gi+g) for d in rel])
   return a*np.sum(w[:,None]*prof,axis=0)+b-y
  opt=least_squares(res,start,bounds=bounds,loss='linear',max_nfev=1500)
  e=opt.fun; maps.append({'component_order':list(perm),'rmse':float(np.sqrt(np.mean(e**2))),'r2':float(1-np.sum(e**2)/np.sum((y-y.mean())**2)),'parameters':{'center_unweighted_centroid_offset_nm':float(opt.x[0]),'gamma_stark_hwhm_nm':float(opt.x[1]),'j1':float(opt.x[2]),'j2':float(opt.x[3]),'amplitude_scale':float(opt.x[4]),'constant_offset':float(opt.x[5])},'success':bool(opt.success)})
 maps.sort(key=lambda z:z['rmse']); screens.append({'exclusion_radius_nm':radius,'sample_count':len(x),'best_order':maps[0]['component_order'],'rmse_range':[maps[0]['rmse'],maps[-1]['rmse']],'all_mappings':maps})
payload={'analysis_id':'DEMO-006-model-mapping-screen-2026-12-03','classification':'exploratory_assumption_based_sensitivity_screen_not_source_fit_reproduction','source_spectrum':SPEC.relative_to(CASE).as_posix(),'source_fit_table':FIT.relative_to(CASE).as_posix(),'source_spectrum_sha256':hashlib.sha256(SPEC.read_bytes()).hexdigest(),'source_fit_table_sha256':hashlib.sha256(FIT.read_bytes()).hexdigest(),'selected_delay_ns':105,'window_nm':[776.4,779.2],'raw_highest_sample_nm':peak_x,'raw_highest_sample_intensity':peak_y,'source_fit_parameters':src,'model_assumptions':{'line_positions_air_nm':lines.tolist(),'center':'free translation from unweighted centroid; not asserted to match source convention','weights':'[1,j1,j2] mapped by all six permutations then normalized','profile':'scipy Voigt per component; sigma=0.0857 nm; Lorentzian HWHM=0.0714 nm + fitted gamma_stark','baseline':'constant offset','objective':'unweighted least squares','mask':'repeat fits excluding samples within radius of highest raw sample; raw data unchanged','optimizer_bounds':'center 776–780 nm, gamma 0–3 nm, j1/j2 0–50, amplitude >=0; see script'},'runtime':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},'limitations':['Assumptions do not establish source-author conventions.','Best-ranked permutation is not evidence of the original j1/j2 mapping.','The screen does not classify the narrow sample or authorize removal.','Residual includes unmodeled structure and is not an electron-density result.'],'screens':screens}
OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'peak_nm':peak_x,'scipy':scipy.__version__,'screens':[{'excluded_radius_nm':q['exclusion_radius_nm'],'n':q['sample_count'],'best':q['best_order'],'rmse_range':q['rmse_range'],'gamma_best':q['all_mappings'][0]['parameters']['gamma_stark_hwhm_nm']} for q in screens]},ensure_ascii=False,indent=2))
