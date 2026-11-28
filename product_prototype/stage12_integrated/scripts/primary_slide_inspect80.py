import sys,json
from baseline_registry import ROOT,REPO,ref,dump,S1
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,common
p=ROOT/'cad/exports/primaryP1_window79e/definition.json';d=json.loads(p.read_text());rows=[]
for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_RAIL_L','F0_RAIL_R','F0_SKIN']:
 s=read(REPO/d['part_references'][k]['path'])
 for z in [-85,-90,-93,-95,-98,-100]:
  for x in [48.9,49,49.5,49.9,50,50.3,50.5,50.6]:
   v=common(s,box(x,-7.3,z,.05,14.6,.05))
   rows.append(dict(part=k,x=x,z=z,volume_mm3=v))
o=ROOT/'validation/integrated/primaryP1_slideinspect80';o.mkdir();dump(o/'summary.json',dict(status='ACTUAL_DISTAL_CAD_SECTION_INSPECTION',candidate_reference=ref(p),rows=rows,whole_system_release=False));print(json.dumps([r for r in rows if r['volume_mm3']>1e-9]))
