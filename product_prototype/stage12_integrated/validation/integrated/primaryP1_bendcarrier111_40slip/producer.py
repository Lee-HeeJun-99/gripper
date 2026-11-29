"""Actual P1 carrier14DOF/endmoment coupling at held current64element rod pose.
Existing physical endpoint contact inequalities; no invented support or new rod law.
Drumclamp couple is measured and rejected as complete product equilibrium.
"""
import json,sys,shutil,time
import numpy as np
from scipy.optimize import root,nnls
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_cable111b import solve,CP,TASK
from primary_carrier_potential110 import Model,derivative
from primary_module_design import route
from primary_islands92c import stop

def main(tag,deg,label):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');m=Model(f'primaryP1_currentgeometry110_{deg}');src=ROOT/'validation/integrated'/f'primaryP1_currentgeometry110_{deg}'/'carrier.json';c=json.loads(src.read_text());x0=np.array(c['unknowns']);active=np.array(c['active_constraints']);mu=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE')['conditional_mass_kg']/(route(0)['free']+6);EI=49*193000*np.pi*(.5/9)**4/64 if label=='slip' else 193000*np.pi*.5**4/64
 calls=0;last={}
 def evaluate(x):
  nonlocal calls,last
  stop();calls+=1;geom=m.geometry(x);R=geom[3][2];E,Q=geom[4:6];t0=R@m.t0;rad=Q-[0,0,20];t1=np.cross([0,1,0],rad);t1/=np.linalg.norm(t1);d=(Q-E)/np.linalg.norm(Q-E)
  if t1@d<0:t1=-t1
  field=solve(E,Q,t0,t1,m.T,EI,mu);J=derivative(lambda z:m.geometry(z)[4],x);JR=derivative(lambda z:m.geometry(z)[3][2],x);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);F=np.array(field['force_on_terminal_N']);M=np.array(field['moment_on_terminal_Nmm']);deltaF=F-m.T*d;grad=derivative(m.potential,x)-J.T@deltaF-Jw.T@M;last=dict(field=field,geom=geom,grad=grad);return grad
 def fun(z):
  x=z[:14];grad=evaluate(x);J=derivative(m.constraints,x);return np.r_[(grad-J[active].T@z[14:])/1e-3,m.constraints(x)[active]]
 grad=evaluate(x0);J=derivative(m.constraints,x0);lam=nnls(J[active].T,grad,maxiter=3000,atol=1e-14)[0];sol=root(fun,np.r_[x0,lam],tol=1e-10,options={'maxfev':350});z=sol.x;rr=fun(z);x=z[:14];field=last['field'];geom=last['geom'];sh,sl,centers,rots,E,Q,free=geom;g=m.constraints(x);res=rr[:14]*1e-3;field.pop('tangents');xyz=field.pop('curve_mm');np.savez_compressed(out/'curve.npz',curve_mm=xyz);dump(out/'cable_field.json',field)
 c.update(unknowns=x.tolist(),cumulative_shift_XZ_mm=sh.tolist(),cumulative_centerline_slope=sl.tolist(),common_axial_translation_mm=float(.05*x[13]),absolute_swivel_angle_rad=float(x[12]),centers_mm=[p.tolist() for p in centers],rotations=[r.tolist() for r in rots],exit_mm=E.tolist(),drum_contact_mm=Q.tolist(),cable_force_N=field['force_on_terminal_N'],cable_end_moment_Nmm=field['moment_on_terminal_Nmm'],free_length_mm=float(free+field['extra_length_mm']),active_constraints=active.tolist(),dual_Nmm=z[14:].tolist(),gaps=g.tolist(),generalized_stationarity_residual_Nmm=res.tolist(),finite_bending_field=ref(out/'cable_field.json'),rod_pose_held_fixed=True,EI_case=label,whole_product_equilibrium=False)
 dump(out/'carrier.json',c);shutil.copyfile(m.src,out/'cases.json');checks=dict(solver=bool(sol.success),all14rows=True,finite_cable_endmoment_included=True,all_physical_carrier_gaps=bool(g.min()>=-1e-9),nonnegative_duals=bool(z[14:].min()>=0),carrier_stationarity=bool(abs(res).max()<1e-8),complementarity=bool(abs(g[active]*z[14:]).max()<1e-8),free_cable_force_balance=field['force_balance_error_N']<1e-8,free_cable_moment_balance=field['moment_balance_error_Nmm']<1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CABLE_AND14DOF_CARRIER_RECOUPLED_HELD_ROD_AND_ARTIFICIAL_DRUM_CLAMP_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_carrier=ref(src),source_rod=ref(m.src),dependencies=[ref(ROOT/'scripts/primary_finite_cable111b.py'),ref(ROOT/'scripts/primary_carrier_potential110.py')],command_deg=int(deg),case=label,EI_Nmm2=EI,carrier=ref(out/'carrier.json'),cable_field=ref(out/'cable_field.json'),curve=ref(out/'curve.npz'),checks=checks,root_message=str(sol.message),root_nfev=int(sol.nfev),BVP_calls=calls,stationarity_Nmm=float(abs(res).max()),old_swivel_rad=float(x0[12]),new_swivel_rad=float(x[12]),swivel_change_rad=float(x[12]-x0[12]),terminal_force_N=field['force_on_terminal_N'],terminal_moment_Nmm=field['moment_on_terminal_Nmm'],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Carrier reaction complementarity/full14row finiteforce+moment balance at held rod pose. Actual rod/PET/root/frame has NOT been reequilibrated to new cable traction/moment.','Finite rod at drum is artificially tangentclamped; returned drum moment/curvature mismatch is unprovided. This contrast does NOT qualify continuous loadpath or finished cable.','Source EI/metalfill/swage retention/bolt threadweight/physical masses/protection and all22gates remain unqualified. No local result may replace mesh/time/history/globalenergy/Stage1/3Finger.']))
 print(dict(checks=checks,nfev=sol.nfev,swivel_change=x[12]-x0[12]),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
