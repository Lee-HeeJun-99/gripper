"""Same P1 isotropic wholecable spatial cylinder-contact BVP via scipy.
Product-specific extension of the tested planar free/contact/free boundary model.
Actual current R11 floor, finite finishedlength; no twist/EA/source certification.
"""
import json
import numpy as np
from scipy.integrate import solve_bvp,simpson
from baseline_registry import ROOT
from primary_module_design import route,Ry
from primary_carrier_potential110 import derivative
from primary_islands92c import stop
_CACHE=None

def solve_port(E,t0,T):
 global _CACHE
 stop();src=ROOT/'validation/integrated/primaryP1_currentdrive112a';d=json.loads((src/'summary.json').read_text());seed=np.load(src/'curve.npz');wire=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');Ltotal=route(0)['free']+6;mu=wire['conditional_mass_kg']/Ltotal;w=np.array([0.,0.,-mu*9.80665]);EI=49*193000*np.pi*(.5/9)**4/64;R=11.25;C=np.array([0.,0,20.]);base=np.array([-6.,0,11.25]);end=np.array(E);tend=-np.array(t0);aend=np.arctan2(tend[2],tend[0])-2*np.pi;bend=np.arcsin(np.clip(tend[1],-1,1))
 def tangent(a,b):
  ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b);return np.array([cb*ca,sb,cb*sa]),np.array([-cb*sa,np.zeros_like(a),cb*ca]),np.array([-sb*ca,cb,-sb*sa])
 def fun(u,y,p):
  rows=[]
  for k,j in [(0,0),(1,7)]:
   off=4*k;L=p[off+3];t,ta,tb=tangent(y[j+3],y[j+4]);n=p[off:off+3,None]-w[:,None]*L*u;da=y[j+5]/(EI*np.cos(y[j+4])**2);db=y[j+6]/EI;rows.extend(list(L*t));rows.extend([L*da,L*db,-L*np.sum(n*ta,axis=0),L*(-EI*np.cos(y[j+4])*np.sin(y[j+4])*da**2-np.sum(n*tb,axis=0))])
  th,yy,b,k,nt,ny=y[14:20];c,s=np.cos(b),np.sin(b);nr=-3*EI*c*s*k/R;kp=(s*nt-c*ny)/EI-s*c**3/R**2;Lc=p[8];rows.extend([-Lc*c/R,Lc*s,Lc*k,Lc*kp,Lc*(-nr*c/R+w[2]*np.cos(th)),np.zeros_like(th)])
  return np.array(rows)
 def bc(ya,yb,p):
  la,lb,Lc,eta=p[3],p[7],p[8],p[9];rot=Ry(eta);A=C+rot@base;axis=rot@np.array([1.,0,0]);a0=np.arctan2(axis[2],axis[0])-2*np.pi;thA,thB=ya[14],yb[14];bA,bB=ya[16],yb[16];qA=C+[R*np.cos(thA),ya[15],R*np.sin(thA)];qB=C+[R*np.cos(thB),yb[15],R*np.sin(thB)];nAe=p[:3]-w*la;nBs=p[4:7];nBe=nBs-w*lb;eA=np.array([np.sin(thA),0,-np.cos(thA)]);eB=np.array([np.sin(thB),0,-np.cos(thB)])
  return np.r_[ya[:3]-A,ya[3]-a0,ya[4],yb[:3]-qA,yb[3]-(thA-np.pi/2),yb[4]-bA,yb[5]+EI*np.cos(bA)**3/R,yb[6]-EI*ya[17],ya[7:10]-qB,ya[10]-(thB-np.pi/2),ya[11]-bB,ya[12]+EI*np.cos(bB)**3/R,ya[13]-EI*yb[17],yb[7:10]-end,yb[10]-aend,yb[11]-bend,nAe@eA-ya[18],nAe[1]-ya[19],nBs@eB-yb[18],nBs[1]-yb[19],la+lb+Lc-Ltotal,np.linalg.norm(nBe)-T]
 u=np.linspace(0,1,301)
 if _CACHE is None:
  pp=seed['parameters'];la,lb,ta,tb,eta=pp[4:];f=np.array([np.interp(u,seed['u'],q) for q in seed['free_fields']]);th=ta+(tb-ta)*u;arcZ=20+R*np.sin(th);tauA=np.array([pp[0],pp[1]-w[2]*la])@np.array([np.sin(ta),-np.cos(ta)]);nt=tauA+w[2]*(arcZ[0]-arcZ)
  Y=np.vstack([f[0],np.zeros_like(u),f[1],f[2],np.zeros_like(u),f[3],np.zeros_like(u),f[4],np.zeros_like(u),f[5],f[6],np.zeros_like(u),f[7],np.zeros_like(u),th,np.zeros_like(u),np.zeros_like(u),np.zeros_like(u),nt,np.zeros_like(u)]);p0=np.r_[pp[0],0,pp[1],la,pp[2],0,pp[3],lb,R*(ta-tb),eta]
 else:p0=_CACHE.p;Y=_CACHE.sol(u)
 sol=solve_bvp(fun,bc,u,Y,p0,tol=1e-8,bc_tol=1e-10,max_nodes=12000)
 if not sol.success:raise RuntimeError('Spatialcurrent wholecable BVP: '+sol.message)
 _CACHE=sol;la,lb,Lc,eta=sol.p[3],sol.p[7],sol.p[8],sol.p[9];u=np.linspace(0,1,2001);y=sol.sol(u);dy=sol.sol(u,1);ports=[]
 for name,j,idx,L,sign in [('drum_nipple',0,0,la,-1),('terminal',7,-1,lb,1)]:
  t,ta,tb=tangent(y[j+3,idx],y[j+4,idx]);tp=ta*dy[j+3,idx]/L+tb*dy[j+4,idx]/L;M=EI*np.cross(t,tp);N=sol.p[:3] if name=='drum_nipple' else sol.p[4:7]-w*lb;ports.append(dict(name=name,origin_mm=y[j:j+3,idx].tolist(),force_on_cable_N=(sign*N).tolist(),moment_on_cable_Nmm=(sign*M).tolist()))
 th,yy,b,k,nt,ny=y[14:20];c,s=np.cos(b),np.sin(b);nr=-3*EI*c*s*k/R;kp=(s*nt-c*ny)/EI-s*c**3/R**2;nrp=-3*EI*((c*c-s*s)*k*k+c*s*kp)/R;pressure=nt*c/R-nrp-w[2]*np.sin(th);er=np.c_[np.cos(th),np.zeros(len(th)),np.sin(th)];et=np.c_[np.sin(th),np.zeros(len(th)),-np.cos(th)];arc=C+np.c_[R*np.cos(th),yy,R*np.sin(th)];Ncontact=nr[:,None]*er+nt[:,None]*et+ny[:,None]*[0,1,0];edgeA=sol.p[:3]-w*la-Ncontact[0];edgeB=Ncontact[-1]-sol.p[4:7];ep=np.array([edgeA@er[0],edgeB@er[-1]]);edge_tangent=max(abs(edgeA@et[0]),abs(edgeA[1]),abs(edgeB@et[-1]),abs(edgeB[1]));q=pressure[:,None]*er;floorF=simpson(q,x=Lc*u,axis=0)+edgeA+edgeB;floorM=simpson(np.cross(arc-C,q),x=Lc*u,axis=0)+np.cross(arc[0]-C,edgeA)+np.cross(arc[-1]-C,edgeB);gravityM=np.zeros(3)
 for pts,L in [(y[:3].T,la),(arc,Lc),(y[7:10].T,lb)]:gravityM+=simpson(np.cross(pts-C,w),x=L*u,axis=0)
 f=np.array([p['force_on_cable_N'] for p in ports]).sum(axis=0)+floorF+w*(la+lb+Lc);mom=sum(np.cross(np.array(p['origin_mm'])-C,p['force_on_cable_N'])+p['moment_on_cable_Nmm'] for p in ports)+floorM+gravityM;xyz=np.vstack([y[:3].T,arc[1:],y[7:10].T[1:]]);gaps=np.linalg.norm((xyz-C)[:,[0,2]],axis=1)-R;F=-np.array(ports[1]['force_on_cable_N']);M=-np.array(ports[1]['moment_on_cable_Nmm']);free=route(0)['free']+R*eta
 return dict(E_mm=end.tolist(),force_on_terminal_N=F.tolist(),moment_on_terminal_Nmm=M.tolist(),rotor_angle_rad=float(eta),whole_command_free_mm=float(free),finished_material_length_mm=float(Ltotal),whole_length_error_mm=float(la+lb+Lc-Ltotal),current_floor_radius_mm=11.,centerline_radius_mm=R,EI_Nmm2=float(EI),linear_mass_kg_per_mm=float(mu),BVP_relative_residual=float(sol.rms_residuals.max()),boundary_residual=float(max(abs(bc(sol.y[:,0],sol.y[:,-1],sol.p)))),minimum_contact_pressure_N_per_mm=float(pressure.min()),edge_contact_normal_N=ep.tolist(),edge_tangent_residual_N=float(edge_tangent),minimum_gap_mm=float(gaps.min()),max_contact_axial_center_mm=float(max(abs(yy))),parameters=sol.p.tolist(),spatial_fields=y.tolist(),u=u.tolist(),curve_mm=xyz.tolist(),tangents=[],ports=ports,force_balance_error_N=f.tolist(),moment_balance_error_Nmm=mom.tolist(),floor_force_on_cable_N=floorF.tolist(),floor_moment_on_cable_Nmm=floorM.tolist(),actual_spatial_cable_equilibrium=bool(max(abs(f))<1e-8 and max(abs(mom))<1e-8 and float(pressure.min())>=0 and min(ep)>=0 and float(gaps.min())>=-1e-9 and edge_tangent<1e-8),source_EA_EI_unknown=True,unprovided_departure_point_couple_Nmm=0.)

def pullback(model,x,pose,label='slip'):
 geom=model.geometry(x,pose);R=geom[3][2];E,Q=geom[4:6];field=solve_port(E,R@model.t0,model.T);F=np.array(field['force_on_terminal_N']);M=np.array(field['moment_on_terminal_Nmm']);z=np.r_[x,pose];J=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[4],z);JR=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[3][2],z);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);delta=-J.T@(F-model.T*(Q-E)/np.linalg.norm(Q-E))-Jw.T@M;field['extra_length_mm']=field['whole_command_free_mm']-float(geom[-1]);return delta[:14],delta[14:],field
