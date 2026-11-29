"""Independent product-wrench pullback of new cable load onto actual14DOF carrier.
Tests whether existing bearing reactions can carry finite-bend loads at saved pose.
Does not impose a pointcouple or silently add new support constraints.
"""
import json,sys,shutil
import numpy as np
from scipy.optimize import nnls
from scipy.integrate import simpson
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_cable111b import solve,CP,TASK
from primary_carrier_potential110 import Model,derivative
from primary_islands92c import stop
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated/primaryP1_finitecable111b/summary.json';s=json.loads(src.read_text());rows=[]
for row in s['rows']:
 stop();deg=row['command_deg'];m=Model(f'primaryP1_currentgeometry110_{deg}');c=json.loads((ROOT/'validation/integrated'/f'primaryP1_currentgeometry110_{deg}'/'carrier.json').read_text());x=np.array(c['unknowns']);m.T=row['source_tension_N'];geom=m.geometry(x);E,Q=geom[4:6];assert np.linalg.norm(E-row['E_mm'])<1e-9
 J=derivative(lambda z:m.geometry(z)[4],x);JR=derivative(lambda z:m.geometry(z)[3][2],x);R=geom[3][2];A=np.einsum('abi,cb->aci',JR,R);Jomega=np.array([A[2,1],A[0,2],A[1,0]])
 dF=np.array(row['terminal_force_change_N']);M=np.array(row['moment_on_terminal_Nmm']);dg=-J.T@dF-Jomega.T@M;g=m.constraints(x);CJ=derivative(m.constraints,x);active=np.array(c['active_constraints']);oldgrad=derivative(m.potential,x);grad=oldgrad+dg;lam,err=nnls(CJ[active].T,grad,maxiter=3000,atol=1e-14);res=grad-CJ[active].T@lam
 xyz=np.load(REPO/row['curve']['path'])['curve_mm'];mu=row['linear_mass_kg_per_mm'];L=row['length_mm'];weight=np.array([0,0,-9.80665*mu*L]);gravM=simpson(np.cross(xyz-xyz[0],[0,0,-9.80665*mu]),x=np.linspace(0,L,len(xyz)),axis=0)
 f=np.array(row['force_on_terminal_N']);fd=np.array(row['force_on_drum_N']);md=np.array(row['moment_on_drum_Nmm']);forceerr=-f-fd+weight;momenterr=-M-md+np.cross(Q-E,-fd)+gravM
 hi=solve(E,Q,np.array(row['tangent0']),np.array(row['tangent1']),m.T,row['EI_Nmm2'],mu,tol=1e-10);hi.pop('tangents');curveerr=np.linalg.norm(np.array(hi.pop('curve_mm'))-xyz,axis=1).max();forceconv=np.linalg.norm(np.array(hi['force_on_terminal_N'])-f);momentconv=np.linalg.norm(np.array(hi['moment_on_terminal_Nmm'])-M)
 rows.append(dict(command_deg=deg,case=row['case'],candidate_reference=ref(CP),all14rows=True,old_constraint_gaps=g.tolist(),old_active_constraints=active.tolist(),old_gradient_Nmm=oldgrad.tolist(),finite_cable_virtual_work_correction_Nmm=dg.tolist(),new_nonnegative_reaction_duals_Nmm=lam.tolist(),new_stationarity_residual_Nmm=res.tolist(),max_stationarity_Nmm=float(abs(res).max()),original_stationarity_criterion_Nmm=1e-8,stationarity_pass=bool(abs(res).max()<1e-8),free_swivel_gradient_correction_Nmm=float(dg[12]),independent_segment_force_error_N=float(abs(forceerr).max()),independent_segment_moment_error_Nmm=float(abs(momenterr).max()),tighter_BVP_max_motion_difference_mm=float(curveerr),tighter_BVP_terminal_force_difference_N=float(forceconv),tighter_BVP_terminal_moment_difference_Nmm=float(momentconv),tighter_BVP_energy_difference_relative=abs(hi['bending_energy_Nmm']/row['bending_energy_Nmm']-1),tighter_BVP_nodes=hi['BVP_nodes'],checks=dict(independent_force=bool(abs(forceerr).max()<1e-8),independent_moment=bool(abs(momenterr).max()<1e-8),tighter_local_force=bool(forceconv<1e-8),tighter_local_moment=bool(momentconv<1e-8))))
 print(deg,row['case'],abs(res).max(),flush=True)
dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CABLE_LOAD_PULLBACK_REJECTS_SAVED_CARRIER_EQUILIBRIUM',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source=ref(src),dependencies=[ref(ROOT/'scripts/primary_finite_cable111b.py'),ref(ROOT/'scripts/primary_carrier_potential110.py')],rows=rows,accepted_recoupled_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['All14carrier generalizedcoordinates included; nonnegative oldactive bearing reaction ports refitted, not new force cancelling supports. Differentactive contacts/newpose may restore equilibrium only after actual recoupling.','Independent balance/tighter BVP verify only freecable conditional field. This is not product1percentmesh/.1percenttime/history/globalenergy qualification.','Moment transfer beyond nipple and into actualstem/swage/carrier still needs finishedpart stress/sourceallowables; terminalnut gravity path remains unresolved.']))
