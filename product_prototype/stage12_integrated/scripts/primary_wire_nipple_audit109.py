"""Independent actual loaded wire/nipple intersection without relaxed criteria."""
import json,sys,shutil,math
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_tabs_independent80 import independent
from primary_module_design import tr,Ry,route
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,solid_count,export
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json';cad=json.loads(cp.read_text());src=ROOT/'validation/integrated/primaryP1_currentgeometry109_40';r=json.loads((src/'cases.json').read_text())[0];c=json.loads((src/'carrier.json').read_text());data,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(data[0][1][-1]);s=np.array(c['cumulative_centerline_slope'])[2];target=np.array([s[0],1,s[1]]);target/=np.linalg.norm(target);a=np.array([0.,1.,0.]);cross=np.cross(a,target);K=np.array([[0,-cross[2],cross[1]],[cross[2],0,-cross[0]],[-cross[1],cross[0],0]]);tilt=np.eye(3)+K+K@K/(1+a@target);rot=R@tilt@R.T@Ry(c['absolute_swivel_angle_rad']);P0=np.array([P[0]*1000,0,P[1]*1000]);shift=np.array(c['cumulative_shift_XZ_mm'])[2];center=P0+R@np.array([shift[0],c['common_axial_translation_mm'],shift[1]]);nom=route(0)['P'];nref=cad['part_references']['F0_TIP_FACTORY_NIPPLE'];nipple=tr(read(REPO/nref['path']),rot,center-rot@nom);wirepath=ROOT/'validation/integrated/primaryP1_carriercad109_40c/TILTED_COMPLETE_WIRE.step';wire=read(wirepath);intersection=BRepAlgoAPI_Common(wire,nipple).Shape();export(intersection,out/'INTERSECTION');export(nipple,out/'POSED_NIPPLE');vals=[]
for eps in [None,1e-7,1e-10,1e-12]:
 p=GProp_GProps()
 if eps is None:BRepGProp.VolumeProperties_s(intersection,p)
 else:BRepGProp.VolumeProperties_s(intersection,p,eps,True,False)
 vals.append(dict(integration_eps=eps,common_mm3=p.Mass(),criterion_mm3=1e-8,below_original_threshold=bool(p.Mass()<=1e-8)))
original=json.loads((ROOT/'validation/integrated/primaryP1_carriercad109_40c/summary.json').read_text());wm=original['wire_metrics'];axis=rot@route(0)['t'];lead=np.array(wm['drum_contact_mm'])-np.array(wm['actual_exit_mm']);lead/=np.linalg.norm(lead)
dump(out/'summary.json',dict(status='ACTUAL_FRESH40_WIRE_NIPPLE_INTERSECTION_REIMPORT_AND_ADAPTIVE_AUDIT_NOT_RELEASE',task_id='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109',candidate_reference=ref(cp),producer=ref(out/'producer.py'),source_pose=ref(src/'carrier.json'),source_wire=ref(wirepath),source_nipple=nref,original_failure=ref(ROOT/'validation/integrated/primaryP1_carriercad109_40c/summary.json'),original_common_mm3=original['intersections'][0]['common_mm3'],reimported_intersection=ref(out/'INTERSECTION.step'),posed_nipple=ref(out/'POSED_NIPPLE.step'),integration_results=vals,intersection_valid=BRepCheck_Analyzer(intersection).IsValid(),intersection_solid_count=solid_count(intersection),intersection_bounds_mm=bounds(intersection),outlet_axis=axis.tolist(),lead_axis=lead.tolist(),exit_misalignment_rad=float(np.arccos(np.clip(axis@lead,-1,1))),criteria_unchanged=True,original_assembly_failure_preserved=True,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Reimported STEP and independent pose reconstruction may differ in roundoff from producer in-memory shapes. No reinterpretation of original1e-8 failure as PASS.','Positive common of separately modelled nominal cable/nipple may be interface geometry, angular interference or Boolean tolerance artifact; no physical finished-cable/retention certification.','No pair omission/threshold increase/fictitious cablegap or nominal zero-load replacement. Actual source-backed termination geometry and bend/strength remain next product work.']))
print(json.dumps(dict(original_common_mm3=original['intersections'][0]['common_mm3'],reimport_adaptive=vals,exit_misalignment_rad=float(np.arccos(np.clip(axis@lead,-1,1))))))
