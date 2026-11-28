"""Conditional monotone DIN-shape disc/bolt series complementary energy.
Shape normalized to source209N@.225mm only; not a calibrated force law.
Rigid seats are an explicit axial reduction; no seat strength/bending credit.
"""
import numpy as np
from scipy.optimize import minimize,root,linprog
H=.3;T=.4;K=200000*14.2/16.475
C=209/(.225*((H-.225)*(H-.225/2)+T*T))
def force(s):return C*s*((H-s)*(H-s/2)+T*T)
def tangent(s):return C*(H*H+T*T-3*H*s+1.5*s*s)
def inverse(f):
 s=np.clip(np.asarray(f)/force(H)*H,0,H)
 for i in range(12):s=np.clip(s-(force(s)-f)/tangent(s),0,H)
 return s

def complementary(f):
 s=inverse(f);U=C*((H*H+T*T)*s*s/2-H*s**3/2+s**4/8)
 return f*s-U+f*f/(2*K)
def closure(f):return inverse(f)+f/K

def solve(C0,d,ae,be,boltids,delta,initial=None):
 nc=len(d);upper=np.full(nc,np.inf);upper[boltids]=force(H);lp=linprog(np.zeros(nc),A_eq=ae,b_eq=be,bounds=list(zip(np.zeros(nc),upper)),method='highs')
 if not lp.success:raise RuntimeError('No nonnegative equilibrium within unflattened disc force domain: '+lp.message)
 def fun(x):return (.5*x@C0@x+d@x+sum(complementary(x[boltids]))-delta*sum(x[boltids]))/.001
 def grad(x):
  g=C0@x+d;g[boltids]+=closure(x[boltids])-delta;return g/.001
 initial=lp.x if initial is None else np.clip(initial,0,upper)
 opt=minimize(fun,initial,jac=grad,method='SLSQP',bounds=list(zip(np.zeros(nc),upper)),constraints=[dict(type='eq',fun=lambda x:ae@x-be,jac=lambda x:ae)],options=dict(ftol=1e-12,maxiter=300))
 x=opt.x;active=np.where(x>1e-7)[0];lm=np.linalg.lstsq(ae[:,active].T,-grad(x)[active]*.001,rcond=None)[0]
 def eq(z):
  xx=np.zeros(nc);xx[active]=z[:len(active)];g=grad(xx)*.001+ae.T@z[len(active):];return np.r_[g[active]/.001,ae@xx-be]
 pol=root(eq,np.r_[x[active],lm],tol=1e-10,options={'maxfev':1800});xx=np.zeros(nc);xx[active]=pol.x[:len(active)];lmp=pol.x[len(active):]
 # Retain only a bounded physical-domain polishing state; acceptance still checks all inequalities.
 used=bool(pol.success and np.min(xx)>=-1e-9 and np.max(xx[boltids])<=force(H))
 if used:x,lm=xx,lmp
 g=grad(x)*.001+ae.T@lm
 return x,lm,g,dict(success=bool(opt.success or used),message=str(opt.message),iterations=int(opt.nit),polish_success=bool(pol.success),polish_used=used,polish_residual=float(np.max(abs(eq(pol.x)))),bound_flat_force_N=float(force(H)),closure_mm=closure(x[boltids]).tolist(),disc_deflection_mm=inverse(x[boltids]).tolist(),disc_tangent_N_per_mm=tangent(inverse(x[boltids])).tolist(),series_energy_Nmm=float(sum(complementary(x[boltids]))),source_normalized_only=True)
