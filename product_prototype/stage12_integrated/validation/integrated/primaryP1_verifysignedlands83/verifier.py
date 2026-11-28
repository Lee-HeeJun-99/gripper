"""Independent physical-unit sums for actual finite traction allocations.
Keep rigid conditional equilibrium, pressure discretization and elasticity separate.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_module_design import route

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_splitlands83b/definition.json';cad=json.loads(cp.read_text())
 assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());results=[]
 for n in [4,8,16]:
  source=ROOT/'validation/integrated'/f'primaryP1_signedlands83d_n{n}/summary.json';d=json.loads(source.read_text());assert d['candidate_reference']==ref(cp);pp=REPO/d['ports']['path'];assert sha(pp)==d['ports']['SHA256'];ports=json.loads(pp.read_text());cells=ports['tab_cells'];seats=ports['exact_clipped_interface_cells'];bolts=ports['conditional_axial_bolt_connectors'];origin=np.array([50.4,0,-97.5]);rows=[]
  def add(W,point,force):
   W[:3]+=force;W[3:]+=np.cross(np.array(point)-origin,force)
  for case in d['cases']:
   assert case['coupled_rigid_traction_feasible'];wf=np.zeros(6);wb=np.zeros(6);add(wf,[28,0,-104],np.array([case['N_N'],0,-case['gravity_share_N']]));add(wf,route(0)['P'],case['tendon_N']*route(0)['t']);minpressure=min(case['tab_pressure_MPa']+case['interface_compression_MPa']);minbolt=min(case['bolt_axial_tension_N'])
   for p,q in zip(case['tab_pressure_MPa'],cells):add(wf if q['owner']=='F0_TERMINAL_FRONT' else wb,q['centroid_mm'],p*q['area_mm2']*np.array(q['normal_on_Terminal']))
   for p,q in zip(case['interface_compression_MPa'],seats):
    f=p*q['area_mm2']*np.array(q['normal_on_Back']);add(wb,q['centroid_mm'],f);add(wf,q['centroid_mm'],-f)
   for f,q in zip(case['bolt_axial_tension_N'],bolts):
    v=f*np.array(q['force_on_Back_per_N']);add(wb,q['axis_point_mm'],v);add(wf,q['axis_point_mm'],-v)
   res=max(float(abs(wf).max()),float(abs(wb).max()));rows.append(dict(label=case['label'],Front_residual_N_Nmm=wf.tolist(),Back_residual_N_Nmm=wb.tolist(),maximum_absolute_force_or_moment=res,positive_pressures=bool(minpressure>=-1e-9),positive_tension=bool(minbolt>=-1e-9),force_and_moment_below_1e8=bool(res<1e-8),maximum_cell_pressure_MPa=case['maximum_cell_pressure_MPa'],total_bolt_tension_N=sum(case['bolt_axial_tension_N'])))
  results.append(dict(subdivision=n,source=ref(source),rows=rows))
 comparisons=[]
 for a,b in [(results[0],results[1]),(results[1],results[2]),(results[0],results[2])]:
  comparisons.append(dict(subdivisions=[a['subdivision'],b['subdivision']],rows=[dict(label=x['label'],pressure_relative_change=abs(x['maximum_cell_pressure_MPa']-y['maximum_cell_pressure_MPa'])/max(abs(y['maximum_cell_pressure_MPa']),1e-30),bolt_total_relative_change=abs(x['total_bolt_tension_N']-y['total_bolt_tension_N'])/max(abs(y['total_bolt_tension_N']),1e-30)) for x,y in zip(a['rows'],b['rows'])]))
 assert all(all(r['positive_pressures'] and r['positive_tension'] and r['force_and_moment_below_1e8'] for r in a['rows']) for a in results)
 inventory=ROOT/'validation/integrated/primaryP1_splitlandsinterface83/summary.json';ii=json.loads(inventory.read_text());assert ii['candidate_reference']==ref(cp);upper=sum(q['area_mm2'] for q in ii['rows'] if q['plane_mm']==50.5);assert abs(upper-8)<1e-8
 dump(out/'summary.json',dict(status='ACTUAL_SPLIT_LAND_CONDITIONAL_WRENCH_SUMS_VERIFIED_NOT_OPERATING_OR_CAPACITY',task_id='goal_primary_capture82a_bearing_lips_and_admissible_load83',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),dependencies=[ref(ROOT/'scripts/primary_module_design.py')],independent_physical_unit_results=results,pressure_discretization_contrasts=comparisons,actual_new_upper_split_seat_area_mm2=upper,actual_interface_inventory=ref(inventory),actual_operating_equilibria=0,pressure_or_capacity_qualified=False,mesh_qualified=False,global_energy_qualified=False,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Sums independently reconstruct physical N and Nmm without using producer wrench columns or moment scaling. Conditional rigid tractions and axial connectors only, no body selfgravity/preload/compliance/thread/source minima.','Pressure and bolt total contrasts change with allocation cells; they do not certify elastic/contact spatial convergence or actual pressure. Individual bolt allocations may be nonunique.','No 100g actual single-module or three Finger operating equilibrium; forcecuts from rejected contact states are not adopted.']))
 print(json.dumps(dict(upper_seat_area_mm2=upper,max_residual=max(r['maximum_absolute_force_or_moment'] for a in results for r in a['rows']))),flush=True);return 0
if __name__=='__main__':sys.exit(main(sys.argv[1]))
