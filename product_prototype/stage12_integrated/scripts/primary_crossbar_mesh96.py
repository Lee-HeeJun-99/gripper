"""Existing gmsh P1 mesh with independent local R.5 surface size, new tags only."""
import gmsh,numpy as np

def meshpart(path,h,curv):
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.model.add('actual_P1_continuousbar_local_surface_contrast');v=gmsh.model.occ.importShapes(str(path));gmsh.model.occ.synchronize();volume=sum(gmsh.model.occ.getMass(d,t) for d,t in v)
 for name,value in [('Mesh.MeshSizeMin',min(h,curv) if curv else h),('Mesh.MeshSizeMax',h),('Mesh.MeshSizeFromPoints',0),('Mesh.MeshSizeFromCurvature',0),('Mesh.MeshSizeExtendFromBoundary',0)]:gmsh.option.setNumber(name,value)
 if curv:
  fields=[]
  for lo,hi in [([47.8,-7.4,-85.2],[49.2,7.4,-83.8]),([27.8,-7.8,-104.2],[28.8,-5.6,-103.2]),([27.8,5.6,-104.2],[28.8,7.8,-103.2])]:
   k=gmsh.model.mesh.field.add('Box');fields.append(k)
   for ax,l,u in zip(['X','Y','Z'],lo,hi):gmsh.model.mesh.field.setNumber(k,ax+'Min',l);gmsh.model.mesh.field.setNumber(k,ax+'Max',u)
   gmsh.model.mesh.field.setNumber(k,'VIn',curv);gmsh.model.mesh.field.setNumber(k,'VOut',h);gmsh.model.mesh.field.setNumber(k,'Thickness',h)
  k=gmsh.model.mesh.field.add('Min');gmsh.model.mesh.field.setNumbers(k,'FieldsList',fields);gmsh.model.mesh.field.setAsBackgroundMesh(k)
 gmsh.model.mesh.generate(3);nt,p,_=gmsh.model.mesh.getNodes();order=np.argsort(nt);nt=np.array(nt)[order];p=np.array(p).reshape(-1,3)[order];ty,_,el=gmsh.model.mesh.getElements(3);t=np.concatenate([np.searchsorted(nt,np.array(a).reshape(-1,4)) for k,a in zip(ty,el) if k==4]);ty,_,el=gmsh.model.mesh.getElements(2);tri=np.concatenate([np.searchsorted(nt,np.array(a).reshape(-1,3)) for k,a in zip(ty,el) if k==2]);gmsh.finalize();ids=np.unique(t);return p[ids],np.searchsorted(ids,t),np.searchsorted(ids,tri),volume
