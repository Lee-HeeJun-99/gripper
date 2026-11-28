"""Same P1 finite-arc Rail projection and full-material Terminal contact adapter.
Reuses the existing arc energy/solver. No constitutive or clearance adjustment.
Closest Rail face point is material-relative; end witnesses remain conditional.
"""
import numpy as np
import primary_shoulders_domain80 as old
m,t=old.m,old.t

def closest(data,ps):
 a,e,h,p,G=data;n=len(e);best=None
 for i in range(n):
  d=a[i+1]-a[i];length=h*(1+e[i]);normal=np.array([-np.cos(a[i]),np.sin(a[i])]);start=p[i]+.0001*normal
  candidates=[0.,1.]
  if abs(d)<1e-10:
   tangent=np.array([-np.sin(a[i]),-np.cos(a[i])]);candidates.append(float(np.clip((ps-start)@tangent/length,0,1)))
  else:
   k=d/length;centre=p[i]+normal/k;theta=np.arctan2((ps-centre)[1],-(ps-centre)[0])
   for ang in [theta,theta+np.pi]:
    for turn in [-2,-1,0,1,2]:
     f=(ang+turn*2*np.pi-a[i])/d
     if 0<f<1:candidates.append(float(f))
  for f in candidates:
   s=(i+f)*h;pr,Jr,nr,dnr=t.point(data,s,.0001);dist=float((ps-pr)@(ps-pr))
   if best is None or dist<best[0]:best=(dist,s,pr,Jr,nr,dnr,i,f)
 return best

def stations(n,dense):return np.array(sorted(set(np.linspace(0,m.LP,dense*n+1)[1:].tolist()+[m.LP]+[s for s in m.EXTRA_POINTS if 0<=s<=m.LP])))

def constraints(v,n,delta,dense=2):
 r,p,R,dR,jr,P,JP,tip,Jtip,direction=t.terminal(v,n);g=[];labels=[]
 for s in stations(n,dense):
  ps,Jp,_,_=t.point(p,s,-.00015);_,sr,pr,Jr,nr,dnr,_,_=closest(r,ps)
  g.append(float((ps-pr)@nr));labels.append(('interface',float(s)))
 for s in stations(n,dense):
  for side in [-1,1]:
   ps,*_=t.point(p,s,side*.00015);local=R.T@(ps-r[3][-1])+[.0504,-.095];val,_=old.planar.walls(local)
   g.extend(val.tolist());labels.extend([('terminal_'+str(side)+'_'+str(j),float(s)) for j in range(len(val))])
 if delta is not None:g.append(float(tip[0]-(.050-delta)));labels.append(('object',0.))
 return np.array(g),labels

def jac(v,n,delta,dense=2):
 r,p,R,dR,jr,P,JP,tip,Jtip,direction=t.terminal(v,n);rows=[]
 for s in stations(n,dense):
  ps,Jp,_,_=t.point(p,s,-.00015);_,sr,pr,Jr,nr,dnr,_,_=closest(r,ps)
  row=np.zeros(4*n);row[:2*n]=-nr@Jr+(ps-pr)@dnr;row[2*n:]=nr@Jp;rows.append(row)
 for s in stations(n,dense):
  for side in [-1,1]:
   ps,Jp,_,_=t.point(p,s,side*.00015);J=np.zeros((2,4*n));J[:,2*n:]=Jp
   local=R.T@(ps-r[3][-1])+[.0504,-.095];JL=R.T@(J-jr);JL[:,n-1]+=dR.T@(ps-r[3][-1]);_,N=old.planar.walls(local);rows.extend(N@JL)
 if delta is not None:rows.append(Jtip[0])
 return np.array(rows)

def features(v,n):
 # Exact circular-side candidates for coordinate-plane and corner-distance extrema.
 r,p,R,dR,jr,*_=t.terminal(v,n);a,e,h,nodes,G=p;found={0.,m.LP}
 corners=[np.array([x,z]) for lo,hi in [([.040,-.101],[.049,-.084]),([.0505,-.100],[.054,-.095])] for x in [lo[0],hi[0]] for z in [lo[1],hi[1]]]
 for i in range(n):
  found.update([i*h,(i+1)*h]);d=a[i+1]-a[i]
  if abs(d)<1e-10:continue
  k=d/(h*(1+e[i]));centre=nodes[i]+np.array([-np.cos(a[i]),np.sin(a[i])])/k
  # Local tangent coordinate extrema, plus stationary distance to every finite corner.
  angles=[r[0][-1]+j*np.pi/2 for j in range(4)]
  for corner in corners:
   world=r[3][-1]+R@(corner-[.0504,-.095]);u=world-centre;theta=np.arctan2(u[1],-u[0]);angles.extend([theta,theta+np.pi])
  for angle in angles:
   for turn in range(-2,3):
    f=(angle+turn*2*np.pi-a[i])/d
    if 0<f<1:found.add(float((i+f)*h))
 return sorted(found)

def install():
 old.install();m.constraints=constraints;t.constraints_jac=jac;m.feature_stations=features
 return m,t
