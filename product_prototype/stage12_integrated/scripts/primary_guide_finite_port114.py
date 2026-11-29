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

_CACHE=None

def solve_port(E,t0,T,CI):
 global _CACHE
 stop();cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());Ltotal=D['finished_cable_length_mm'];CD=np.array([0.,0.,20.]);Rd,Ri=11.25,11.5;EI=49*193000*np.pi*(.5/9)**4/64;E=np.array(E);CI=np.array(CI);tend=-np.array(t0);ae=np.arctan2(tend[2],tend[0]);be=np.arcsin(tend[1]);massrow=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_guidemass113a/mass_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');mu=massrow['conditional_mass_kg']/Ltotal;w=np.array([0.,0.,-mu*9.80665]);eta_fixed=-1.7258309129154352
 seed=np.load(ROOT/'validation/integrated/primaryP1_guidefinite114b/solution.npz');u=np.linspace(0,1,151);p0=seed['parameters'];Y=np.array([np.interp(u,seed['u'],r) for r in seed['y']])
 if _CACHE is not None:p0=_CACHE.p;Y=_CACHE.sol(u)
 thie=Y[20,-1]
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
 sol=solve_bvp(fun,bc,u,Y,p0,tol=1e-8,bc_tol=1e-10,max_nodes=12000,verbose=0);
 if not sol.success or not np.isfinite(sol.y).all() or not np.isfinite(sol.p).all():raise RuntimeError('Actual two-cylinder finite cable BVP: '+sol.message)
 _CACHE=sol
 u=np.linspace(0,1,2001);y=sol.sol(u);dy=sol.sol(u,1);p=sol.p;boundary=float(np.max(abs(bc(sol.y[:,0],sol.y[:,-1],p))));records=[];wholeF=np.zeros(3);wholeM=np.zeros(3);contact_results=[];allxyz=[]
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
 guide=next(r for r in contact_results if r['name']=='guide');guideF=-np.array(guide['force_on_cable_N']);field=dict(force_on_terminal_N=Fterm.tolist(),moment_on_terminal_Nmm=Mterm.tolist(),nipple=nipple,contacts=contact_results,force_error_N=wholeF.tolist(),moment_error_Nmm=wholeM.tolist(),cylinder_minimum_gaps_mm=gaps,parameters=p.tolist(),tension_N=float(np.linalg.norm(Nt)),spatial_fields=y.tolist(),u=u.tolist(),EI_conditional_Nmm2=EI,EA_N=None,linear_mass_kg_per_mm=mu,finished_material_length_mm=Ltotal,guide_center_mm=CI.tolist(),guide_force_N=guideF.tolist(),rotor_angle_rad=float(p[10]),whole_command_free_mm=Ltotal-6+Rd*p[10],actual_spatial_cable_equilibrium=all(v for k,v in checks.items() if k not in ['original_fixed_command','actual_source_EA_EI','source_rod_contact','recoupled_guide_support']),local_checks={k:bool(v) for k,v in checks.items()},E_mm=E.tolist(),unprovided_departure_point_couple_Nmm=0.,stored_cable_energy_J=None,tangents=[],curve_mm=np.vstack([y[14:20].T[:,:0]]) .tolist() if False else np.vstack([CD+Ry(p[10])@np.array([-6.,0,Rd]),CD+np.c_[Rd*np.cos(y[14]),y[15],Rd*np.sin(y[14])],y[:3].T,CI+np.c_[Ri*np.cos(y[20]),y[21],Ri*np.sin(y[20])],y[7:10].T]).tolist())
 return field

def pullback(model,x,pose):
 from primary_carrier_potential110 import derivative
 geom=model.geometry(x,pose);R=geom[3][2];E,Q=geom[4:6];field=solve_port(E,R@model.t0,model.T,model.CI);F=np.array(field['force_on_terminal_N']);M=np.array(field['moment_on_terminal_Nmm']);z=np.r_[x,pose];J=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[4],z);JR=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[3][2],z);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);delta=-J.T@(F-model.T*(Q-E)/np.sqrt(sum((Q-E)**2)))-Jw.T@M;field['extra_length_mm']=field['whole_command_free_mm']-float(geom[-1]);return delta[:14],delta[14:],field
