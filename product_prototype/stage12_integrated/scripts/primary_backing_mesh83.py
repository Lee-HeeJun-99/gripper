"""Whole actual Terminal affine tetra mesh with explicit tab lip resolution.
Far field stays1mm. Local contrasts are not a global spatial certificate.
"""
import numpy as np
import gmsh
import os

def meshpart(path,h,curv):
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.model.add('whole_actual_Terminal_local_positive_tab_lips');v=gmsh.model.occ.importShapes(str(path));gmsh.model.occ.synchronize();volume=sum(gmsh.model.occ.getMass(d,t) for d,t in v)
 for name,value in [('Mesh.MeshSizeMin',h),('Mesh.MeshSizeMax',float(os.environ.get('REGRIP_FAR_MM','1'))),('Mesh.MeshSizeFromPoints',0),('Mesh.MeshSizeFromCurvature',0),('Mesh.MeshSizeExtendFromBoundary',0)]:gmsh.option.setNumber(name,value)
 fields=[]
 for ymin,ymax in [(-11.1,-7.2),(7.2,11.1)]:
  f=gmsh.model.mesh.field.add('Box');fields.append(f)
  for name,value in [('VIn',h),('VOut',float(os.environ.get('REGRIP_FAR_MM','1'))),('XMin',48.8),('XMax',50.6),('YMin',ymin-.5),('YMax',ymax+.5),('ZMin',-101.1),('ZMax',-93.9),('Thickness',.5)]:gmsh.model.mesh.field.setNumber(f,name,value)
 f=gmsh.model.mesh.field.add('Min');gmsh.model.mesh.field.setNumbers(f,'FieldsList',fields);gmsh.model.mesh.field.setAsBackgroundMesh(f);gmsh.model.mesh.generate(3);nt,p,_=gmsh.model.mesh.getNodes();order=np.argsort(nt);nt=np.array(nt)[order];p=np.array(p).reshape(-1,3)[order];ty,_,el=gmsh.model.mesh.getElements(3);t=np.concatenate([np.searchsorted(nt,np.array(a).reshape(-1,4)) for k,a in zip(ty,el) if k==4]);ty,_,el=gmsh.model.mesh.getElements(2);tri=np.concatenate([np.searchsorted(nt,np.array(a).reshape(-1,3)) for k,a in zip(ty,el) if k==2]);gmsh.finalize();ids=np.unique(t);return p[ids],np.searchsorted(ids,t),np.searchsorted(ids,tri),volume
