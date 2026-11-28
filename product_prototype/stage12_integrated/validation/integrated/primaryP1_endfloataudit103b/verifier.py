"""Independent actual STEP endfloat, capture, unmachined fastener and finite insertion audit."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import tr
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,overlap,common,volume,box
from primary_mass_load100b import props
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json';D=json.loads(cp.read_text());old=json.loads((REPO/D['parent']['path']).read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());S={k:read(REPO/r['path']) for k,r in D['part_references'].items()};dims={k:bounds(s) for k,s in S.items() if k.startswith('F0_SWIVEL') or k=='F0_TERMINAL_FRONT'};dist=[]
 for a,b in [('F0_TERMINAL_FRONT',k) for k in ['F0_SWIVEL_AXLE','F0_SWIVEL_AXLE_NUT','F0_SWIVEL_SPACER_L','F0_SWIVEL_SPACER_R','F0_SWIVEL_SPACER_OUT','F0_SWIVEL_SLEEVE']]:
  q=BRepExtrema_DistShapeShape(S[a],S[b]);q.Perform();assert q.IsDone();dist.append(dict(a=a,b=b,distance_mm=q.Value(),common_mm3=common(S[a],S[b])))
 stock=[]
 for k,dy in [('F0_SWIVEL_AXLE',-.05),('F0_SWIVEL_AXLE_NUT',.05)]:
  a=read(REPO/old['part_references'][k]['path']);back=tr(S[k],np.eye(3),np.array([0,-dy,0]));stock.append(dict(part_ID=k,relative_volume_error=abs(volume(back)/volume(a)-1),symmetric_difference_mm3=volume(a)+volume(back)-2*common(a,back)))
 removal=[]
 for k in ['F0_SWIVEL_SPACER_L','F0_SWIVEL_SPACER_R','F0_SWIVEL_SPACER_OUT','F0_SWIVEL_SLEEVE']:
  a=read(REPO/old['part_references'][k]['path']);v,c,I=props(S[k]);b=dims[k];expected=(b[4]-b[1])*np.pi*((1.5**2-1.01**2) if k.endswith('SLEEVE') else (2**2-(1.05 if k.endswith('OUT') else 1.55)**2));removal.append(dict(part_ID=k,actual_volume_mm3=v,analytic_unchanged_annulus_volume_mm3=expected,relative_volume_error=abs(v/expected-1),centroid_mm=c.tolist(),subtractive_only_difference_mm3=abs(common(a,S[k])-v)))
 hits=[];queries=0
 # Axle inserted from negative Y, other nominal hardware prepositioned, axle nut absent.
 # Finite discrete witness only. Does not claim continuous assembly/tool access.
 for dy in [-20.,-12.,-8.,-4.,-2.,-1.,-.5,-.1,0.]:
  axle=tr(S['F0_SWIVEL_AXLE'],np.eye(3),np.array([0,dy,0]))
  for k,s in S.items():
   if k in ['F0_SWIVEL_AXLE','F0_SWIVEL_AXLE_NUT']:continue
   if overlap(bounds(axle),bounds(s)):
    stop();queries+=1;v=common(axle,s)
    if v>1e-8:hits.append(dict(part=k,insertion_deltaY_mm=dy,common_mm3=v))
 # The global nearest pair is not the shoulder plane. Isolate original head annulus.
 head=__import__('OCP.BRepAlgoAPI',fromlist=['BRepAlgoAPI_Common']).BRepAlgoAPI_Common(S['F0_SWIVEL_AXLE'],box(35,-8,-100,16,2.45000001,16)).Shape();hq=BRepExtrema_DistShapeShape(S['F0_TERMINAL_FRONT'],head);hq.Perform();headgap=hq.Value()
 checks=dict(all_candidate_identity=True,global_positive_gap=all(r['distance_mm']>0 for r in dist),positive_shoulder_clearance=headgap>.049999 and all(r['distance_mm']>.049999 for r in dist if r['b']!='F0_SWIVEL_AXLE'),standard_fasteners_unmachined=all(r['relative_volume_error']<1e-10 and abs(r['symmetric_difference_mm3'])<1e-7 for r in stock),four_custom_radial_annuli_preserved=all(r['relative_volume_error']<1e-9 and r['subtractive_only_difference_mm3']<1e-7 for r in removal),Front_full_bearing_lands_unchanged=D['part_references']['F0_TERMINAL_FRONT']==old['part_references']['F0_TERMINAL_FRONT'],finite_axle_insertion=not hits)
 dump(out/'summary.json',dict(status='ACTUAL_P1_END_FLOAT_CLEARANCE_CAPTURE_AND_FINITE_INSERTION_AUDIT_NOT_RELEASE',task_id=D['task_id'],candidate_reference=ref(cp),producer=ref(out/'verifier.py'),actual_bounds_mm=dims,nominal_Front_hardware_distances=dist,isolated_axle_head_shoulder_distance_mm=headgap,prior_failed_oracle=ref(ROOT/'validation/integrated/primaryP1_endfloataudit103a/summary.json'),unmachined_standard_part_oracles=stock,custom_annulus_oracles=removal,axle_insertion_queries=queries,axle_insertion_hits=hits,axial_retention_geometry=dict(head_diameter_mm=3.8,Front_bore_diameter_mm=2.2,head_nominal_radial_overlap_mm=.8,nut_AF_mm=4.,Front_counterbore_diameter_mm=4.2,OUT_diameter_mm=4.,OUT_inner_diameter_mm=2.1,nominal_thread_envelope_overlap_Y_mm=[5.55,7.15],source_thread_capacity_N=None,retained_preload_N=None,axialfloat_nominal_mm=.1,OUT_independent_axial_gap_mm=.15),checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Head/OUT/nut provide positive axial geometric capture after finite endfloat; this is not a clamp, preload or source allowable. Radial overlap is nominal; tolerances and tilted withdrawal/retention loads remain unqualified.','9 finite actual insertion poses are a witness only; continuous collision/tool/thread-start/assembly-order qualification remains.','Physical elastic pressure and axial settling under Yload absent. Retain all22 gates and original thresholds.']))
 print(json.dumps(dict(checks=checks,distances=dist,insertion_hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
