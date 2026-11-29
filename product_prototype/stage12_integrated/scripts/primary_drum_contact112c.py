"""P1-specific whole finished cable discrete bending/contact contrast.
Existing scipy constrained mechanics, exact material lengths, source spool floor.
No prescribed free departure, point couple, or fabricated product equilibrium.
"""
import sys,json,shutil,time
import numpy as np
from scipy.optimize import minimize,nnls,root
from scipy.interpolate import CubicSpline
from baseline_registry import ROOT,REPO,ref,dump
from primary_module_design import route,Ry
from primary_islands92c import stop
TASK='goal_primary_locknut110a_finite_bending_drum_departure_and_same_specimen_operating_load112'
CP=ROOT/'cad/exports/primaryP1_locknut110a/definition.json'
class Cable:
 def __init__(self,n,label,offset=0.):
  self.n=n;self.label=label;self.src=ROOT/'validation/integrated/primaryP1_bendrod111_50slip';self.c=json.loads((self.src/'carrier.json').read_text());self.f=json.loads((self.src/'finite_cable_field.json').read_text());self.b=json.loads((ROOT/'validation/integrated/primaryP1_bendrodwire111_50slip/summary.json').read_text());self.E=np.array(self.c['exit_mm']);self.eta=self.b['rotor_angle_rad']+float(offset);self.R=Ry(self.eta);self.C=np.array([0.,0.,20.]);self.Q=np.array(self.c['drum_contact_mm']);self.phi=np.arctan2((self.Q-self.C)[2],self.Q[0]);self.start=np.pi/2-self.eta;self.radius=10.93+.25
  self.EI=49*193000*np.pi*(.5/9)**4/64 if label=='slip' else 193000*np.pi*.5**4/64
  ledger=ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json';wire=next(r for r in json.loads(ledger.read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');self.L=route(0)['free']+6;self.mu=wire['conditional_mass_kg']/self.L
  nt=max(4,n//12);na=max(12,n//3);nf=n-nt-na;tail=self.C+(self.R@(np.c_[np.linspace(-6,0,nt+1),np.zeros(nt+1),np.full(nt+1,11.25)]).T).T
  angles=np.linspace(self.start,self.phi,na+1);arc=self.C+np.c_[11.25*np.cos(angles),np.zeros(na+1),11.25*np.sin(angles)]
  curve=np.load(self.src/'finite_curve.npz')['curve_mm'][::-1];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))];lead=CubicSpline(s/s[-1],curve)(np.linspace(0,1,nf+1));lead[0]=self.Q;lead[-1]=self.E
  self.p0=np.vstack([tail,arc[1:],lead[1:]]);self.h=np.r_[np.full(nt,6/nt),np.full(na,(self.L-6-self.f['length_mm'])/na),np.full(nf,self.f['length_mm']/nf)];assert abs(self.h.sum()-self.L)<1e-8
  self.p0[1]=self.p0[0]+self.h[0]*(self.R@np.array([1.,0,0]));self.tend=-np.array(self.c['rotations'][2])@route(0)['t'];self.p0[-2]=self.E-self.h[-1]*self.tend;self.free=np.arange(2,n-1);self.ids=np.arange(1,n-1);self.mass=np.r_[self.h[0]/2,(self.h[:-1]+self.h[1:])/2,self.h[-1]/2]*self.mu
 def points(self,x):
  p=self.p0.copy();p[self.free]=x.reshape(-1,3);return p
 def energy(self,x,grad=False):
  p=self.points(x);d=np.diff(p,axis=0);t=d/self.h[:,None];dt=np.diff(t,axis=0);coef=self.EI/(self.h[:-1]+self.h[1:]);U=np.sum(coef[:,None]*dt*dt)+np.sum(self.mass*9.80665*p[:,2]);gt=np.zeros_like(t);gt[:-1]-=2*coef[:,None]*dt;gt[1:]+=2*coef[:,None]*dt;gd=gt/self.h[:,None];gp=np.zeros_like(p);gp[:-1]-=gd;gp[1:]+=gd;gp[:,2]+=self.mass*9.80665
  return (float(U),gp) if grad else float(U)
 def eq(self,x,jac=False):
  p=self.points(x);d=np.diff(p,axis=0);val=(np.sum(d*d,axis=1)-self.h**2)/(2*self.h);J=np.zeros((self.n,len(p),3));ix=np.arange(self.n);J[ix,ix]=-d/self.h[:,None];J[ix,ix+1]=d/self.h[:,None];return J[self.ids][:,self.free,:].reshape(len(self.ids),-1) if jac else val[self.ids]
 def gap(self,x,jac=False):
  p=self.points(x);a=(p[:-1]-self.C)[:,[0,2]];b=(p[1:]-self.C)[:,[0,2]];d=b-a;u=np.clip(-np.sum(a*d,axis=1)/np.sum(d*d,axis=1),0,1);r=a+u[:,None]*d;val=(np.sum(r*r,axis=1)-self.radius**2)/(2*self.radius);J=np.zeros((self.n,len(p),3));ix=np.arange(self.n)
  for k,axis in enumerate([0,2]):J[ix,ix,axis]=(1-u)*r[:,k]/self.radius;J[ix,ix+1,axis]=u*r[:,k]/self.radius
  return J[:,self.free,:].reshape(self.n,-1) if jac else val

def main(tag,n='72',label='slip',seed='',offset='0'):
 stop();started=time.monotonic();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');m=Cable(int(n),label,float(offset));assert all(ref(REPO/r['path'])==r for r in json.loads(CP.read_text())['part_references'].values());x=m.p0[m.free].ravel();calls=0
 if seed:
  s=np.load(ROOT/'validation/integrated'/seed/'solution.npz');oldp=s['points_mm'];oldh=s['material_edges_mm'];p=CubicSpline(np.r_[0,np.cumsum(oldh)],oldp)(np.r_[0,np.cumsum(m.h)]);x=p[m.free].ravel()
 def callback(x):
  nonlocal calls
  calls+=1;stop()
  if calls%50==0:print('ITER',calls,'U',m.energy(x),'eq',max(abs(m.eq(x))),'gap',min(m.gap(x)),flush=True)
 sol=minimize(m.energy,x,jac=lambda x:m.energy(x,True)[1][m.free].ravel(),method='SLSQP',constraints=[dict(type='eq',fun=m.eq,jac=lambda x:m.eq(x,True)),dict(type='ineq',fun=m.gap,jac=lambda x:m.gap(x,True))],callback=callback,options=dict(ftol=1e-13,maxiter=900));x=sol.x;polish={};
 # Refine actual active unilateral equations, never tolerance relaxation.
 g0=m.gap(x);act=np.flatnonzero(g0<1e-7);J0=m.eq(x,True);G0=m.gap(x,True);v0=np.linalg.lstsq(np.c_[J0.T,-G0[act].T],-m.energy(x,True)[1][m.free].ravel(),rcond=1e-12)[0];nx=len(x);ne=len(m.ids)
 def kkt(z):
  xx=z[:nx];return np.r_[m.energy(xx,True)[1][m.free].ravel()+m.eq(xx,True).T@z[nx:nx+ne]-m.gap(xx,True)[act].T@z[nx+ne:],m.eq(xx),m.gap(xx)[act]]
 pol=root(kkt,np.r_[x,v0],tol=1e-10,options={'maxfev':1200});rr=kkt(pol.x);accept=bool(max(abs(rr))<1e-8 and min(m.gap(pol.x[:nx]))>=-1e-9 and min(pol.x[nx+ne:])>=0);polish=dict(success=bool(pol.success),message=str(pol.message),nfev=int(pol.nfev),residual=float(max(abs(rr))),accepted=accept)
 if accept:x=pol.x[:nx]
 p=m.points(x);U,grad=m.energy(x,True);eq=m.eq(x);g=m.gap(x);J=m.eq(x,True);G=m.gap(x,True);active=np.flatnonzero(g<1e-7);A=np.c_[J.T,-G[active].T];mult=np.linalg.lstsq(A,-grad[m.free].ravel(),rcond=1e-12)[0];lam=mult[:len(m.ids)];dual=mult[len(m.ids):];station=grad[m.free].ravel()+J.T@lam-G[active].T@dual
 # Whole force/moment from exact gradients and distributed line weight. Boundary
 # reaction ports include prescribed nipple tangents, NEVER a clamp at departure.
 fullJ=np.zeros_like(p);d=np.diff(p,axis=0);z=np.zeros(m.n);z[m.ids]=lam
 fullJ[:-1]-=z[:,None]*d/m.h[:,None];fullJ[1:]+=z[:,None]*d/m.h[:,None]
 # Recover full contact Jacobian including fixed boundary nodes independently.
 a=(p[:-1]-m.C)[:,[0,2]];b=(p[1:]-m.C)[:,[0,2]];dd=b-a;uu=np.clip(-np.sum(a*dd,axis=1)/np.sum(dd*dd,axis=1),0,1);rad=a+uu[:,None]*dd;contact=np.zeros_like(p)
 for k,du in zip(active,dual):
  f=np.array([rad[k,0],0,rad[k,1]])/m.radius*du;contact[k]+=(1-uu[k])*f;contact[k+1]+=uu[k]*f
 residual=grad+fullJ-contact;fixed=[0,1,m.n-1,m.n];ports=[]
 for name,ii,origin in [('drum_nipple',[0,1],p[0]),('terminal',[m.n-1,m.n],p[-1])]:
  f=residual[ii];ports.append(dict(name=name,origin_mm=origin.tolist(),force_on_cable_N=f.sum(axis=0).tolist(),moment_on_cable_Nmm=np.cross(p[ii]-origin,f).sum(axis=0).tolist()))
 weight=np.c_[np.zeros(len(p)),np.zeros(len(p)),-m.mass*9.80665];external=weight+contact;external[fixed]+=residual[fixed];ferr=external.sum(axis=0);merr=np.cross(p-m.C,external).sum(axis=0);np.savez_compressed(out/'solution.npz',points_mm=p,material_edges_mm=m.h,lambda_length=lam,active_contact_edges=active,contact_dual_N=dual,contact_forces_N=contact)
 checks=dict(optimizer=bool(sol.success),material_lengths=max(abs(eq))<1e-9,whole_finished_length=abs(m.h.sum()-m.L)<1e-9,actual_floor_nonpenetration=min(g)>=-1e-9,positive_contact_duals=bool(len(dual) and min(dual)>=0),stationarity=float(max(abs(station)))<1e-8,complementarity=bool(len(dual) and max(abs(dual*g[active]))<1e-8),whole_force=float(max(abs(ferr)))<1e-8,whole_moment=float(max(abs(merr)))<1e-8,full_product_equilibrium=False)
 dump(out/'summary.json',dict(status='ACTUAL_P1_WHOLE_FINISHED_CABLE_UNILATERAL_DRUM_CONTACT_HELD_PRODUCT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_rod_carrier=ref(m.src/'carrier.json'),source_rotor=ref(ROOT/'validation/integrated/primaryP1_bendrodwire111_50slip/summary.json'),source_mass=ref(ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json'),solution=ref(out/'solution.npz'),mesh_edges=m.n,case=label,EI_Nmm2=m.EI,EI_conditional_not_certified=True,floor_radius_mm=10.93,cable_radius_mm=.25,actual_obstacle_centerline_radius_mm=m.radius,archived_centerline_radius_mm=11.25,finished_material_length_mm=m.L,rotor_angle_rad=m.eta,rotor_R=m.R.tolist(),optimizer_message=str(sol.message),iterations=int(sol.nit),active_KKT_polish=polish,rotor_offset_rad=float(offset),elapsed_s=time.monotonic()-started,checks={k:bool(v) for k,v in checks.items()},stationarity_N=float(max(abs(station))),max_length_error_mm=float(max(abs(eq))),minimum_gap_mm=float(min(g)),force_balance_error_N=ferr.tolist(),moment_balance_error_Nmm=merr.tolist(),energy_Nmm=U,contact_edges=active.tolist(),contact_dual_N=dual.tolist(),ports=ports,contact_force_on_cable_N=contact.sum(axis=0).tolist(),contact_moment_on_cable_Nmm=np.cross(p-m.C,contact).sum(axis=0).tolist(),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Same actual102part P1 rotor/terminal pose held; full material cable includes sixmm tail, wrap and free span. No prescribed departure location/tangent/point couple. Actual nipple endpoint tangent constraints require source retention/moment capacity, not qualified.','Discrete inextensible quadratic tangent bending with exact segment-cylinder contact. Polyline is not smooth rope; finite element contact and bending convergence mandatory. Assumed isotropic EI and original conditional mass, not source finished7x7 stiffness or metalfill.','Infinite floor cylinder only; real axial groove, nipple pockets and allproduct interference require exact CAD check. Fixed pose does not recouple14DOFcarrier/64elementrod, Frame or fixture.','Mesh1percent,time.1percent/history/globalenergy/Stage1/sourceallowables/motor protection/final3Finger and all22 unchanged.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},stationarity_N=float(max(abs(station))),ports=ports)),flush=True);return 0 if all(v for k,v in checks.items() if k!='full_product_equilibrium') else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
