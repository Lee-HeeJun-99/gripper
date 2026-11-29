"""Independent source-solid, finite-gap and Back selfweight transfer audit.
No solver pass overrides finite equilibrium, mesh or system gate failures.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds,common,overlap,export
from primary_anchor_contact38 import common_faces,surface_moment
from primary_mass_load109 import props
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_ON,TopAbs_IN
from OCP.gp import gp_Pnt
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
CP=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json'
def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cad=json.loads(CP.read_text());assert all(ref(REPO/r['path'])==r for r in cad['part_references'].values());src=ROOT/'validation/integrated'/source;d=json.loads((src/'summary.json').read_text());assert d['candidate_reference']==ref(CP);f=np.load(src/'field.npz');cond=np.load(src/'condensed.npz');features=json.loads((src/'capture_features.json').read_text());shapes=[read(REPO/cad['part_references'][k]['path']) for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']];cl=[BRepClass3d_SolidClassifier(q) for q in shapes];off=f['body_offset'];lam=cond['reaction_N'];records=[];origin=np.array([50.4,0,-97.5]);backforce=np.zeros(3);backmoment=np.zeros(3);bad=[];rowerr=0.;workerr=0.;rng=np.random.default_rng(109);du=rng.normal(size=f['displacement_mm'].shape);D=np.load(REPO/json.loads((src/'operator.json').read_text())['raw_operator']['path'])['force_pullback']
 for i,q in enumerate(features):
  if q['kind']!='Front_Back_key_planar':continue
  pts=[];nodalwork=0.;row=np.zeros(D.shape[1]);termforces=[]
  for t in q['terms']:
   bi=t['body'];nd=np.array(t['nodes']);wt=np.array(t['weights']);n=np.array(t['normal']);at=int(off[bi]);pt=wt@f[f'points_{bi}_mm'][nd];pts.append(pt);cl[bi].Perform(gp_Pnt(*pt),1e-7)
   if cl[bi].State() not in [TopAbs_ON,TopAbs_IN]:bad.append(dict(row=i,body=bi,point=pt.tolist()))
   for j,w in zip(nd,wt):row[3*(at+j):3*(at+j)+3]+=w*n
   nodalwork+=float(n@(wt@du[at+nd]));termforces.append(n*lam[i])
   if bi==1:backforce+=n*lam[i];backmoment+=np.cross(pt-origin,n*lam[i])
  rowerr=max(rowerr,float(abs(row-D[i]).max()));workerr=max(workerr,abs(nodalwork-row@du.ravel()));normal=np.array(q['terms'][0]['normal']);gap=float(normal@(pts[0]-pts[1]));assert abs(gap-.05)<1e-7
  records.append(dict(row=i,Front_point_mm=pts[0].tolist(),Back_point_mm=pts[1].tolist(),gap_mm=gap,reaction_N=float(lam[i]),unit_action_reaction_wrench_error=float(abs(np.r_[np.sum(termforces,axis=0),np.cross(pts[0]-origin,termforces[0])+np.cross(pts[1]-origin,termforces[1])]).max())))
 # Exact rigid clearance-takeup pose is separate from computed deformed Frame.
 moved=translate(shapes[1],0,0,-.05);export(moved,out/'BACK_RIGID_TAKEUP');hits=[];queries=0
 for k,r in cad['part_references'].items():
  if k=='F0_TERMINAL_BACK':continue
  other=read(REPO/r['path'])
  if overlap(bounds(moved),bounds(other)):
   queries+=1;v=common(moved,other)
   if v>1e-8:hits.append(dict(part=k,common_mm3=v))
 areas=[]
 for y in [-12.5,12.5]:
  fs=common_faces(shapes[0],moved,2,-84.4);selected=[s for s in fs if abs(surface_moment(s)[1][1]-y)<1.]
  areas.append(dict(center_Y_mm=y,actual_takeup_upper_planar_shared_area_mm2=sum(surface_moment(s)[0] for s in selected),nominal_planar_area_mm2=.8*.5))
 weight=f['frame_selfweight_force_N'][int(off[1]):];gravity=weight.sum(0);total=f['total_force_N'][int(off[1]):];V,C,I=props(shapes[1]);grav=json.loads((src/'frame_selfweight.json').read_text());exact=V*2700e-9*np.array(grav['gravity_local_m_s2']);checks=dict(actual_candidate_hashes=True,all_key_points_on_actual_solids=not bad,physical_initial_gaps=bool(all(abs(q['gap_mm']-.05)<1e-7 for q in records)),independent_force_rows=rowerr<1e-12,independent_virtual_work=workerr<1e-12,action_reaction_wrenches=max(q['unit_action_reaction_wrench_error'] for q in records)<1e-9,real_Back_gravity_Z_carried_by_keys=abs(backforce[2]+gravity[2])<1e-8,whole_Back_reference_force=abs(total.sum(0)).max()<1e-8,actual_rigid_takeup_allpart_clear=not hits,positive_two_takeup_shared_faces=all(q['actual_takeup_upper_planar_shared_area_mm2']>0 for q in areas))
 dump(out/'key_records.json',records);dump(out/'summary.json',dict(status='ACTUAL_P1_KEY_BEARING_GEOMETRY_CLEARANCE_WORK_AND_BACK_SELFWEIGHT_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),source=ref(src/'summary.json'),checks={k:bool(v) for k,v in checks.items()},key_records=ref(out/'key_records.json'),rows=len(records),positive_rows=sum(q['reaction_N']>1e-9 for q in records),key_force_on_Back_N=backforce.tolist(),key_moment_on_Back_Nmm=backmoment.tolist(),Back_mesh_gravity_N=gravity.tolist(),Back_exact_CAD_conditional_gravity_N=exact.tolist(),Back_mesh_vs_CAD_gravity_relative_error=float(np.linalg.norm(gravity-exact)/np.linalg.norm(exact)),row_error=rowerr,virtual_work_error=workerr,offsolid_points=bad,rigid_takeup=dict(translation_mm=[0,0,-.05],actual_CAD=ref(out/'BACK_RIGID_TAKEUP.step'),queries=queries,intersections=hits,contact_areas=areas,scope='ONE exact rigid Back clearance-takeup pose; not computed elastic Frame assembly or continuous path'),negative_control_omit_keys_Back_Z_residual_N=float(abs(gravity[2])),finite_deformed_wrench_error_N_Nmm=d['max_finite_deformed_wrench_N_Nmm'],finite_deformed_wrench_pass=d['finite_deformed_wrench_pass'],accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Real .05mm initial clearance; no zero-gap shear tie/preload/friction assumption. Planar face rows only; rounded corner/end/finite-sliding contact unresolved.','Support is edge-concentrated at X50.5 in current linear contact solution. Nonconverged stress and nominal .35mm pad ligaments are NOT allowable/machining/tolerance certification.','Finite Frame reference force closes but deformed moments fail; inherited108rod-carrier load is one-way until fresh mass recoupling. No full physical equilibrium/globalenergy/system PASS.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},key_force=backforce.tolist(),Back_gravity=gravity.tolist(),takeup_hits=hits,areas=areas)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
