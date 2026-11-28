"""Actual finite tilted carrier CAD at fixed-rod vector-land contrast.
New exact solidposes; no assertion of coupledrod or elasticbearing equilibrium.
"""
import sys,json,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import Ry,tr,route
from primary_tabs_independent80 import independent
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,overlap,common,export
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer

def tilt(s):
 target=np.array([s[0],1.,s[1]]);target/=np.linalg.norm(target);base=np.array([0.,1.,0.]);v=np.cross(base,target);K=np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]]);return np.eye(3)+K+K@K/(1+base@target)
def main(tag,rodtag,landtag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/rodtag/'cases.json';r=json.loads(src.read_text())[0];ls=ROOT/'validation/integrated'/landtag/'summary.json';land=json.loads(ls.read_text());dd,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(dd[0][1][-1]);end=np.array([dd[0][0][-1,0]*1000,0,dd[0][0][-1,1]*1000]);d=end-R@np.array([50.4,0,-95]);nom=route(0)['P'];P0=np.array([P[0]*1000,0,P[1]*1000]);sh=np.array(land['cumulative_shift_XZ_mm']);sl=np.array(land['cumulative_centerline_slope']);swprefix=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE');posed={};moving=[];groups={}
 for k,rr in D['part_references'].items():
  stop();p=read(REPO/rr['path'])
  if k.startswith(swprefix):i=2
  elif k=='F0_SWIVEL_SLEEVE':i=1
  elif k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')):i=0
  else:i=None
  if i is not None:
   rr=R@tilt(sl[i])@R.T@Ry(r['swivel_angle_rad']) if i==2 else R@tilt(sl[i]);center=P0+R@np.array([sh[i,0],0,sh[i,1]]);p=tr(p,rr,center-rr@nom);moving.append(k);groups[k]=i
  elif k.startswith('F0_TERMINAL'):p=tr(p,R,d);moving.append(k)
  if k in ('F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE'):continue
  posed[k]=p
 hits=[];queries=0
 for a,b in itertools.combinations(posed,2):
  if a not in moving and b not in moving:continue
  stop()
  if overlap(bounds(posed[a]),bounds(posed[b])):
   queries+=1;v=common(posed[a],posed[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 export(compound([posed[k] for k in groups]),out/'TILTED_CARRIER');export(compound([posed[k] for k in moving]),out/'TILTED_TERMINAL')
 checks=dict(source_branch=all(r['checks'].values()),source_land_reduction=all(land['checks'].values()),proper_rotations=max(np.linalg.norm(tilt(s).T@tilt(s)-np.eye(3)) for s in sl)<1e-12,valid_exact_solids=all(BRepCheck_Analyzer(posed[k]).IsValid() for k in moving),actual_rigid_intersections=not hits)
 dump(out/'summary.json',dict(status='ACTUAL_P1_EXACT_TILTED_CARRIER_SOLID_CONTRAST_NOT_COUPLED_EQUILIBRIUM',task_id='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102',candidate_reference=ref(cp),rod_source=ref(src),land_source=ref(ls),producer=ref(out/'producer.py'),actual_loaded_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],actual_tilt_slope=sl.tolist(),exact_queries=queries,intersections=hits,checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['New rigid exact tiltedposes from frozenrod endpointcenterline supportcontrast. No updatedrod/freeangle/cable/elasticFrame forceclosure at theseposes.','Rigid moving/fixed actualsolids checked. DeformedPET/Rail/skin,finitewire and object not present in THIScontrast; prior parallelaxis audits do not qualify tilted assembly.','Nominal manufacturingCAD/sourceparts unchanged; theseare solvedcontrastposes,not changedmanufacturingdesign. Axialretention/preload/material/sourceallowables and all22 remain.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},queries=queries,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
