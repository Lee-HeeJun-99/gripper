"""Actual P1 guide/drum spatial finite-bending cable contrast, existing cylinder law.
Declared finished length and held source tension, free rotor angle, real nipple outlet.
Six embedded millimetres stay straight; outlet reaction moment is reported.
Inextensible/conditional EI and mass, not source-backed EA/installed capacity.
"""
import sys,json,shutil,time
import numpy as np
from scipy.integrate import solve_bvp,simpson
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
from primary_module_design import Ry,route
TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'

def tangent(a,b):
 ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
 return np.array([cb*ca,sb,cb*sa]),np.array([-cb*sa,np.zeros_like(a),cb*ca]),np.array([-sb*ca,cb,-sb*sa])

def main(tag,source='primaryP1_guidetakeup114c'):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/source;f=json.loads((src/'finite_cable_field.json').read_text());carrier=json.loads((src/'carrier.json').read_text());E=np.array(f['E_mm']);t0=np.array(carrier['rotations'][2])@route(0)['t'];tend=-t0;ae=np.arctan2(tend[2],tend[0]);be=np.arcsin(tend[1]);CI=np.array(f['guide_center_mm']);CD=np.array([0.,0.,20.]);Rd,Ri=11.25,11.5;Ltotal=D['finished_cable_length_mm'];eta_fixed=f['rotor_angle_rad'];EI=49*193000*np.pi*(.5/9)**4/64
 massrow=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_guidemass113a/mass_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');mu=massrow['conditional_mass_kg']/Ltotal;w=np.array([0.,0.,-mu*9.80665]);T=float(json.loads((src/'cases.json').read_text())[0]['tension_N']);QA,QB,QD=[np.array(f[k]) for k in ['guide_incoming_tangent_mm','guide_outgoing_tangent_mm','drum_tangent_mm']];thd=np.arctan2(QD[2]-20,QD[0]);thi=np.arctan2(QB[2]-CI[2],QB[0]-CI[0]);thie=np.arctan2(QA[2]-CI[2],QA[0]-CI[0]);thds=np.pi/2-eta_fixed
 # Continuous clockwise tangent angles share the same chart through all pieces.
 while ae>thie-np.pi/2+np.pi:ae-=2*np.pi
 while ae<thie-np.pi/2-np.pi:ae+=2*np.pi
 def contact(y,R,L):
  th,yy,b,k,nt,ny=y;c,s=np.cos(b),np.sin(b);nr=-3*EI*c*s*k/R;kp=(s*nt-c*ny)/EI-s*c**3/R**2
  return [-L*c/R,L*s,L*k,L*kp,L*(-nr*c/R+w[2]*np.cos(th)),np.zeros_like(th)]
 def fun(u,y,p):
  stop();rows=[]
  for j,off in [(0,0),(7,4)]:
   L=p[off+3];t,ta,tb=tangent(y[j+3],y[j+4]);n=p[off:off+3,None]-w[:,None]*L*u;da=y[j+5]/(EI*np.cos(y[j+4])**2);db=y[j+6]/EI;rows.extend(list(L*t));rows.extend([L*da,L*db,-L*np.sum(n*ta,axis=0),L*(-EI*np.cos(y[j+4])*np.sin(y[j+4])*da**2-np.sum(n*tb,axis=0))])
  rows.extend(contact(y[14:20],Rd,p[8]));rows.extend(contact(y[20:26],Ri,p[9]));return np.array(rows)
 def point(y,j,C,R):return C+np.array([R*np.cos(y[j]),y[j+1],R*np.sin(y[j])])
 def ct(y,j):return np.array([np.sin(y[j]),0.,-np.cos(y[j])])
 def endmatch(y,j,q,k,C,R):
  return np.r_[y[j:j+3]-point(q,k,C,R),y[j+3]-(q[k]-np.pi/2),y[j+4]-q[k+2],y[j+5]+EI*np.cos(q[k+2])**3/R,y[j+6]-EI*q[k+3]]
 def bc(ya,yb,p):
  return np.r_[ya[14]-(np.pi/2-p[10]),ya[15],ya[16],endmatch(ya,0,yb,14,CD,Rd),endmatch(yb,0,ya,20,CI,Ri),endmatch(ya,7,yb,20,CI,Ri),yb[7:10]-E,yb[10]-ae,yb[11]-be,p[:3]@ct(yb,14)-yb[18],p[1]-yb[19],(p[:3]-w*p[3])@ct(ya,20)-ya[24],(p[:3]-w*p[3])[1]-ya[25],p[4:7]@ct(yb,20)-yb[24],p[5]-yb[25],p[3]+p[7]+p[8]+p[9]+6-Ltotal,np.linalg.norm(p[4:7]-w*p[7])-T]
 u=np.linspace(0,1,151);bridge=QD[:,None]+(QB-QD)[:,None]*u;lead=QA[:,None]+(E-QA)[:,None]*u;ab=np.arctan2(QB[2]-QD[2],QB[0]-QD[0]);al=np.arctan2(E[2]-QA[2],E[0]-QA[0]);z=np.zeros_like(u)
 Y=np.vstack([bridge,np.full_like(u,ab),z,z,z,lead,np.full_like(u,al),z,z,z,thds+(thd-thds)*u,z,z,z,np.full_like(u,T),z,thi+(thie-thi)*u,z,z,z,np.full_like(u,T),z]);p0=np.r_[T*(QB-QD)/np.linalg.norm(QB-QD),np.linalg.norm(QB-QD),T*(E-QA)/np.linalg.norm(E-QA),np.linalg.norm(E-QA),Rd*(thds-thd),Ri*(thi-thie),eta_fixed]
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),source=ref(src/'summary.json'),source_cable=ref(src/'finite_cable_field.json'),source_carrier=ref(src/'carrier.json'),source_model=ref(ROOT/'scripts/primary_spatial_contact112b.py'),initial_parameters=p0.tolist(),EI_Nmm2=EI,EA_N=None,linear_mass_kg_per_mm=mu,finished_length_mm=Ltotal,embedded_straight_mm=6,source_rotor_rad=eta_fixed,source_tension_held_N=T,rotor_angle_is_unknown=True,actual_nipple_outlet_mm=(CD+Ry(eta_fixed)@np.array([0.,0.,Rd])).tolist(),criteria=dict(force_N=1e-8,moment_Nmm=1e-8,gap_mm=-1e-9,relative_BVP=1e-8,boundary=1e-10),assumptions=['Same independently archived isotropic cylinder/free-rod equations, now two real cylinders and two free intervals.','Conditional independent-strand EI formula and gross-wire mass sensitivity, inextensible EA limit; no source-backed strand/EA/EI/swage claim.','Real6mm embedded straight wire and outlet rotation imposed by nipple. All outlet forces/moments are unknown reactions, not zero or departure couple inserted on free cable.','Guide centre held at actual newly coupled idealstring seating; source rod has dense Rail FAIL. This local finite-cable contrast is not a recoupled product equilibrium.']))
 sol=solve_bvp(fun,bc,u,Y,p0,tol=1e-8,bc_tol=1e-10,max_nodes=12000,verbose=0);
 if not np.isfinite(sol.y).all() or not np.isfinite(sol.p).all():
  np.savez_compressed(out/'nonfinite_solution.npz',nodes=sol.x,y=sol.y,parameters=sol.p);dump(out/'summary.json',dict(status='ACTUAL_P1_TWO_CYLINDER_FINITE_BENDING_NONFINITE_FAIL',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),message=sol.message,iterations=int(sol.niter),nonfinite=True,newly_qualified_system_gate_ids=[],whole_system_release=False));return 2
 u=np.linspace(0,1,2001);y=sol.sol(u);dy=sol.sol(u,1);p=sol.p;np.savez_compressed(out/'solution.npz',u=u,y=y,parameters=p,dydu=dy);boundary=float(np.max(abs(bc(sol.y[:,0],sol.y[:,-1],p))));records=[];wholeF=np.zeros(3);wholeM=np.zeros(3);contact_results=[];allxyz=[]
 for j,R,C,L,name in [(14,Rd,CD,p[8],'drum'),(20,Ri,CI,p[9],'guide')]:
  th,yy,b,k,nt,ny=y[j:j+6];c,s=np.cos(b),np.sin(b);nr=-3*EI*c*s*k/R;kp=(s*nt-c*ny)/EI-s*c**3/R**2;nrp=-3*EI*((c*c-s*s)*k*k+c*s*kp)/R;pressure=nt*c/R-nrp-w[2]*np.sin(th);er=np.c_[np.cos(th),np.zeros(len(th)),np.sin(th)];et=np.c_[np.sin(th),np.zeros(len(th)),-np.cos(th)];xyz=C+np.c_[R*np.cos(th),yy,R*np.sin(th)];nc=nr[:,None]*er+nt[:,None]*et+ny[:,None]*[0,1,0]
  # Frictionless concentrated normal edge forces are recovered at smooth-curvature transitions.
  if name=='drum':edges=[(xyz[-1],nc[-1]-p[:3],-1)];nstart=nc[0];ts,ta,tb=tangent(y[j,0]-np.pi/2,y[j+2,0]);tp=ta*(-np.cos(y[j+2,0])/R)+tb*y[j+3,0];Mstart=EI*np.cross(ts,tp);nippleF=-nstart-w*6;nippleM=-Mstart+np.cross((CD+Ry(p[10])@np.array([-3.,0,Rd]))-xyz[0],-w*6);nipple= dict(origin_mm=xyz[0].tolist(),force_on_cable_N=nippleF.tolist(),moment_on_cable_Nmm=nippleM.tolist(),contact_boundary_force_N=(-nstart).tolist(),contact_boundary_moment_Nmm=(-Mstart).tolist(),embedded_gravity_N=(w*6).tolist());wholeF+=nippleF;wholeM+=np.cross(xyz[0]-CD,nippleF)+nippleM
  else:edges=[(xyz[0],p[:3]-w*p[3]-nc[0],0),(xyz[-1],nc[-1]-p[4:7],-1)]
  floorF=simpson(pressure[:,None]*er,x=L*u,axis=0);floorM=simpson(np.cross(xyz-CD,pressure[:,None]*er),x=L*u,axis=0);edge_rows=[]
  for pos,ef,ii in edges:
   normal=float(ef@er[ii]);tangent_res=float(max(abs(ef@et[ii]),abs(ef[1])));floorF+=ef;floorM+=np.cross(pos-CD,ef);edge_rows.append(dict(normal_N=normal,tangent_residual_N=tangent_res,force_N=ef.tolist(),position_mm=pos.tolist()))
  wholeF+=floorF+w*L;wholeM+=floorM+simpson(np.cross(xyz-CD,w),x=L*u,axis=0);contact_results.append(dict(name=name,length_mm=float(L),minimum_pressure_N_mm=float(pressure.min()),edges=edge_rows,force_on_cable_N=floorF.tolist(),moment_about_drum_Nmm=floorM.tolist(),maximum_axial_mm=float(abs(yy).max())));allxyz.append(xyz)
 # Free endpoints, gravity and their actual all3 elastic end moments.
 L=p[7];tt,ta,tb=tangent(y[10,-1],y[11,-1]);tp=ta*dy[10,-1]/L+tb*dy[11,-1]/L;Nt=p[4:7]-w*L;Mt=EI*np.cross(tt,tp);wholeF+=Nt;wholeM+=np.cross(E-CD,Nt)+Mt
 for j,L in [(0,p[3]),(7,p[7])]:
  xyz=y[j:j+3].T;wholeF+=w*L;wholeM+=simpson(np.cross(xyz-CD,w),x=L*u,axis=0);allxyz.append(xyz)
 mid=CD+Ry(p[10])@np.array([-3.,0,Rd]);wholeF+=w*6;wholeM+=np.cross(mid-CD,w*6)
 xyz=np.vstack(allxyz);gaps={name:float((np.linalg.norm((xyz-C)[:,[0,2]],axis=1)-R).min()) for name,C,R in [('drum',CD,Rd),('guide',CI,Ri)]};edge_nonnegative=all(a['normal_N']>=0 for q in contact_results for a in q['edges']);edge_tangent=max(a['tangent_residual_N'] for q in contact_results for a in q['edges']);Fterm=-Nt;Mterm=-Mt
 checks=dict(solver=bool(sol.success),boundary=boundary<1e-10,positive_lengths=min(p[[3,7,8,9]])>0,original_fixed_command=abs(p[10]-eta_fixed)<1e-12,finished_length=abs(p[3]+p[7]+p[8]+p[9]+6-Ltotal)<1e-9,contact_pressure=min(q['minimum_pressure_N_mm'] for q in contact_results)>=0,edge_nonnegative=edge_nonnegative,edge_tangent=edge_tangent<1e-8,both_cylinder_gaps=min(gaps.values())>=-1e-9,whole_force=float(abs(wholeF).max())<1e-8,whole_moment=float(abs(wholeM).max())<1e-8,actual_source_EA_EI=False,source_rod_contact=False,recoupled_guide_support=False)
 dump(out/'field.json',dict(force_on_terminal_N=Fterm.tolist(),moment_on_terminal_Nmm=Mterm.tolist(),nipple=nipple,contacts=contact_results,force_error_N=wholeF.tolist(),moment_error_Nmm=wholeM.tolist(),cylinder_minimum_gaps_mm=gaps,parameters=p.tolist(),tension_N=float(np.linalg.norm(Nt)),ideal_tension_N=T,source=ref(src/'finite_cable_field.json'),stored_global_energy_J=None))
 dump(out/'summary.json',dict(status='ACTUAL_P1_TWO_CYLINDER_SPATIAL_FINITE_BENDING_HELD_TENSION_FREE_COMMAND_CONTRAST_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),field=ref(out/'field.json'),solution=ref(out/'solution.npz'),checks={k:bool(v) for k,v in checks.items()},message=sol.message,iterations=int(sol.niter),nodes=int(len(sol.x)),maximum_relative_ODE_residual=float(sol.rms_residuals.max()),boundary_error=boundary,finished_length_error_mm=float(p[3]+p[7]+p[8]+p[9]+6-Ltotal),rotor_command_error_rad=float(p[10]-eta_fixed),force_error_N=wholeF.tolist(),moment_error_Nmm=wholeM.tolist(),finite_tension_N=float(np.linalg.norm(Nt)),ideal_tension_N=T,terminal_force_N=Fterm.tolist(),terminal_moment_Nmm=Mterm.tolist(),nipple_outlet_moment_on_cable_Nmm=nipple['moment_on_cable_Nmm'],contacts=contact_results,cylinder_minimum_gaps_mm=gaps,source_EA_N=None,EI_conditional_Nmm2=EI,newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,elapsed_s=time.monotonic()-start,limitations=['Held failed idealstring pose/tension and126.930688850mm length; rotor is free and command difference explicitly rejects a same-command equilibrium. Real finitebending feedback/guide seating must be recoupled; no operating load qualification.','Inextensible independentstrand EI and grossmass sensitivities only. Actual construction EA/EI, terminal rotational law, bearing/race/drag and delivered source data unknown.','Full all3 endpoint force/moment and both cylinder unilateral/edge/gap checks are reported even on BVP numerical failure. No arbitrary departure couple or null globalenergy=0.','Six embedded straight millimetres carry selfweight via actual nipple; source retention/contact distribution and true3DFrame/Root/Mount/fixture strength remain open.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},message=sol.message,finiteT=float(np.linalg.norm(Nt)),F=Fterm.tolist(),M=Mterm.tolist(),force_error=wholeF.tolist(),moment_error=wholeM.tolist(),gaps=gaps)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
