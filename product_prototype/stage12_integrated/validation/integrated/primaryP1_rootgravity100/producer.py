"""Actual P1 distal material inventory gravity -> original standard M3 necessary wrench connector."""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');base=ROOT/'validation/integrated/primaryP1_mass100b';mass=json.loads((base/'mass_coefficients.json').read_text());loadp=ROOT/'validation/integrated/primaryP1_nestedloadchain99a/loadchain.json';L=json.loads(loadp.read_text());rows=[r for r in mass['parts'] if r['role']=='product' and (r['part_ID'] in ['F0_SKIN','F0_RAIL_L','F0_RAIL_R'] or r['part_ID'].startswith(('F0_TERMINAL','F0_SWIVEL','F0_TIP_')))];o=np.array(L['root_origin_mm']);A=np.array([np.r_[f,np.cross(np.array(p)-o,f)] for p,f in zip(L['support_points_mm'],L['support_directions'])]).T;cases=[]
 for rho in [1000.,2700.,7850.]:
  for g in [[0,0,-9.80665],[9.80665,0,0],[0,9.80665,0]]:
   grav=sum((np.r_[r['volume_mm3']*1e-9*rho*np.array(g),np.cross(np.array(r['centroid_mm'])-o,r['volume_mm3']*1e-9*rho*np.array(g))] for r in rows),np.zeros(6));w=np.array(L['Root_applied_N_Nmm'])+grav;lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-w,bounds=(0,None),method='highs');assert lp.success;maxima=[]
   for i in [4,5]:
    cost=np.zeros(A.shape[1]);cost[i]=-1;p=linprog(cost,A_eq=A,b_eq=-w,bounds=(0,None),method='highs');maxima.append(p.status)
   cases.append(dict(uniform_test_density_kg_m3=rho,gravity_m_s2=g,nominal_distal_mass_kg=sum(r['volume_mm3'] for r in rows)*rho*1e-9,gravity_N_Nmm=grav.tolist(),Root_total_N_Nmm=w.tolist(),necessary_minimum_allocation_N=lp.x.tolist(),wrench_residual=float(abs(A@lp.x+w).max()),maximum_bolt_force_LP_status=maxima,retained_preload_capacity_qualified=False))
 checks=dict(all_nine_necessary_wrenches_close=max(r['wrench_residual'] for r in cases)<1e-8,all_axial_maxima_still_unbounded=all(r['maximum_bolt_force_LP_status']==[3,3] for r in cases))
 dump(out/'cases.json',cases);dump(out/'summary.json',dict(status='ACTUAL_DISTAL_STEP_SELFWEIGHT_SENSITIVITY_ROOT_M3_NECESSARY_EQUILIBRIUM_NOT_CAPACITY',task_id='goal_primary_relief97a_nested_carrier_contact_release_and_loaded_host100',candidate_reference=ref(ROOT/'cad/exports/primaryP1_relief97a/definition.json'),producer=ref(out/'producer.py'),actual_mass_coefficients=ref(base/'mass_coefficients.json'),prior_actual_loads=ref(loadp),distal_part_IDs=[r['part_ID'] for r in rows],distal_volume_mm3=sum(r['volume_mm3'] for r in rows),cases=ref(out/'cases.json'),checks=checks,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Nominal material inventory sensitivity with uniform hypothetical densities, not measured mass or loaded/deformed centroid. No motor weight applied to Finger Root; motor/productMount path remains separate.','Root cable/contact is actual nonlinear40command from99; gravity not fed back to rod/contact equilibrium. This is a necessary support demand contrast only.','Unbounded connector axial maxima persist: no verified retained preload/compliance/source allowable. No strength or fullstroke/energy/mesh/time/systemPASS.']))
 print(json.dumps(dict(checks=checks,parts=len(rows),cases=cases)),flush=True)
 return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
