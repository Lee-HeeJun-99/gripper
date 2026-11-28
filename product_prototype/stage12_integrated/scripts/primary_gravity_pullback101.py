"""Material-owned partial selfweight pullback; actual STEP slice masses, existing arc kinematics."""
import json
import numpy as np
from baseline_registry import ROOT,ref
from primary_tabs_independent80 import independent
SOURCE=ROOT/'validation/integrated/primaryP1_materialgravity101a/quadratures.json'
NODES=None
BINS='40'
FACTOR=1.
G=np.array([0.,-9.80665])
def nodes():
 global NODES
 if NODES is None:NODES=json.loads(SOURCE.read_text())['levels']
 return NODES[BINS]
def analytic(v,n,t):
 q=t.terminal(v,n);out=np.zeros(4*n);potential=0.;positions=[]
 for r in nodes():
  mode=r['mode'];c=np.array(r['centroid_mm'])[[0,2]]*.001;J=np.zeros((2,4*n))
  if mode=='fixed':x=c
  elif mode=='terminal':
   off=c-[.0504,-.095];x=q[0][3][-1]+q[2]@off;J=q[4].copy();J[:,n-1]+=q[3]@off
  else:
   pp,j,_,_=t.point(q[1 if mode=='pet' else 0],r['station_m'],r['offset_m']);x=pp;offset=2*n if mode=='pet' else 0;J[:,offset:offset+2*n]=j
  force=FACTOR*r['mass_kg']*G;out-=force@J;potential-=force@x;positions.append(dict(part_ID=r['part_ID'],mode=mode,mass_kg=r['mass_kg'],loaded_XZ_m=x.tolist(),force_XZ_N=force.tolist()))
 return out,potential,positions
def independent_potential(v,n):
 # Independent sin/cos+sinc integration, complex differentiable. No analytic Jacobian reused.
 data,_,_=independent(v,n);a=data[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);U=0.
 for r in nodes():
  mode=r['mode'];c=np.array(r['centroid_mm'])[[0,2]]*.001
  if mode=='fixed':x=c
  elif mode=='terminal':x=data[0][0][-1]+R@(c-[.0504,-.095])
  else:
   d=data[1 if mode=='pet' else 0];length=.0862 if mode=='pet' else .088;h=length/n;s=r['station_m'];i=min(int(s/h),n-1);f=(s-i*h)/h;aa=d[1][i];bb=aa+f*(d[1][i+1]-aa);mid=(aa+bb)/2
   x=d[0][i]-h*f*(1+d[2][i])*np.sinc((bb-aa)/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+r['offset_m']*np.array([-np.cos(bb),np.sin(bb)])
  U-=FACTOR*r['mass_kg']*(G@x)
 return U
