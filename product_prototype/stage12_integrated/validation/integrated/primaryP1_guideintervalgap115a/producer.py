"""Preserved actual full material-domain gap audit for guide branch selection."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,ref,dump
from primary_islands92c import m,t,stop
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/sys.argv[2]/'cases.json';r=json.loads(src.read_text())[0];v=np.array(r['state']);n=r['mesh'];m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+r['extra_contact_stations_m']));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,l=m.constraints(v,n,None,200);rows=[dict(gap_m=float(gg),label=list(ll)) for gg,ll in zip(g,l) if ll[0]=='interface'];rows.sort(key=lambda q:q['gap_m']);dump(out/'summary.json',dict(status='ACTUAL_GUIDE_BRANCH_DENSE_MATERIAL_GAP_AUDIT_NOT_RELEASE',source=ref(src),producer=ref(out/'producer.py'),minimums=rows[:20],minimum_gap_m=rows[0]['gap_m'],checks=dict(original_gap_criterion=rows[0]['gap_m']>=-1e-9),whole_system_release=False));print(json.dumps(rows[:10]),flush=True)
