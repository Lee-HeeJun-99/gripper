"""P1 actual nested carrier spatial potential and finite endfloat contrast.
Existing scipy constrained minimization, conditional massless cable/rigid rod pose.
Not an elastic Frame/contact, strand or complete spatial Finger equilibrium.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import minimize,nnls
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
from primary_module_design import Ry,route
from primary_tabs_independent80 import independent
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
CP=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json'
CLEAR=np.array([.1,.01,.02]);YS=[[-5.5,-3.5,3.5,5.],[-3.45,3.45],[-3.,3.]]
SW=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE')

def rotation(a):
 c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def tilt(s):
 target=np.array([s[0],1.,s[1]])/np.sqrt(1+sum(s*s));v=np.cross(np.array([0.,1.,0.]),target);K=np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]])
 return np.eye(3)+K+K@K/(1+target[1])
def derivative(fun,x):
 return np.stack([np.imag(fun(x.astype(complex)+1e-22j*np.eye(len(x))[i]))/1e-22 for i in range(len(x))],axis=-1)

class Model:
 def __init__(self,source='primaryP1_freeswivel103a'):
  self.src=ROOT/'validation/integrated'/source/'cases.json';self.s=json.loads(self.src.read_text())[0];s=self.s
  dd,P,_=independent(np.array(s['state']),s['mesh']);self.R=Ry(dd[0][1][-1]);self.P0=np.array([P[0],0,P[1]])*1000;self.nom=route(0)['P'];self.t0=route(0)['t'];self.T=s['tension_N'];self.D=json.loads(CP.read_text())
  self.ledger=ROOT/'validation/integrated/primaryP1_materialgravity109a/material_ledger.json';parts=json.loads(self.ledger.read_text())['parts'];self.groups=[]
  for key in ['axle','sleeve','swivel']:
   self.groups.append([r for r in parts if (r['part_ID'].startswith(SW) if key=='swivel' else r['part_ID']=='F0_SWIVEL_SLEEVE' if key=='sleeve' else r['part_ID'].startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')))])
  # Conservative circumscribed radial envelope from actual source STEP bounds.
  self.shoulder_radius=[]
  for k in ['F0_SWIVEL_AXLE','F0_SWIVEL_AXLE_NUT']:
   b=self.D['part_bounds_mm'][k];self.shoulder_radius.append(max(np.hypot(x-self.nom[0],z-self.nom[2]) for x in [b[0],b[3]] for z in [b[2],b[5]]))
 def geometry(self,x,pose=None):
  R=self.R if pose is None else rotation(pose[3]);P0=self.P0 if pose is None else pose[:3]
  rel=x[:12].reshape(3,4);sh=np.cumsum(CLEAR[:,None]*rel[:,:2],axis=0);sl=np.cumsum(CLEAR[:,None]/5*rel[:,2:],axis=0);eta=.05*x[13]
  centers=[P0+R@np.array([q[0],eta,q[1]]) for q in sh];rots=[R@tilt(q) for q in sl];rots[2]=rots[2]@R.T@rotation(x[12]);E=centers[2]+rots[2]@(16*self.t0);C=np.array([0.,0.,20.]);de=E-C;d=np.sqrt(de[0]**2+de[2]**2);uxz=de[[0,2]]/d;k=11.25/d;nr=k*uxz+np.sqrt(1-k*k)*np.array([-uxz[1],uxz[0]]);Q=C+11.25*np.array([nr[0],0,nr[1]]);length=np.sqrt(sum((Q-E)**2));phi=np.arctan(nr[1]/nr[0]);free=11.25*(np.pi/2-phi)+length
  return sh,sl,centers,rots,E,Q,free
 def potential(self,x,gravity=True,pose=None):
  sh,sl,centers,rots,E,Q,free=self.geometry(x,pose);U=0.
  if gravity:
   for i,rr in enumerate(self.groups):
    for r in rr:U+=r['conditional_mass_kg']*9.80665*(centers[i]+rots[i]@(np.array(r['centroid_mm'])-self.nom))[2]
  return U+self.T*free
 def constraints(self,x):
  rel=x[:12].reshape(3,4);eta=.05*x[13];g=[]
  for i in range(3):
   for yy in YS[i]:
    y=(yy-eta if i==0 else yy)/5;d=rel[i,:2]+y*rel[i,2:];g.append(1-sum(d*d))
  # Source nominal head/nut shoulder planes; conservative radial corner envelope.
  sl=CLEAR[0]/5*rel[0,2:];t=tilt(sl)[:,1];rad=np.sqrt(t[0]**2+t[2]**2)
  g.extend([(.05-eta-5.55*(1-t[1])-self.shoulder_radius[0]*rad)/.05,(.05+eta-5.55*(1-t[1])-self.shoulder_radius[1]*rad)/.05])
  return np.array(g)

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');m=Model();assert all(ref(REPO/r['path'])==r for r in m.D['part_references'].values());land=ROOT/'validation/integrated/primaryP1_vectorlands103a/summary.json';l=json.loads(land.read_text());x=np.r_[np.array(l['relative_dimensionless_translation_tilt']).ravel(),m.s['swivel_angle_rad'],0.];base=m.potential(x);calls=0
 def fun(z):
  nonlocal calls
  calls+=1;stop();return float(m.potential(z)-base)
 sol=minimize(fun,x,jac=lambda z:derivative(m.potential,z),method='SLSQP',constraints=[dict(type='ineq',fun=m.constraints,jac=lambda z:derivative(m.constraints,z))],options={'ftol':1e-14,'maxiter':600});x=sol.x;g=m.constraints(x);grad=derivative(m.potential,x);J=derivative(m.constraints,x);active=np.flatnonzero(g<1e-7);lam,err=nnls(J[active].T,grad,maxiter=2000,atol=1e-14);res=grad-J[active].T@lam;sh,sl,centers,rots,E,Q,free=m.geometry(x);F=m.T*(Q-E)/np.linalg.norm(Q-E);positions=[];origin=m.P0;wrench=np.r_[F,np.cross(E-origin,F)]
 for i,rr in enumerate(m.groups):
  for r in rr:
   pos=centers[i]+rots[i]@(np.array(r['centroid_mm'])-m.nom);f=np.array([0.,0.,-r['conditional_mass_kg']*9.80665]);wrench+=np.r_[f,np.cross(pos-origin,f)];positions.append(dict(part_ID=r['part_ID'],loaded_position_mm=pos.tolist(),force_N=f.tolist()))
 # Five-point real derivative independent of complex step. Relative objective
 # derivatives are evaluated before subtracting the constant baseline.
 realgrad=[]
 for i in range(len(x)):
  h=2e-4 if i!=12 else 2e-5;e=np.eye(len(x))[i]*h;realgrad.append((m.potential(x-2*e)-8*m.potential(x-e)+8*m.potential(x+e)-m.potential(x+2*e))/(12*h))
 neg=derivative(lambda z:m.potential(z,False),x)-J[active].T@lam
 checks=dict(source_branch=all(m.s['checks'].values()),optimizer=bool(sol.success),gaps=float(g.min())>=-1e-9,nonnegative=bool(lam.min()>=0),generalized_stationarity=float(abs(res).max())<1e-8,complementarity=float(abs(lam*g[active]).max())<1e-8,independent_derivative=float(abs(grad-realgrad).max())<1e-7,drop_gravity_rejected=float(abs(neg).max())>1e-8,proper_rotations=max(np.linalg.norm(r.T@r-np.eye(3)) for r in rots)<1e-12)
 dump(out/'state.json',dict(unknowns=x.tolist(),relative_dimensionless_translation_tilt=x[:12].reshape(3,4).tolist(),cumulative_shift_XZ_mm=sh.tolist(),cumulative_centerline_slope=sl.tolist(),common_axial_translation_mm=float(.05*x[13]),absolute_swivel_angle_rad=float(x[12]),centers_mm=[q.tolist() for q in centers],rotations=[q.tolist() for q in rots],exit_mm=E.tolist(),drum_contact_mm=Q.tolist(),cable_force_N=F.tolist(),free_length_mm=float(free),source_rod=m.s,carrier_positions=positions,applied_carrier_wrench_at_original_axis_N_Nmm=wrench.tolist(),active_constraints=active.tolist(),dual_Nmm=lam.tolist(),gaps=g.tolist(),generalized_potential_gradient_Nmm=grad.tolist(),stationarity_residual_Nmm=res.tolist(),constraint_Jacobian=J.tolist()))
 dump(out/'summary.json',dict(status='ACTUAL_P1_SPATIAL_CARRIER_POTENTIAL_AND_AXIAL_END_FLOAT_CONTRAST_NOT_COUPLED_PRODUCT_EQUILIBRIUM',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source=ref(m.src),land_seed=ref(land),mass_ledger=ref(m.ledger),state=ref(out/'state.json'),checks={k:bool(v) for k,v in checks.items()},optimizer_message=str(sol.message),iterations=int(sol.nit),evaluations=calls,potential_Nmm=float(m.potential(x)),stationarity_residual_Nmm=float(abs(res).max()),independent_gradient_difference_Nmm=float(abs(grad-realgrad).max()),drop_gravity_residual_Nmm=float(abs(neg).max()),conditional_carrier_wrench_N_Nmm=wrench.tolist(),lateral_cable_force_N=float(F[1]),common_axial_translation_mm=float(.05*x[13]),outlet_angle_rad=float(np.arccos(np.clip((F/m.T)@(rots[2]@m.t0),-1,1))),shoulder_radial_envelope_mm=m.shoulder_radius,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual STEP masses/centroids with explicit conditional densities; massless taut cable, planar drum tangent convention. Cable bend/clamp/strand law absent.','Existing endpoint centerline bearing inequalities are small-tilt contrasts, not exact finite cylindrical contact. Endface constraints are conservative circumscribed envelopes at original planes; exact allpart BRep required.','One common axial settling DOF, free swivel angle and12relative radialtranslation/tilt DOFs solved together. Independent sleeve/spacer axial modes and unilateral edge pressure not fully resolved.','Original rod state held fixed; measured full carrier wrench has out-of-plane moments. Rod/elasticFrame/sourceallowables/fullstroke/mesh/history/time/globalenergy/all22 remain unqualified.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},message=str(sol.message),residual=float(abs(res).max()),wrench=wrench.tolist(),axial_mm=.05*x[13],Fy=F[1])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
