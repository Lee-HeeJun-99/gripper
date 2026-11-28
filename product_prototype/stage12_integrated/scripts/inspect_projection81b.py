import sys,json,numpy as np
from baseline_registry import ROOT,REPO,ref,dump,S1
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,common,volume,export
from primary_tabs_independent80 import independent,sectors
from primary_module_design import tr,Ry
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from primary_material_projection81b import install
m,t=install();src=ROOT/'validation/integrated'/sys.argv[1];rows=json.loads((src/'cases.json').read_text());out=ROOT/'validation/integrated'/sys.argv[2];out.mkdir();cp=ROOT/'cad/exports/primaryP1_shoulders80d/definition.json';cad=json.loads(cp.read_text());front=read(REPO/cad['part_references']['F0_TERMINAL_FRONT']['path']);result=[]
for row in rows:
 v=np.array(row['state']);n=row['mesh'];data,*_=independent(v,n);rot=Ry(data[0][1][-1]);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);shift=end-rot@np.array([50.4,0,-95.]);m.EXTRA_POINTS=row['extra_contact_stations_m'];g,l=m.constraints(v,n,None,100)
 hits=[]
 for i,s in enumerate(sectors(dict(n=n,state=row['state']))):
  local=tr(s,rot.T,-rot.T@shift);co=BRepAlgoAPI_Common(local,front).Shape();vv=volume(co)
  if vv>1e-8:hits.append(dict(PET=i,local_common_bounds_mm=bounds(co),common_mm3=vv))
 result.append(dict(command_deg=row['command_angle_deg'],dense_min_m=float(g.min()),witness=l[int(g.argmin())],hits=hits))
dump(out/'summary.json',dict(status='ACTUAL_PRODUCT_INTERSECTION_LOCALIZATION',candidate_reference=ref(cp),source=ref(src/'summary.json'),rows=result,whole_system_release=False));print(json.dumps(result))
