"""Actual P1 countersunk-head/nut/nominal-thread connector requirements.
No invented thread tie, material allowable, preload or operating load.
"""
import json,sys,shutil
from pathlib import Path
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,common
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.gp import gp_Pln,gp_Pnt,gp_Dir

def cone_faces(s):
 it=TopExp_Explorer(s,TopAbs_FACE);out=[]
 while it.More():
  f=TopoDS.Face_s(it.Current());it.Next()
  if BRepAdaptor_Surface(f).GetType()==GeomAbs_Cone:out.append(f)
 return out

def area(s):return float(surface_moment(s)[0])
def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir(exist_ok=False);shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_splitlands83b/definition.json';cad=json.loads(cp.read_text());assert len(cad['part_references'])==90 and all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values())
 rows=[]
 for y in [-9.5,9.5]:
  keys=['F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_TERMINAL_FLUSH_BOLT_'+str(y),'F0_TERMINAL_FLUSH_NUT_'+str(y)]
  f,b,s,n=[read(REPO/cad['part_references'][k]['path']) for k in keys]
  patches=[]
  for ff in cone_faces(f):
   for ss in cone_faces(s):
    c=BRepAlgoAPI_Common(ff,ss).Shape();ar=area(c)
    if ar>1e-8:
     ad=BRepAdaptor_Surface(ff);angle=ad.Cone().SemiAngle();patches.append(dict(area_mm2=ar,half_angle_rad=float(angle),axial_projected_area_mm2=float(ar*np.sin(angle)),bounds_mm=bounds(c)))
  head=sum(q['axial_projected_area_mm2'] for q in patches)
  nutfaces=common_faces(b,n,0,54.);na=sum(area(q) for q in nutfaces)
  # Exact sections include actual socket void: not solid shank area substituted
  # through the socket/head root. Thread helices are absent in CAD.
  sections=[]
  for x in [47.21,47.6,48.,48.19,48.21,48.4,48.69,48.71,53.99,55.,56.39]:
   plane=BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(x,y,-88),gp_Dir(1,0,0)),-10,10,-10,10).Face();ar=area(BRepAlgoAPI_Common(s,plane).Shape());sections.append(dict(X_mm=x,net_envelope_section_mm2=ar,unit_axial_average_stress_MPa=1/ar if ar>0 else None))
  sb=bounds(s);nb=bounds(n);eng=max(0,min(sb[3],nb[3])-max(48.7,nb[0]));short_tip=sb[3]-.30;nut_end=nb[3]+.25
  # Nominal M3 coarse root/tensile sections; no strength taken from envelope.
  d=3.;p=.5;d3=d-1.226869*p;As=5.03;Acore=np.pi*d3*d3/4
  cases=[]
  for F in [1.,10.,25.,50.]:
   cases.append(dict(assumed_total_axial_force_N=F,head_uniform_normal_pressure_required_MPa=F/head if head else None,nut_mean_axial_bearing_pressure_required_MPa=F/na if na else None,nominal_tensile_stress_MPa=F/As,nominal_root_mean_stress_MPa=float(F/Acore),thread_projected_cylinder_mean_shear_indicator_MPa=float(F/(np.pi*d3*eng)),meaning='Requirements only. F is prescribed, not actual preload or operating bolt force. Thread cylinder is a diagnostic average, not flank/shear capacity.'))
  checks=dict(no_screw_Front_overlap=common(s,f)<1e-8,no_screw_Back_overlap=common(s,b)<1e-8,positive_conical_head_area=head>0,positive_nut_bearing_area=na>0,full_nominal_nut=eng>=nb[3]-nb[0]-1e-8,shortest_stock_max_grip_full_nut=short_tip>=nut_end)
  rows.append(dict(part_ID=keys[2],parts={k:cad['part_references'][k] for k in keys},conical_common_patches=patches,head_projected_area_mm2=head,nut_bearing_area_mm2=na,screw_bounds_mm=sb,nut_bounds_mm=nb,nominal_major_envelope_engagement_mm=eng,shortest_stock_max_grip_tip_margin_mm=short_tip-nut_end,source_length_acceptance_mm=.30,design_stack_allowance_mm=.25,net_sections=sections,nominal_M3_pitch_mm=p,nominal_tensile_area_mm2=As,nominal_external_root_diameter_mm=d3,nominal_external_root_area_mm2=float(Acore),cases=cases,checks=checks))
 dump(out/'summary.json',dict(status='ACTUAL_P1_CONICAL_HEAD_NUT_CORE_REQUIREMENTS_NOT_CAPACITY',candidate_reference=ref(cp),task_id='goal_primary_splitlands83b_admissible_contact_and_joint_bound84',producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts/primary_anchor_contact38.py'),ref(S1/'scripts/mechanisms_stage1.py'),ref(S1/'scripts/stock_thread_contract.py')],rows=rows,all_geometry_checks=all(all(q['checks'].values()) for q in rows),source_review=ref(ROOT/'validation/integrated/primary_cycle84_record/connector_source_review.json'),physical_preload_N=None,allowable_head_force_N=None,allowable_thread_force_N=None,actual_operating_load_adopted=False,accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Conical normals produce axial force plus local radial wedging: projected area is correct only for uniform circumferential normal pressure; actual elastic distribution/preload remains unknown.','BN20 steel010.9 catalogue is not evidence for inherited A2-70 procurement requirement; no strength or material substitution authorized. Reduced head loadability bars applying full shank rating.','Major-envelope nut overlap is geometry only. Need actual thread class/runout/flank/root/certificate, head loading and installed torque/preload.','No arbitrary joint moment/shear tie or friction capacity added. No global equilibrium/mesh/time/energy or Stage2 PASS.']))
 print(json.dumps([dict(part_ID=q['part_ID'],head_area=q['head_projected_area_mm2'],nut_area=q['nut_bearing_area_mm2'],margin=q['shortest_stock_max_grip_tip_margin_mm'],checks=q['checks']) for q in rows]),flush=True)
 return 0 if all(all(q['checks'].values()) for q in rows) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
