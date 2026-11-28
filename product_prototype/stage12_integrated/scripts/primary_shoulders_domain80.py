"""Full PET material-domain planar Terminal contact for actual slide80b.
Same existing force/energy/solver; correct the inherited s>=RailLength omission.
No material change, clearance fit, or changed physical criterion.
"""
import numpy as np
import primary_shoulders_planar80 as planar
m,t=planar.m,planar.t

def constraints(v,n,delta,dense=2):
 r,p,tr,tp,er,ep,R,P,tip,direction,free=m.state(v,n)
 stations=np.array(sorted(set(np.linspace(0,m.LP,dense*n+1)[1:].tolist()+[m.L]+m.EXTRA_POINTS)))
 rr=m.rod(v[:2*n],m.L,n,stations=stations);pp=m.rod(v[2*n:],m.LP,n,True,stations)
 g=[];labels=[]
 for s,(pr,a),(ps,b) in zip(stations,rr,pp):
  nr=np.array([-np.cos(a),np.sin(a)]);np_=np.array([-np.cos(b),np.sin(b)])
  g.append(float((ps-.00015*np_-pr-.0001*nr)@nr));labels.append(('interface',float(s)))
 for s,(ps,a) in zip(stations,pp):
  for side in [-1,1]:
   z=ps+side*.00015*np.array([-np.cos(a),np.sin(a)])
   local=R.T@(z-r[-1])+[.0504,-.095];val,_=planar.walls(local)
   g.extend(val.tolist());labels.extend([('terminal_'+str(side)+'_'+str(j),float(s)) for j in range(len(val))])
 if delta is not None:g.append(float(tip[0]-(.050-delta)));labels.append(('object',0.))
 return np.array(g),labels

def jac(v,n,delta,dense=2):
 r,p,R,dR,jr,P,JP,tip,Jtip,direction=t.terminal(v,n);rows=[]
 stations=np.array(sorted(set(np.linspace(0,m.LP,dense*n+1)[1:].tolist()+[m.L]+m.EXTRA_POINTS)))
 for s in stations:
  pr,Jr,nr,dnr=t.point(r,s,.0001);ps,Jp,np_,dnp=t.point(p,s,-.00015)
  row=np.zeros(4*n);row[:2*n]=-nr@Jr+(ps-pr)@dnr;row[2*n:]=nr@Jp;rows.append(row)
 for s in stations:
  for side in [-1,1]:
   ps,Jp,_,_=t.point(p,s,side*.00015);J=np.zeros((2,4*n));J[:,2*n:]=Jp
   local=R.T@(ps-r[3][-1])+[.0504,-.095];JL=R.T@(J-jr);JL[:,n-1]+=dR.T@(ps-r[3][-1]);_,N=planar.walls(local);rows.extend(N@JL)
 if delta is not None:rows.append(Jtip[0])
 return np.array(rows)

def features(v,n):
 # Reuse the planar root finder over every PET element, including s<RailLength.
 from scipy.optimize import brentq,minimize_scalar
 r,p,tr,tp,er,ep,R,*_=m.state(v,n)
 def point(s,side):
  ps,a=m.rod(v[2*n:],m.LP,n,True,[s])[0]
  return R.T@(ps+side*.00015*np.array([-np.cos(a),np.sin(a)])-r[-1])+[.0504,-.095]
 knots=sorted(set([0,m.L,m.LP]+list(np.linspace(0,m.LP,n+1))));found={m.L,m.LP}
 for side in [-1,1]:
  for left,right in zip(knots[:-1],knots[1:]):
   for axis,levels in [(0,[.040,.049,.0505,.054]),(1,[-.101,-.100,-.095,-.084])]:
    for level in levels:
     fn=lambda s:point(s,side)[axis]-level;split=np.linspace(left,right,5)
     for a,b in zip(split[:-1],split[1:]):
      if fn(a)*fn(b)<0:found.add(float(brentq(fn,a,b,xtol=1e-15)))
   # Continuous one-dimensional bounded minima supplement fixed material samples;
   # actual BRep rejection remains independent and mandatory.
   for j in range(2):
    fn=lambda s:planar.walls(point(s,side))[0][j]
    opt=minimize_scalar(fn,bounds=(left,right),method='bounded',options={'xatol':1e-14})
    if opt.fun<1e-7:found.add(float(opt.x))
 return sorted(found)

def install():
 planar.install();m.constraints=constraints;t.constraints_jac=jac;m.feature_stations=features
 return m,t
