"""Current-source smooth wholecable port for SAME P1 coupled mechanics.
Planar inextensible contrast; explicit spatial omission, not a general solver.
"""
import json
import numpy as np
from scipy.integrate import solve_bvp
from baseline_registry import ROOT
from primary_module_design import route,Ry
from primary_carrier_potential110 import derivative
from primary_islands92c import stop
_CACHE=None

def solve_port(E,t0,T):
 global _CACHE
 stop();src=ROOT/'validation/integrated/primaryP1_currentdrive112a';d=json.loads((src/'summary.json').read_text());seed=np.load(src/'curve.npz');wire=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');Ltotal=route(0)['free']+6;mu=wire['conditional_mass_kg']/Ltotal;w=-mu*9.80665;EI=49*193000*np.pi*(.5/9)**4/64;R=11.25;C=np.array([0.,0,20.]);base=np.array([-6.,0,11.25]);end=np.array(E)[[0,2]];tend=-np.array(t0);aend=np.arctan2(tend[2],tend[0])-2*np.pi
 def fun(u,y,p):
  rows=[]
  for k in [0,1]:
   a=y[4*k+2];L=p[4+k];nx=p[2*k];nz=p[2*k+1]-w*L*u;rows.extend([L*np.cos(a),L*np.sin(a),L*y[4*k+3]/EI,L*(nx*np.sin(a)-nz*np.cos(a))])
  return np.array(rows)
 def bc(ya,yb,p):
  la,lb,ta,tb,eta=p[4:];rot=Ry(eta);A=(C+rot@base)[[0,2]];t=rot@np.array([1.,0,0]);a0=np.arctan2(t[2],t[0])-2*np.pi;qa=np.array([R*np.cos(ta),20+R*np.sin(ta)]);qb=np.array([R*np.cos(tb),20+R*np.sin(tb)]);tA=np.array([np.sin(ta),-np.cos(ta)]);tB=np.array([np.sin(tb),-np.cos(tb)]);nAe=np.array([p[0],p[1]-w*la]);nBe=np.array([p[2],p[3]-w*lb]);return np.r_[ya[:2]-A,ya[2]-a0,yb[:2]-qa,yb[2]-(ta-np.pi/2),yb[3]+EI/R,ya[4:6]-qb,ya[6]-(tb-np.pi/2),ya[7]+EI/R,yb[4:6]-end,yb[6]-aend,la+lb+R*(ta-tb)-Ltotal,p[2:4]@tB-nAe@tA-w*(qa[1]-qb[1]),np.linalg.norm(nBe)-T]
 u=np.linspace(0,1,301)
 if _CACHE is None:p0=seed['parameters'];Y=np.array([np.interp(u,seed['u'],q) for q in seed['free_fields']])
 else:p0=_CACHE.p;Y=_CACHE.sol(u)
 sol=solve_bvp(fun,bc,u,Y,p0,tol=1e-8,bc_tol=1e-10,max_nodes=12000)
 if not sol.success:raise RuntimeError('Current-source cable port BVP: '+sol.message)
 _CACHE=sol;la,lb,ta,tb,eta=sol.p[4:];u=np.linspace(0,1,2001);y=sol.sol(u);th=np.linspace(ta,tb,2001);arc=C+np.c_[R*np.cos(th),np.zeros(len(th)),R*np.sin(th)];xyz=np.vstack([np.c_[y[0],np.zeros(len(u)),y[1]],arc[1:],np.c_[y[4],np.zeros(len(u)),y[5]][1:]]);F=-np.array([sol.p[2],0,sol.p[3]-w*lb]);M=np.array([0.,y[7,-1],0.]);nAe=np.array([sol.p[0],sol.p[1]-w*la]);tA=np.array([np.sin(ta),-np.cos(ta)]);tB=np.array([np.sin(tb),-np.cos(tb)]);tauA=nAe@tA;tau=tauA+w*(arc[0,2]-arc[:,2]);pressure=tau/R-w*np.sin(th);edgeA=(nAe-tauA*tA)@np.array([np.cos(ta),np.sin(ta)]);edgeB=(tau[-1]*tB-sol.p[2:4])@np.array([np.cos(tb),np.sin(tb)]);free=route(0)['free']+11.25*eta
 return dict(E_mm=np.array(E).tolist(),force_on_terminal_N=F.tolist(),moment_on_terminal_Nmm=M.tolist(),rotor_angle_rad=float(eta),whole_command_free_mm=float(free),finished_material_length_mm=float(Ltotal),whole_length_error_mm=float(la+lb+R*(ta-tb)-Ltotal),current_floor_radius_mm=11.,centerline_radius_mm=11.25,EI_Nmm2=float(EI),linear_mass_kg_per_mm=float(mu),BVP_relative_residual=float(sol.rms_residuals.max()),boundary_residual=float(max(abs(bc(sol.y[:,0],sol.y[:,-1],sol.p)))),minimum_contact_pressure_N_per_mm=float(pressure.min()),edge_contact_normal_N=[float(edgeA),float(edgeB)],parameters=sol.p.tolist(),free_fields=y.tolist(),u=u.tolist(),curve_mm=xyz.tolist(),tangents=[],omitted_endpoint_y_mm=float(E[1]),omitted_endpoint_tangent_y=float(tend[1]),actual_spatial_cable_equilibrium=False,unprovided_departure_point_couple_Nmm=0.)

def pullback(model,x,pose,label='slip'):
 geom=model.geometry(x,pose);R=geom[3][2];E,Q=geom[4:6];t0=R@model.t0;field=solve_port(E,t0,model.T);F=np.array(field['force_on_terminal_N']);M=np.array(field['moment_on_terminal_Nmm']);z=np.r_[x,pose];J=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[4],z);JR=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[3][2],z);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);delta=-J.T@(F-model.T*(Q-E)/np.linalg.norm(Q-E))-Jw.T@M;field['extra_length_mm']=field['whole_command_free_mm']-float(geom[-1]);return delta[:14],delta[14:],field
