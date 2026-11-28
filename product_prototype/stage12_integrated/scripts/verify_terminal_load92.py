"""Independent finite-area pressure/bolt six-wrench reconstruction on new P1 CAD."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_tabs_independent80 import independent

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');src=ROOT/'validation/integrated/primaryP1_terminalload92_40n64';s=json.loads((src/'summary.json').read_text());p=json.loads((src/'ports.json').read_text());O=np.array(p['origin_mm']);case=s['cases'][0];stpath=REPO/case['load_state']['path'];r=json.loads(stpath.read_text())[0];dd,P,_=independent(np.array(r['state']),r['mesh']);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);D=P-[0,.020];u=D/np.linalg.norm(D);k=.01125/np.linalg.norm(D);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;direction=(Q-P)/np.linalg.norm(Q-P)
 def full(v):return np.array([v[0],0,v[1]])
 def w(q,f):return np.r_[f,np.cross(np.array(q)-O,f)/10]
 obj=full(R.T@np.array([r['normal_N'],-.1*9.80665/3]));cable=full(R.T@(r['tension_N']*direction));corner=full(np.array(r['corner_force_local_XZ_N']));ext=w([28,0,-104],obj)+w([43,0,-92],cable)-w([49,0,-84],corner);F=ext.copy();B=np.zeros(6);minimum=np.inf
 for cell,pressure in zip(p['tab_cells'],case['tab_pressure_MPa']):
  minimum=min(minimum,pressure);ww=w(cell['centroid_mm'],pressure*cell['area_mm2']*np.array(cell['normal_on_Terminal']))
  if cell['owner']=='F0_TERMINAL_FRONT':F+=ww
  else:B+=ww
 J=np.zeros(6)
 for cell,pressure in zip(p['exact_clipped_interface_cells'],case['interface_compression_MPa']):minimum=min(minimum,pressure);J+=w(cell['centroid_mm'],pressure*cell['area_mm2']*np.array(cell['normal_on_Back']))
 for bolt,tension in zip(p['conditional_axial_bolt_connectors'],case['bolt_axial_tension_N']):minimum=min(minimum,tension);J+=w(bolt['axis_point_mm'],tension*np.array(bolt['force_on_Back_per_N']))
 front=F-J;back=B+J;whole=F+B;res=max(float(abs(q).max()) for q in [front,back,whole]);checks=dict(actual_40state_accepted=bool(r['conditional_active_branch_accepted']),external_wrench_reproduced=float(abs(ext-case['external_wrench_N_10Nmm']).max())<1e-12,all_six_wrench_each_half=res<1e-8,nonnegative_pressures_and_tension=minimum>=0,negative_control_omit_PET_corner=float(abs(whole+w([49,0,-84],corner)).max())>1e-8,negative_control_1N_imbalance=float(abs(whole+np.array([1,0,0,0,0,0])).max())>1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_CHANGED_TERMINAL_LOCAL40_INDEPENDENT_SIX_WRENCH_ALLOCATION_NOT_ELASTIC_CAPACITY',candidate_reference=s['candidate_reference'],source=ref(src/'summary.json'),verifier=ref(out/'verifier.py'),ports=ref(src/'ports.json'),load_state=ref(stpath),checks=checks,maximum_independent_rigid_residual_N_10Nmm=res,independent_front_wrench_N_10Nmm=front.tolist(),independent_back_wrench_N_10Nmm=back.tolist(),independent_whole_wrench_N_10Nmm=whole.tolist(),maximum_cell_pressure_reference_MPa=case['maximum_cell_pressure_MPa'],conditional_bolt_axial_tension_N=case['bolt_axial_tension_N'],installed_clamp_N=None,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Nonnegative finite actual area traction/conditionalbolt allocation, not real preload/jointconstitutivecapacity or elasticstress. Newguard3Dposition/stiffness/strength and continuousallbodyloadpath notqualified.','Object/cable/PETcorner forces fromactual40localreduction withidealRoot/rigidTerminal/typicalmaterials/mu.4 andhypothetical100g3wayshare. CapturedRailcontact transfers throughRail; it is not anextraexternalforceonFront.','No6DOFwrenchclosure/actual3Finger/release/energy/mesh/time orhardwareclaim.']));print(json.dumps(dict(checks=checks,residual=res)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
