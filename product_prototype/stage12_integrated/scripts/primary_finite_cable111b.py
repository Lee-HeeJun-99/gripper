"""Product-specific massive inextensible free-cable bending contrast.
Actual P1 endpoints; conditional isotropic EI, no finished-rope rating.
End moments are returned, never silently carried by a string/point hinge.
Units mm,N. Existing scipy BVP, no change to trusted physical gates.
"""
import json,sys,shutil
import numpy as np
from scipy.integrate import solve_bvp,simpson
from baseline_registry import ROOT,REPO,ref,dump
from primary_module_design import route
from primary_islands92c import stop
TASK='goal_primary_locknut110a_finite_tangent_cable_and_terminal_thread_weight_path111'
CP=ROOT/'cad/exports/primaryP1_locknut110a/definition.json'

def solve(E,Q,t0,t1,T,EI,mu,tol=1e-8):
 D=np.linalg.norm(Q-E);e1=(Q-E)/D;e2=t0-e1*(t0@e1);e2/=np.linalg.norm(e2);e3=np.cross(e1,e2);B=np.column_stack([e1,e2,e3]);g=B.T@np.array([0.,0.,-9.80665]);w=mu*g
 def angles(t):
  a=B.T@t;return np.arctan2(a[1],a[0]),np.arcsin(np.clip(a[2],-1,1))
 a0,b0=angles(t0);a1,b1=angles(t1)
 def fields(y):
  a,b=y[3:5];ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
  t=np.array([cb*ca,cb*sa,sb]);ta=np.array([-cb*sa,cb*ca,np.zeros_like(a)]);tb=np.array([-sb*ca,-sb*sa,cb]);return t,ta,tb
 def fun(u,y,p):
  L=p[3];t,ta,tb=fields(y);n=p[:3,None]-w[:,None]*(u*L);da=y[5]/(EI*np.cos(y[4])**2);db=y[6]/EI
  return L*np.vstack([t,da,db,-np.sum(n*ta,axis=0),-EI*np.cos(y[4])*np.sin(y[4])*da**2-np.sum(n*tb,axis=0)])
 def bc(ya,yb,p):
  return np.r_[ya[:3],yb[:3]-[D,0,0],ya[3:5]-[a0,b0],yb[3:5]-[a1,b1],p[0]-w[0]*p[3]-T]
 u=np.linspace(0,1,401);ell=np.sqrt(EI/T);a=a0*np.exp(-u*D/ell)+a1*np.exp(-(1-u)*D/ell);b=b0*(1-u)+b1*u
 y=np.vstack([D*u,np.zeros_like(u),np.zeros_like(u),a,b,EI*(-a0*np.exp(-u*D/ell)+a1*np.exp(-(1-u)*D/ell))/ell,EI*np.full_like(u,(b1-b0)/D)])
 p=np.r_[T,0.,0.,D];sol=solve_bvp(fun,bc,u,y,p,tol=tol,bc_tol=1e-10,max_nodes=20000)
 if not sol.success:raise RuntimeError(str(sol.message))
 uu=np.linspace(0,1,2001);y=sol.sol(uu);dy=sol.sol(uu,1)/sol.p[3];t,ta,tb=fields(y);tp=ta*dy[3]+tb*dy[4];mom=EI*np.cross(t.T,tp.T).T;n=sol.p[:3,None]-w[:,None]*uu*sol.p[3];xyz=E[:,None]+B@y[:3];force0=B@n[:,0];force1=B@n[:,-1];M0=B@mom[:,0];M1=B@mom[:,-1];weight=B@w*sol.p[3];gravity_moment=simpson(np.cross((xyz-E[:,None]).T,(B@w)[None,:]).T,x=uu*sol.p[3],axis=1)
 # Whole segment: -n0 at E,+nL at Q,-m0,+mL,distributed gravity.
 ferr=-force0+force1+weight;merr=np.cross(Q-E,force1)-M0+M1+gravity_moment
 return dict(E_mm=E.tolist(),Q_mm=Q.tolist(),basis=B.tolist(),tangent0=t0.tolist(),tangent1=t1.tolist(),EI_Nmm2=EI,linear_mass_kg_per_mm=mu,length_mm=float(sol.p[3]),chord_mm=float(D),extra_length_mm=float(sol.p[3]-D),force_on_terminal_N=force0.tolist(),force_on_drum_N=(-force1).tolist(),moment_on_terminal_Nmm=M0.tolist(),moment_on_drum_Nmm=(-M1).tolist(),force_balance_error_N=float(abs(ferr).max()),moment_balance_error_Nmm=float(abs(merr).max()),bending_energy_Nmm=float(simpson(.5*EI*np.sum(tp*tp,axis=0),x=uu*sol.p[3])),max_curvature_per_mm=float(np.linalg.norm(tp,axis=0).max()),min_radius_mm=float(1/np.linalg.norm(tp,axis=0).max()),BVP_nodes=len(sol.x),BVP_relative_residual=float(sol.rms_residuals.max()),boundary_residual=float(abs(bc(sol.y[:,0],sol.y[:,-1],sol.p)).max()),curve_mm=xyz.T.tolist(),tangents=t.T@B.T,endpoint_curvatures=(B@tp[:,[0,-1]]).T.tolist())

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values())
 masssrc=ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json';wire=next(x for x in json.loads(masssrc.read_text())['parts'] if x['part_ID']=='F0_TENDON_WIRE');mu=wire['conditional_mass_kg']/(route(0)['free']+6)
 Eassumed=193000.;diameter=.5;EIs={'independent49_equal_wires':49*Eassumed*np.pi*(diameter/9)**4/64,'locked_gross_section':Eassumed*np.pi*diameter**4/64};rows=[]
 for deg in [30,40,50]:
  src=ROOT/'validation/integrated'/f'primaryP1_currentgeometry110_{deg}'/'carrier.json';c=json.loads(src.read_text());E=np.array(c['exit_mm']);Q=np.array(c['drum_contact_mm']);t0=np.array(c['rotations'][2])@route(0)['t'];d=(Q-E)/np.linalg.norm(Q-E);rad=Q-[0,0,20];t1=np.cross([0,1,0],rad);t1/=np.linalg.norm(t1)
  if t1@d<0:t1=-t1
  T=np.linalg.norm(c['cable_force_N'])
  for label,EI in EIs.items():
   stop();r=solve(E,Q,t0,t1,T,EI,mu);curve=np.array(r.pop('curve_mm'));r.pop('tangents');np.savez_compressed(out/f'curve_{deg}_{label}.npz',curve_mm=curve)
   r.update(command_deg=deg,case=label,source_pose=ref(src),curve=ref(out/f'curve_{deg}_{label}.npz'),source_tension_N=T,old_terminal_force_N=c['cable_force_N'],terminal_force_change_N=(np.array(r['force_on_terminal_N'])-c['cable_force_N']).tolist(),missing_terminal_moment_Nmm=r['moment_on_terminal_Nmm'],required_rotor_correction_rad=r['extra_length_mm']/11.25,wrap_moment_required_Nmm=EI/11.25)
   # Norm mismatch to the circular wrap's actual signed curvature vector.
   curv1=np.array(r['endpoint_curvatures'][1]);wrapcurv=-rad/np.linalg.norm(rad)**2
   r['free_to_wrap_curvature_jump_per_mm']=float(np.linalg.norm(curv1-wrapcurv));r['unprovided_drum_contact_couple_Nmm']=float(EI*np.linalg.norm(curv1-wrapcurv))
   r['checks']=dict(BVP_residual=r['BVP_relative_residual']<1e-8,boundary=r['boundary_residual']<1e-9,whole_segment_force=r['force_balance_error_N']<1e-8,whole_segment_moment=r['moment_balance_error_Nmm']<1e-8,positive_extra_length=r['extra_length_mm']>0,old_string_load_equivalent=np.linalg.norm(r['terminal_force_change_N'])<1e-8 and np.linalg.norm(r['missing_terminal_moment_Nmm'])<1e-8,drum_curvature_without_point_couple=r['unprovided_drum_contact_couple_Nmm']<1e-8)
   r['checks']={k:bool(v) for k,v in r['checks'].items()};rows.append(r);print(deg,label,r['checks'],flush=True)
 dump(out/'summary.json',dict(status='ACTUAL_P1_MASSIVE_FINITE_BENDING_CABLE_CONTRAST_OLD_STRING_COUPLING_REJECTED',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),mass_source=ref(masssrc),assumptions=dict(E_N_per_mm2=Eassumed,E_is_conditional_not_sourced_rating=True,diameter_mm=diameter,independent_wire_diameter_mm=diameter/9,wire_count=49,EI_cases_Nmm2=EIs,EI_cases_are_contrasts_not_certified_bounds=True,free_span_inextensible_isotropic_rod=True,full_world_gravity=True),rows=rows,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual same102part endpoint poses held fixed; prescribed olddrum traction and endpoint tangents. Finite massive bending equilibrium only of fullfree cable span, NOT recoupled spatialstring/carrier/rod/product equilibrium.','Returned real endmoments cannot be transmitted by archived masslessstring/idealhinge. Drumwrap curvature mismatch requires distributed finite bending contact and new departure point; no invented pointcouple.','Positive extra length must consume wrap/pay-out on same finishedcable; rotor correction recorded, not a lengthgap or new purchased cable.','Uniform circular.5mm envelope does not represent strand metal/fill and assumed EI is not measured. Conditional mass from existing actualCAD ledger. Swage bore/EI/bend/pullout/fatigue/elasticextension unknown.','All22 gates/Stage1/mesh1percent/time.1percent/history/globalenergy/protectedpeak/final3Finger remain unqualified.']))
 print(ref(out/'summary.json'))
if __name__=='__main__':main(sys.argv[1])
