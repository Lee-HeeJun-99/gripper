"""Actual split P1 assembly: conditional installation preload normal force loop.
Prescribed bolt forces, not installed preload; no operating-state reuse.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_signed_tabs83d import wrench

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';cad=json.loads(cp.read_text());parent=json.loads((REPO/cad['parent']['path']).read_text());assert len(cad['part_references'])==90 and all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values())
 assert all(cad['part_references'][k]==parent['part_references'][k] for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK'])
 connector=ROOT/'validation/integrated/primaryP1_threadconnector84/summary.json';conn=json.loads(connector.read_text());assert conn['candidate_reference']==ref(cp);results=[];sources=[]
 for n in [4,8,16]:
  p=ROOT/'validation/integrated'/('primaryP1_signedlands83d_n'+str(n))/'ports.json';data=json.loads(p.read_text());s=ROOT/'validation/integrated'/('primaryP1_signedlands83d_n'+str(n))/'summary.json';assert json.loads(s.read_text())['candidate_reference']==ref(REPO/cad['parent']['path']);sources += [ref(p),ref(s)]
  cells=data['exact_clipped_interface_cells'];J=np.array([wrench(q['centroid_mm'],np.array([q['area_mm2'],0,0])) for q in cells]).T;lower=np.array([q['centroid_mm'][2]<-90 for q in cells]);A=np.column_stack([np.eye(len(cells)),-np.ones(len(cells))]);obj=np.r_[np.zeros(len(cells)),1.]
  for pre in [5.,10.,25.]:
   bolt=sum(wrench(q['axis_point_mm'],np.array(q['force_on_Back_per_N'])*pre) for q in data['conditional_axial_bolt_connectors']);eq=np.column_stack([J,np.zeros(6)]);fit=linprog(obj,A_ub=A,b_ub=np.zeros(len(cells)),A_eq=eq,b_eq=-bolt,bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});row=dict(subdivision=n,prescribed_each_bolt_tension_N=pre,rigid_preload_loop_feasible=bool(fit.success),message=fit.message)
   if fit.success:
    pressure=fit.x[:-1];forces=[np.array([q['area_mm2']*f,0,0]) for q,f in zip(cells,pressure)];summed=np.sum(forces,axis=0);moment=np.sum([np.cross(q['centroid_mm'],f) for q,f in zip(cells,forces)],axis=0)
    for q in data['conditional_axial_bolt_connectors']:
     F=np.array(q['force_on_Back_per_N'])*pre;summed+=F;moment+=np.cross(q['axis_point_mm'],F)
    residual=max(float(abs(summed).max()),float(abs(moment).max()));lower_force=sum(f[0] for f,l in zip(forces,lower) if l)
    row.update(maximum_required_uniform_cell_pressure_MPa=float(fit.x[-1]),interface_cell_pressures_MPa=pressure.tolist(),lower_seat_compression_N=float(lower_force),upper_seats_compression_N=float(2*pre-lower_force),independent_force_N=summed.tolist(),independent_moment_Nmm=moment.tolist(),max_independent_N_Nmm_residual=residual,independent_equilibrium_below1e8=bool(residual<1e-8),head_mean_normal_pressure_required_MPa=[pre/q['head_projected_area_mm2'] for q in conn['rows']],nut_mean_pressure_required_MPa=[pre/q['nut_bearing_area_mm2'] for q in conn['rows']],nominal_thread_tensile_stress_MPa=pre/5.03)
   neg=linprog(np.zeros(int(lower.sum())),A_eq=J[:,lower],b_eq=-bolt,bounds=(0,None),method='highs');row['negative_control_delete_upper_seats_feasible']=bool(neg.success);results.append(row)
 dump(out/'summary.json',dict(status='ACTUAL_P1_PRESCRIBED_INSTALLATION_PRELOAD_REQUIREMENTS_NOT_CAPACITY',task_id='goal_primary_splitlands83b_admissible_contact_and_joint_bound84',candidate_reference=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts/primary_signed_tabs83d.py')],unchanged_actual_split_surfaces={k:cad['part_references'][k] for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']},exact_surface_cell_sources=sources,connector=ref(connector),cases=results,actual_operating_load_used=False,actual_installed_preload_N=None,actual_preload_law=None,material_allowable_MPa=None,accepted_physical_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['New prescribed installation bolt-tension cases only: minimax rigid pressure allocation over unchanged actual finite upper/lower split seats. It is not elastic contact mesh convergence or a measured torque/preload law.','Uniform circumferential conical-head pressure assumption permits axial requirement conversion; actual local radial wedging/strain and reduced head/thread/material strength remain unqualified.','No rejected Finger/contact load is imported. No frictional tie, bolt bending or arbitrary joint moment is added.','Pressure refinement, source minima, preload uncertainty and operating equilibrium must precede strength/system qualification.']))
 print(json.dumps([{k:v for k,v in q.items() if k not in ['interface_cell_pressures_MPa','message']} for q in results]),flush=True);return 0 if all(q.get('independent_equilibrium_below1e8',False) and not q['negative_control_delete_upper_seats_feasible'] for q in results) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
