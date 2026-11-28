"""Finite planar shared-face extrema for current P1 P1-tetra Front only.
Actual validated rectangular seats and circular locating seat, no general solver.
"""
import numpy as np
from primary_shoulder_elastic73b import clip

def features(p,tri,patches,u=None):
 out=[]
 for pi,patch in enumerate(patches):
  ax=patch['axis'];ot=patch['other'];bb=np.array(patch['bounds_mm']);normal=np.array(patch['normal']);tt=tri[np.all(abs(p[tri,ax]-bb[ax])<1e-8,axis=1)]
  for nd in tt:
   xyz=p[nd];qs=[]
   if patch['type']=='rectangle':
    poly=list(np.eye(3))
    for aa in ot:
     for limit,sign in [(bb[aa],1),(bb[aa+3],-1)]:poly=clip(poly,xyz,aa,limit,sign)
    if len(poly)>=3:qs=poly
   else:
    center=np.array(patch['centroid_mm'])[ot];rad=(bb[ot[0]+3]-bb[ot[0]])/2;zz=xyz[:,ot];imat=np.linalg.inv(np.c_[np.ones(3),zz].T)
    for j in range(3):
     if np.linalg.norm(zz[j]-center)<=rad+1e-12:qs.append(np.eye(3)[j])
    for a,b in [(0,1),(1,2),(2,0)]:
     dv=zz[b]-zz[a];rel=zz[a]-center
     for root in np.roots([dv@dv,2*dv@rel,rel@rel-rad*rad]):
      if abs(root.imag)<1e-12 and 0<=root.real<=1:qs.append((1-root.real)*np.eye(3)[a]+root.real*np.eye(3)[b])
    if u is not None:
     aff=np.linalg.solve(np.c_[np.ones(3),zz],u[nd]@normal);vv=aff[1:];norm=np.linalg.norm(vv);directions=[vv/norm,-vv/norm] if norm>1e-20 else []
    else:directions=[np.array([1.,0]),np.array([0.,1.]),np.array([-1.,0]),np.array([0.,-1.])]
    for direction in directions:
     q=imat@np.r_[1.,center+rad*direction]
     if q.min()>=-1e-12:qs.append(q)
   for bary in qs:
    pt=bary@xyz;gap=float((bary@u[nd])@normal) if u is not None else None
    out.append(dict(nodes=nd.tolist(),weights=np.asarray(bary).tolist(),point_mm=pt.tolist(),normal=normal.tolist(),owner=patch['owner'],patch=pi,gap_mm=gap))
 return out
