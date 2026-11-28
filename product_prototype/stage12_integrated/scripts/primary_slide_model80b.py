"""New actual open planar Front guide contrast; original model files untouched.
Paired material Rail witnesses retained and explicitly subject to independent BRep
rejection. No claim of closest-point contact, physical friction or full assembly.
"""
import numpy as np
from scipy.optimize import brentq
import primary_finger_equilibrium_v7 as m
import primary_finger_tangent_v7 as t
from rod_point_jacobian import rectangle

def walls(p,*unused):
 a,na=rectangle(p,[.040,-.095],[.049,-.084])
 b,nb=rectangle(p,[.040,-.100],[.050,-.095])
 return np.array([a,b]),np.array([na,nb])

def feature_stations(v,n):
 r,p,tr,tp,er,ep,R,*_=m.state(v,n)
 def point(s,side):
  ps,a=m.rod(v[2*n:],m.LP,n,True,[s])[0]
  return R.T@(ps+side*.00015*np.array([-np.cos(a),np.sin(a)])-r[-1])+[.0504,-.084]
 knots=sorted(set([m.L,m.LP]+[x for x in np.linspace(0,m.LP,n+1) if m.L<x<m.LP]));found=set(knots)
 for side in [-1,1]:
  for left,right in zip(knots[:-1],knots[1:]):
   for axis,levels in [(0,[.040,.049,.050]),(1,[-.100,-.095,-.084])]:
    for level in levels:
     fn=lambda s:point(s,side)[axis]-level
     split=np.linspace(left,right,9)
     for a,b in zip(split[:-1],split[1:]):
      if fn(a)*fn(b)<0:found.add(float(brentq(fn,a,b,xtol=1e-15)))
 return sorted(found)

def install():
 m.walls=walls;t.walls=walls;m.feature_stations=feature_stations
 return m,t
