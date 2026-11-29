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
from incremental_stage1 import read,bounds,overlap,common,export,box,cyl,volume
from build_stage1 import fuse
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeTorus
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir,gp_Vec
import math
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer

def tilt(s):
 target=np.array([s[0],1.,s[1]]);target/=np.linalg.norm(target);base=np.array([0.,1.,0.]);v=np.cross(base,target);K=np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]]);return np.eye(3)+K+K@K/(1+base@target)
def main(tag,rodtag,landtag,buildtag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/rodtag/'cases.json';r=json.loads(src.read_text())[0];ls=ROOT/'validation/integrated'/landtag/'carrier.json';land=json.loads(ls.read_text());r['swivel_angle_rad']=land['absolute_swivel_angle_rad'];eta_axial=land['common_axial_translation_mm'];dd,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(dd[0][1][-1]);end=np.array([dd[0][0][-1,0]*1000,0,dd[0][0][-1,1]*1000]);d=end-R@np.array([50.4,0,-95]);nom=route(0)['P'];P0=np.array([P[0]*1000,0,P[1]*1000]);sh=np.array(land['cumulative_shift_XZ_mm']);sl=np.array(land['cumulative_centerline_slope']);swprefix=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE');posed={};moving=[];groups={}
 for k,rr in D['part_references'].items():
  stop();p=read(REPO/rr['path'])
  if k.startswith(swprefix):i=2
  elif k=='F0_SWIVEL_SLEEVE':i=1
  elif k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')):i=0
  else:i=None
  if i is not None:
   rr=R@tilt(sl[i])@R.T@Ry(r['swivel_angle_rad']) if i==2 else R@tilt(sl[i]);center=P0+R@np.array([sh[i,0],eta_axial,sh[i,1]]);p=tr(p,rr,center-rr@nom);moving.append(k);groups[k]=i
  elif k.startswith('F0_TERMINAL'):p=tr(p,R,d);moving.append(k)
  if k in ('F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE'):continue
  posed[k]=p
 builtpath=ROOT/'cad/exports'/buildtag/'summary.json';built=json.loads(builtpath.read_text());rr=np.array(built['rotor_R']);C=np.array([0.,0,20.]);
 for name in list(posed):
  if name.startswith(('F0_STOCK_HUB','F0_SET_SCREW','F0_SPOOL','F0_DRUM')):posed[name]=tr(posed[name],rr,C-rr@C)
 hits=[];queries=0
 for a,b in itertools.combinations(posed,2):
  if a not in moving and b not in moving:continue
  stop()
  if overlap(bounds(posed[a]),bounds(posed[b])):
   queries+=1;v=common(posed[a],posed[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 export(compound([posed[k] for k in groups]),out/'ACTUAL_REJECTED_CARRIER');export(compound([posed[k] for k in moving]),out/'ACTUAL_REJECTED_TERMINAL')
 checks=dict(all102_source_identities=True,actual_rigid_carrier_to_all_rigid_hardware_clear=not hits,all_carrier_gaps=bool(min(land['gaps'])>=-1e-9),complete_product_assembly_verified=False)
 dump(out/'summary.json',dict(status=('ACTUAL_P1_SPATIAL_COUPLED_CARRIER_NECESSARY_RIGID_HARDWARE_CLEAR_NOT_FULL_RELEASE' if not hits else 'ACTUAL_P1_SPATIAL_COUPLED_CARRIER_HARDWARE_INTERFERENCE_NOT_FULL_RELEASE'),task_id='goal_primary_locknut110a_finite_bending_drum_departure_and_same_specimen_operating_load112',candidate_reference=ref(cp),producer=ref(out/'producer.py'),rod_source=ref(src),carrier_source=ref(ls),current_wire_source=ref(builtpath),exact_queries=queries,intersections=hits,checks=checks,common_axial_translation_mm=land['common_axial_translation_mm'],normalized_land_gaps=land['gaps'],actual_loaded_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Necessary exact rigidcarrier/terminal against allactualrigidhardware pairs where either moved, actualrotorpose used. Physicalpositiveinterference rejects branch; not wholeassemblyPASS.','Wholewire/PET/Rail/object/tools are NOT covered by thisnecessarysubset. Originalfullcurrentassembly420sTIMEOUT remains unqualified and unchanged. No Boolean-kernel timeout hidden or physicalcriterion relaxed.','Currentwholecable spatialport retains actualXYZendpoint/tangent and returns actual lateralforce/moments; realradial/endfacegaps rechecked with no axialtie or inventedstop. ConditionalEI/inextensibleEA/sourceallowables/full3DFrame/mesh/time/history/globalenergy/all22 remain unqualified.']))
 print(json.dumps(dict(checks=checks,queries=queries,hits=hits)),flush=True);return 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
