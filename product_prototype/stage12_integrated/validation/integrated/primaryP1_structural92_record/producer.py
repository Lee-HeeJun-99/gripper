"""Actual whole Terminal structural sensitivity and unchanged mesh gate ledger."""
import json,sys,shutil
from baseline_registry import ROOT,ref,dump
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');V=ROOT/'validation/integrated';cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());p1={};p2={};refs=[]
for role in ['old','new']:
 p1[role]=[]
 for h in ['2','1','05']:
  src=V/f'primaryP1_front92_{role}_h{h}'/'summary.json';d=json.loads(src.read_text());refs.append(ref(src));r=d['rows'][0];p1[role].append(dict(h_mm=d['h_mm'],nodes=d['nodes'],tetra=d['tetra'],checks=r['checks'],compliance_mm_N=r['normal_work_compliance_mm_N'],maximum_displacement_mm=r['maximum_displacement_mm'],peak_vonMises_MPa=r['max_element_vonMises_MPa']))
for h in ['2','1','05']:
 src=V/f'primaryP1_front92_P2_h{h}'/'summary.json'
 if src.exists():
  d=json.loads(src.read_text());refs.append(ref(src));p2[h]=dict(h_mm=d['h_mm'],nodes=d['nodes'],tetra=d['tetra'],checks=d['checks'],compliance_mm_N=d['normal_work_compliance_mm_N'],maximum_displacement_mm=d['maximum_displacement_mm'],peak_vonMises_MPa=d['max_element_vonMises_MPa'])
compare=[]
for a,b in zip(p1['old'],p1['new']):compare.append(dict(h_mm=a['h_mm'],same_load_material_ports=True,compliance_reduction_reference_only=1-b['compliance_mm_N']/a['compliance_mm_N'],old_compliance_mm_N=a['compliance_mm_N'],new_compliance_mm_N=b['compliance_mm_N']))
def pairs(rows):
 ans=[]
 for a,b in zip(rows[:-1],rows[1:]):
  rel={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['compliance_mm_N','maximum_displacement_mm','peak_vonMises_MPa']};ans.append(dict(h_mm=[a['h_mm'],b['h_mm']],relative=rel,below_original_1percent={k:v<=.01 for k,v in rel.items()},all_observables_below_1percent=all(v<=.01 for v in rel.values())))
 return ans
execution=V/'primary92_frontP2_h05_execution/execution.json';ex=json.loads(execution.read_text());assert ex['reaped'];pp=list(p2.values());dump(out/'summary.json',dict(status='ACTUAL_WHOLE_P1_TERMINAL_OUTBOARD_RIB_STRUCTURAL_REFERENCE_AND_MESH_GATE_NOT_RELEASE',task_id='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92',candidate_reference=ref(cp),producer=ref(out/'producer.py'),actual_ribs=D['actual_gussets'],added_actual_material_mm3=D['front_volume_change_mm3'],actual_full_Front_STEP=D['part_references']['F0_TERMINAL_FRONT'],source_summaries=refs,prescribed_guard_normal_N=1,traction_areas_mm2=[26,26,16,16],physical_fixed_DOF=0,neutral_rigid_gauges=6,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,actual_material_minimum=None,P1_whole_body=p1,P2_whole_body=p2,same_mesh_scale_design_comparisons=compare,P1_mesh_pairs={k:pairs(v) for k,v in p1.items()},P2_mesh_pairs=pairs(pp),finest_P2_execution=ref(execution),finest_P2_complete='05' in p2,whole_system_energy_closure=None,time_convergence=None,accepted_actual_operating_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Finite changed actual full Front, not a coupon. Same positive finite1N normal surface tractions with opposing actual Railtab seats; sixwrench balance and independent element stress/force/energy checks.','Only a prescribed normal branch. No actual26/40 load adoption, PETcorner/axle/cable/preload coupling or continuum pressure upperbound.','Observed compliance reduction on independent finite meshes is conditional, not a converged continuum improvement or a strength rating. Sharp notch/port peak, source minimum, process/cutterradius and mesh1percent remain gates.','Elastic strain/work identity applies to this Neumann reference only, NEVER global storedenergy closure or time certificate.','RigidTerminal local rod model has not yet coupled these actual displacements to contact/bolt/Root/Motor/host laws. All22 system gates unqualified.']))
print(json.dumps(dict(P1_design=compare,P2_mesh_pairs=pairs(pp),finest_complete='05' in p2)),flush=True)
