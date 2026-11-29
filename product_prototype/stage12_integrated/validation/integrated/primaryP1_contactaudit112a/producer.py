"""Independent real-difference virtual work and complete cable wrench cuts.
No invented reaction for the remaining actual product equilibrium residual.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_drum_contact112c import Cable,CP,TASK
from primary_carrier_potential110 import Model
from primary_islands92c import stop
from verify_bend_carrier111 import diff
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');rows=[]
for name in ['primaryP1_drumcontact112c_72slip','primaryP1_drumcontact112c_144slip']:
 src=ROOT/'validation/integrated'/name;d=json.loads((src/'summary.json').read_text());m=Cable(d['mesh_edges'],d['case'],d['rotor_offset_rad']);s=np.load(src/'solution.npz');p=s['points_mm'];x=p[m.free].ravel();lam=s['lambda_length'];active=s['active_contact_edges'];dual=s['contact_dual_N'];grad=diff(lambda z:np.array(m.energy(z)),x,2e-4);J=diff(m.eq,x,2e-4);G=diff(m.gap,x,2e-4);rr=grad+J.T@lam-G[active].T@dual;analytic=m.energy(x,True)[1][m.free].ravel();rotorport=d['ports'][0];A=np.array(rotorport['origin_mm']);FA=np.array(rotorport['force_on_cable_N']);MA=np.array(rotorport['moment_on_cable_Nmm']);drum_wrench_on_cable=np.r_[FA+np.array(d['contact_force_on_cable_N']),np.cross(A-m.C,FA)+MA+np.array(d['contact_moment_on_cable_Nmm'])];F=-np.array(d['ports'][1]['force_on_cable_N']);M=-np.array(d['ports'][1]['moment_on_cable_Nmm']);model=Model('primaryP1_bendrod111_50slip');c=json.loads((model.src.parent/'carrier.json').read_text());xx=np.array(c['unknowns']);pose=np.r_[model.P0,float(np.arctan2(model.R[0,2],model.R[0,0]))];z=np.r_[xx,pose];geom=lambda zz:model.geometry(zz[:14],pose=zz[14:]);rot=np.array(c['rotations'][2]);JE=diff(lambda zz:geom(zz)[4],z);JR=diff(lambda zz:geom(zz)[3][2],z);WW=np.einsum('abi,cb->aci',JR,rot);Jw=np.array([WW[2,1],WW[0,2],WW[1,0]]);g18=-JE.T@F-Jw.T@M
 for i,parts in enumerate(model.groups):
  for body in parts:
   def point(zz):
    gg=geom(zz);return gg[2][i]+gg[3][i]@(np.array(body['centroid_mm'])-model.nom)
   f=np.array([0.,0.,-9.80665*body['conditional_mass_kg']]);g18-=diff(point,z).T@f
 oldJ=diff(model.constraints,xx);oldactive=np.array(c['active_constraints']);oldlambda=np.array(c['dual_Nmm']);carrierres=g18[:14]-oldJ[oldactive].T@oldlambda
 rows.append(dict(source=ref(src/'summary.json'),mesh_edges=m.n,checks=dict(independent_energy_gradient=bool(max(abs(grad-analytic))<1e-8),independent_KKT=bool(max(abs(rr))<1e-8),actual_saved_carrier_equilibrium=bool(max(abs(carrierres))<1e-8)),independent_energy_gradient_error_N=float(max(abs(grad-analytic))),independent_KKT_residual_N=float(max(abs(rr))),drum_whole_cable_wrench_on_cable_N_Nmm=drum_wrench_on_cable.tolist(),required_motor_only_cable_torque_Nm=float(drum_wrench_on_cable[4]/1000),new_terminal_wrench_on_product_N_Nmm=np.r_[F,M].tolist(),actual_held_product_all18_virtual_work_gradient_N_Nmm=g18.tolist(),actual_saved_carrier14_stationarity_Nmm=carrierres.tolist(),actual_saved_carrier_max_residual_Nmm=float(max(abs(carrierres))),whole_force_balance_error_N=d['force_balance_error_N'],whole_moment_balance_error_Nmm=d['moment_balance_error_Nmm']))
meshes=[]
for name in ['primaryP1_drumcontact112c_72slip','primaryP1_drumcontact112c_144slip','primaryP1_drumcontact112c_288slip']:
 pth=ROOT/'validation/integrated'/name/'summary.json'
 if pth.exists():
  d=json.loads(pth.read_text());meshes.append(dict(mesh=d['mesh_edges'],source=ref(pth),terminal_force_N=d['ports'][1]['force_on_cable_N'],terminal_moment_Nmm=d['ports'][1]['moment_on_cable_Nmm'],solver_checks=d['checks']))
pairs=[]
for a,b in zip(meshes,meshes[1:]):
 F=np.linalg.norm(np.array(a['terminal_force_N'])-b['terminal_force_N'])/np.linalg.norm(b['terminal_force_N']);M=np.linalg.norm(np.array(a['terminal_moment_Nmm'])-b['terminal_moment_Nmm'])/np.linalg.norm(b['terminal_moment_Nmm']);pairs.append(dict(coarse=a['mesh'],fine=b['mesh'],relative_force_change=float(F),relative_moment_change=float(M),unchanged_one_percent_pass=bool(max(F,M)<.01)))
smooth=json.loads((ROOT/'validation/integrated/primaryP1_smoothdrum112b/summary.json').read_text());drive=json.loads((ROOT/'validation/integrated/primaryP1_smoothdrive112c/summary.json').read_text());dump(out/'summary.json',dict(status='ACTUAL_P1_WHOLE_DRUM_CONTACT_INDEPENDENT_KKT_WRENCH_AND18ROW_PRODUCT_LOAD_REJECTION',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),rows=rows,mesh_contrasts=meshes,mesh_pairs=pairs,smooth_planar_contact=ref(ROOT/'validation/integrated/primaryP1_smoothdrum112b/summary.json'),smooth_terminal_traction_N=float(np.linalg.norm(smooth['ports'][1]['force_on_cable_N'])),smooth_take_up=ref(ROOT/'validation/integrated/primaryP1_smoothdrive112c/summary.json'),take_up_offset_rad=drive['rotor_offset_rad'],take_up_target_N=drive['requested_target_N'],take_up_reached=drive['reached_requested_target'],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Independent fivepoint real differences check actualdiscreteenergy/length/contactstationarity. Savedcarrier/rod generalizedresidual is reported, never cancelled by fictitious supports.','Whole cable drumwrench sums actualnipple force+moment and distributedradial contact. Excludes rotor/hostgravity and elastic support reactions, so not fullmotorrating or productforceclosure.','SmoothplanarBVP demonstrates continuumcontact/curvature and takeupmechanism, not full3D equilibrium. New takeup changes loadvectors/torques and requires actual sameproduct recoupling before continuousstroke/strength.','No adjacentmesh-only, closureidentity or localstationarity can certify time/history/globalenergy/Stage1/final3Finger/all22.']))
print(json.dumps(dict(rows=[dict(mesh=r['mesh_edges'],checks=r['checks'],held_carrier_residual=r['actual_saved_carrier_max_residual_Nmm']) for r in rows],mesh_pairs=pairs)),flush=True)
