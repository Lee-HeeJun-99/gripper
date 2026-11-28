"""Same P1 finite-strip displacement drive under explicit terminal normal load.
Conditional actual-part reduction, not a physical grasp or surface certificate.
"""
import sys,json,shutil
from pathlib import Path
import numpy as np
from scipy.optimize import minimize,lsq_linear,root
from scipy.linalg import qr
from scipy.optimize._numdiff import approx_derivative
from baseline_registry import ROOT,REPO,ref,sha,dump
import primary_finger_equilibrium_v7 as m
import primary_finger_tangent_v7 as t
from primary_module_design import route

def main(tag,n):
 assert not (ROOT/'runtime/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 facepath=ROOT/'validation/integrated/primaryP1_contactface78d/summary.json';face=json.loads(facepath.read_text())['selected_face'];offset=np.array(face['Rail_tip_relative_XZ_m'])
 original_state=m.state;original_terminal=t.terminal
 def contact_state(v,n):
  z=list(original_state(v,n));z[8]=z[0][-1]+z[6]@offset;return tuple(z)
 def contact_terminal(v,n):
  z=list(original_terminal(v,n));z[7]=z[0][3][-1]+z[2]@offset;J=z[4].copy();J[:,n-1]+=z[3]@offset;z[8]=J;return tuple(z)
 m.state=contact_state;t.terminal=contact_terminal
 dump(out/'contact_port_contract.json',dict(source=ref(facepath),actual_finite_patches=face['finite_patches'],force_model='World+X deadtraction shared equally on actualtwo10mm2 x40pads; rigidTerminal reduction. Area-centroid resultantexactforuniformtractions onthisrigidpart,notactualpressuredistribution.',friction_rule='Currentcompressiveprojection=Ncos(theta),tangent=Nabs(sin(theta));rejectmu.4branchwhenabs(tan(theta))>.4. The100g/3/.4worldXforceislegacycontrast,notnewphysicalnormaldemand.',actual_normal_contact_model=False,object_contact_equilibrium=False))
 cp=ROOT/'cad/exports/primaryP1_standard77a/definition.json';d=json.loads(cp.read_text())
 assert len(d['part_references'])==90
 assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values())
 old=json.loads((ROOT/'cad/exports/primaryP1_open9/summary.json').read_text())
 flex=['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_SWIVEL_AXLE']
 assert all(d['part_references'][k]==old['part_references'][k] for k in flex)
 sources=[Path(__file__),Path(m.__file__),Path(t.__file__),ROOT/'scripts/rod_point_jacobian.py',ROOT/'scripts/primary_module_design.py',ROOT.parent/'stage2_load_transfer/scripts/finger_structure.py',facepath]
 facts=json.loads((ROOT/'models/standard_drive/batch6_sources1/reviewed.json').read_text())
 dump(out/'inputs.json',dict(candidate=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(p) for p in sources],part_references=d['part_references'],unchanged_flexible_parts=flex,normal_force_N=.1*9.80665/(3*.4),mesh=n,criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,mesh=.01,time=.001),assumptions=['Actual77mm two-Rail/86.2mm PET finite arc model and terminal offset reused unchanged from v7.','Root ideal clamp and rigid circular Motor cut; no physical Mount stiffness imposed.','Constant world +X terminal force is an explicit conditional contact-normal branch. No object surface/friction equilibrium or actual100g grasp.','Cable displacement set from original geometric0..60degree stroke; actual angles are solved, not prescribed.','Typical elastic moduli only; gravity/friction/drive loss/preload/duty/inertia/protected peak unknown.']))
 N=.1*9.80665/(3*.4);v=np.zeros(4*n);f0=m.state(v,n)[-1];base=route(0)['free'];rows=[]
 stall=facts['motor']['extrapolated_stall_torque_kgcm']*.0980665
 weights=1/np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 for deg in range(0,61,10):
  assert not (ROOT/'runtime/STOP').exists()
  stroke=(base-route(deg)['free'])*.001;target=f0-stroke
  def grad(x):return t.gradient(x,n,0,m.E_RAIL,m.E_PET,m.width)-N*t.terminal(x,n)[8][0]
  def cablegrad(x):return -t.terminal(x,n)[9]@t.terminal(x,n)[6]
  def objective(x):return (m.energy(x,n,0)[0]-N*m.state(x,n)[8][0])/m.US
  history=[]
  m.EXTRA_POINTS=[];t.EXTRA_POINTS=[]
  for exchange in range(4):
   m.EXTRA_POINTS=sorted(set(m.EXTRA_POINTS+m.feature_stations(v,n)));t.EXTRA_POINTS=m.EXTRA_POINTS.copy()
   sol=minimize(objective,v,jac=lambda x:grad(x)/m.US,method='SLSQP',bounds=[(-1.4,1.4)]*n+[(-100,100)]*n+[(-1.4,1.4)]*n+[(-100,100)]*n,constraints=[dict(type='ineq',fun=lambda x:m.constraints(x,n,None)[0]/m.GS,jac=lambda x:t.constraints_jac(x,n,None)/m.GS),dict(type='eq',fun=lambda x:(m.state(x,n)[-1]-target)/m.GS,jac=lambda x:cablegrad(x)/m.GS)],options=dict(ftol=1e-13,maxiter=220))
   v=sol.x;dense,labels=m.constraints(v,n,None,24);history.append(dict(success=bool(sol.success),message=str(sol.message),iterations=int(sol.nit),minimum_dense_gap_m=float(dense.min())))
   if dense.min()>=-1e-12:break
   m.EXTRA_POINTS=sorted(set(m.EXTRA_POINTS+[labels[int(dense.argmin())][1]]))
  # Same local active-equality Newton mechanism as v7 polish, extended only
  # for prescribed cable displacement and the declared terminal force.
  # QR proposes an equality search; final recovery uses ALL original rows.
  g,labels=m.constraints(v,n,None);J=t.constraints_jac(v,n,None);cg=cablegrad(v);active=np.flatnonzero(g<1e-8)
  AA=np.column_stack([(J[active]*weights).T,-cg*weights]);ff=lsq_linear(AA,grad(v)*weights,bounds=(np.r_[np.zeros(len(active)),-np.inf],np.full(len(active)+1,np.inf)),tol=1e-13,max_iter=1000)
  ids=active[ff.x[:-1]>1e-10]
  if len(ids):
   projected=J[ids]-np.outer(J[ids]@cg,cg)/(cg@cg)
   _,rr,piv=qr(projected.T,pivoting=True,mode='economic');rank=int(np.sum(abs(np.diag(rr))>1e-10));ids=ids[piv[:rank]]
  def eq(z):
   x=z[:4*n];lam=z[4*n:-1];T=z[-1]
   return np.r_[(grad(x)-t.constraints_jac(x,n,None)[ids].T@lam+cablegrad(x)*T)/1e-4,m.constraints(x,n,None)[0][ids]/m.GS,(m.state(x,n)[-1]-target)/m.GS]
  initial=np.r_[v,np.zeros(len(ids)),ff.x[-1]];pol=root(eq,initial,tol=1e-10)
  trial=pol.x[:4*n];full=m.constraints(trial,n,None)[0]
  adopt=bool(pol.success and full.min()>=-1e-9 and abs(m.state(trial,n)[-1]-target)<1e-9 and np.isfinite(trial).all())
  history.append(dict(method='local_active_equality_Newton',success=bool(pol.success),message=str(pol.message),adopted=adopt,equation_norm=float(np.linalg.norm(eq(pol.x))),all_original_gap_min_m=float(full.min()),search_rows=ids.tolist()))
  if adopt:v=trial
  dense,_=m.constraints(v,n,None,24)
  g,labels=m.constraints(v,n,None);J=t.constraints_jac(v,n,None);cg=cablegrad(v);active=np.flatnonzero(g<1e-8)
  A=np.column_stack([(J[active]*weights).T,-cg*weights]);fit=lsq_linear(A,grad(v)*weights,bounds=(np.r_[np.zeros(len(active)),-np.inf],np.full(len(active)+1,np.inf)),tol=1e-13,max_iter=1000)
  lam=fit.x[:-1];T=float(fit.x[-1]);res=float(np.linalg.norm((grad(v)-J[active].T@lam+cg*T)*weights));ce=float(m.state(v,n)[-1]-target)
  r,p,tr,tp,er,ep,R,P,tip,direction,free=m.state(v,n);F=T*direction;rootF=-(F+[N,0]);rootM=-float(np.cross(P-[.0504,-.007],F)+np.cross(tip-[.0504,-.007],[N,0]));Q=np.array([0,.020])+0 # tangent point reconstructed from cable direction
  Q=P+direction*np.sqrt(np.linalg.norm(P-[0,.020])**2-.01125**2)
  motorF=-F;motorM=float(np.cross(Q-[0,.020],motorF));loop=float(np.cross([.0504,-.007],rootF)+rootM+np.cross([0,.020],motorF)+motorM+np.cross(tip,[N,0]))
  deriv=float(np.max(abs(approx_derivative(lambda x:np.array([m.state(x,n)[-1]]),v,method='3-point').ravel()-cg)))
  accepted=res<1e-8 and dense.min()>=-1e-9 and abs(ce)<1e-9 and T>=0 and max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399
  rows.append(dict(command_angle_deg=deg,stroke_mm=stroke*1000,actual_tip_angle_deg=float(np.degrees(tr[-1])),normal_N=N,tension_N=T,cable_error_m=ce,KKT_force_N=res,minimum_dense_gap_m=float(dense.min()),complementarity_J=float(max(abs(lam*g[active]),default=0)),cable_jacobian_abs_error=deriv,root_force_XZ_N=rootF.tolist(),root_moment_Y_convention_Nm=rootM,motor_force_XZ_N=motorF.tolist(),motor_moment_planar_Nm=motorM,whole_load_loop_moment_Nm=loop,tip_m=tip.tolist(),cable_port_m=P.tolist(),stored_energy_J=m.energy(v,n,0)[0],ideal_current_A=.1+1.5*T*.01125/stall,ideal_available_rpm=310*(1-T*.01125/stall),current_screen_pass=bool(.1+1.5*T*.01125/stall<=.4),conditional_reduced_equilibrium=bool(accepted),optimizer=history,state=v.tolist(),active_multipliers_N=lam.tolist(),active_labels=[labels[i] for i in active]))
  rows[-1].update(actual_contact_face_reference=ref(facepath),actual_contact_Rail_relative_XZ_m=offset.tolist(),contact_worldX_force_N=N,contact_current_compression_N=float(N*np.cos(tr[-1])),contact_current_tangential_N=float(abs(N*np.sin(tr[-1]))),minimum_friction_for_worldX_traction=float(abs(np.tan(tr[-1]))),mu04_contact_cone_pass=bool(np.cos(tr[-1])>0 and abs(np.tan(tr[-1]))<=.4),whole_load_loop_moment_Nm=float(np.cross([.0504,-.007],rootF)+rootM+np.cross([0,.020],-motorF)-motorM+np.cross(tip,[N,0])),cut_convention='Root support-on-Finger; Motor wire-on-body. Wholeloop uses opposite Motor support wrench explicitly.',tip_field_semantics='Actualtwofinitepadarea-centroid resultantposition,NOToriginalterminalbottom')
  dump(out/'cases.json',rows)
 dump(out/'summary.json',dict(status='CONDITIONAL_CONTACT_DRIVE_RESULTS_NOT_RELEASE',task_id='goal_primary_standard77a_fullstroke_contact_drive78',candidate_reference=ref(cp),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),mesh=n,rows=len(rows),conditional_reduced_equilibria=sum(r['conditional_reduced_equilibrium'] for r in rows),failed_rows=sum(not r['conditional_reduced_equilibrium'] for r in rows),current_screen_failures=sum(not r['current_screen_pass'] for r in rows),accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,SOFA_runs=0,limitations=['No finite deformed BRep certificate, fullvolume/mesh/time/globalenergy or physicalcontact normal guarantee.','Normal force is a declared branch, not a friction lower bound. Failed KKT or compressive cable branches must not supply designloads.','RootMotor cuts belong to actual flexible-part reduction; actual compliant90body product equilibrium remains unqualified.']))
 print(json.dumps(dict(rows=len(rows),accepted=sum(r['conditional_reduced_equilibrium'] for r in rows),failed=sum(not r['conditional_reduced_equilibrium'] for r in rows),finiteface_mu04_failures=sum(not r['mu04_contact_cone_pass'] for r in rows))))
 return 0 if all(r['conditional_reduced_equilibrium'] for r in rows) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1],int(sys.argv[2])))
