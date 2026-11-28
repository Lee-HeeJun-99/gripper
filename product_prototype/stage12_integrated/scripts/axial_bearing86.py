"""Finite affine compressive bearing pressure with a specified real bolt axis.
Exactly integrates P1 shape functions, including surface second moments.
No balancing moment/tie added: pressure itself must be nonnegative on fullface.
"""
import numpy as np
from primary_anchor_contact38 import planar_triangles,tri_shape,bary,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from incremental_stage1 import bounds

def axial_map(body,face,value,d,axis_xy,col,F):
 ar,c,cov=surface_moment(face);bb=np.array(bounds(face));rhs=ar*(np.array(axis_xy)-c[:2]);grad=np.linalg.solve(cov[:2,:2],rhs);a=np.r_[grad,0.];corners=np.array([[x,y,0] for x in [bb[0],bb[3]] for y in [bb[1],bb[4]]]);lower=float(min(1+(q-c)@a for q in corners));assert lower>=0,('Negative finite bearing pressure',lower)
 total=0.;moment=np.zeros(3);journal=[]
 for nd,pts in planar_triangles(body,2,value):
  if any(pts[:,k].max()<bb[k]-1e-8 or pts[:,k].min()>bb[k+3]+1e-8 for k in [0,1]):continue
  shape=BRepAlgoAPI_Common(face,tri_shape(pts)).Shape();area,q,cv=surface_moment(shape)
  if area<1e-11:continue
  weights=bary(pts,q);pinv=np.linalg.pinv((pts[1:]-pts[0]).T);grads=np.vstack([-pinv.sum(0),pinv]);density=1+(q-c)@a;integrals=(area*weights*density+grads@cv@a)/ar
  assert integrals.min()>-1e-10
  for node,wt in zip(nd,integrals):F[3*node:3*node+3,col]+=wt*d
  load=area*density/ar;total+=load;moment+=(area*density*q+cv@a)/ar;journal.append(dict(nodes=nd.tolist(),P1_normalized_force_integral=integrals.tolist(),area_mm2=area,centroid_mm=q.tolist(),central_second_moment_mm4=cv.tolist()))
 assert abs(total-1)<1e-8
 return dict(integrated_area_mm2=ar,centroid_mm=(moment/total).tolist(),normalized_direction=d.tolist(),quadrature=journal,affine_pressure=dict(origin_mm=c.tolist(),gradient_per_mm=a.tolist(),normalization_area_mm2=ar,minimum_factor_over_enclosing_rectangle=lower,resultant_axis_xy_mm=list(axis_xy),fullfinite_nonnegative_proved=True),source_law='Fixed physically admissible affine compressive bearing trace, pureaxialresultant at actual boltaxis. Not head/nut elasticcontact solution.')
