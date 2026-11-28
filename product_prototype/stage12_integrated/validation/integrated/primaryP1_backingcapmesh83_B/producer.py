"""Full actual separate fixture normal-port compliance with free rigid-body gauges.
Self equilibrated normal tractions on finite real faces, no fixed mesh node.
Unit pitch transfer is a material-dependent reference, not worst-case fixture.
"""
import sys,json,shutil,time,os
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.optimize import linprog
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from primary_backing_mesh83 import meshpart
from primary_shoulder_elastic73b import skew,clip
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(h,tag,candidate):
 start=time.monotonic();h=float(h);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());step=REPO/d['part_references']['F0_TERMINAL_FRONT']['path'];deps=[ROOT/'scripts/primary_backing_mesh83.py',ROOT/'scripts/primary_shoulder_elastic73b.py'];dump(out/'inputs.json',dict(candidate=ref(cp),STEP=ref(step),dependencies=[ref(p) for p in deps],prescribed=dict(unit_axial_cap_opening_N=1,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,force_tolerance_N=1e-8,energy_absolute_tolerance_Nmm=1e-10,spatial_relative_max=.01),physical_fixed_DOF=0,mesh_far_field_mm=float(os.environ.get("REGRIP_FAR_MM","1")),local_lip_size_mm=h,global_mesh_qualified=False,fixture_or_host_stiffness=None))
 p,t,tri,Vcad=meshpart(step,h,0);N=3*len(p)
 # Facet-area exact P1 forcepullback over rectangles, clipped geometrically.
 # No nearest-node force projection; all resultants use actualpatchcentroids.
 origin=np.array([50.4,0.,-97.5]);patches=[];columns=[]
 def patch(name,z,rect,sign):
  f=np.zeros((len(p),3));area=0.;r0,r1,s0,s1=rect
  ids=tri[np.all(abs(p[tri,2]-z)<1e-8,axis=1)]
  for nd in ids:
   poly=list(np.eye(3))
   for ax,lim,ss in [(0,r0,1),(0,r1,-1),(1,s0,1),(1,s1,-1)]:
    poly=clip(poly,p[nd],ax,lim,ss)
    if not poly:break
   if len(poly)<3:continue
   for a,b in zip(poly[1:-1],poly[2:]):
    weights=np.array([poly[0],a,b]);xyz=weights@p[nd];ar=np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))/2
    if ar<=1e-16:continue
    area+=ar;np.add.at(f[:,2],nd,sign*ar*weights.mean(0))
  if area<=1e-8:raise ValueError('No finite actualface patch '+name)
  f/=area;w=np.r_[f.sum(0),np.cross(p-origin,f).sum(0)];patches.append(dict(name=name,z_mm=z,rect_mm=list(rect),normal_sign=sign,area_mm2=float(area),wrench_per_N=w.tolist()));columns.append(f.ravel());return len(patches)-1
 rootids=[patch('upper_cap_L',-95.,(50.3,50.5,-10.5,-7.3),1),patch('upper_cap_R',-95.,(50.3,50.5,7.3,10.5),1)]
 baseids=[patch('lower_cap_L',-100.,(50.3,50.5,-10.5,-7.3),-1),patch('lower_cap_R',-100.,(50.3,50.5,7.3,10.5),-1)]
 C=np.array(columns).T;W=np.array([r['wrench_per_N'] for r in patches]).T;dump(out/'ports.json',dict(patches=patches,root_ids=rootids,base_ids=baseids))
 np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,boundary_triangles=tri,f_1=(C@np.full(len(patches),.5)).reshape(-1,3))
 dump(out/'summary.json',dict(status='ACTUAL_FULL_TERMINAL_MESH_AND_EXACT_P1_LOAD_ONLY_NOT_SOLVED',candidate_reference=ref(cp),STEP=ref(step),inputs=ref(out/'inputs.json'),producer=ref(out/'producer.py'),ports=ref(out/'ports.json'),field=ref(out/'field.npz'),h_mm=h,nodes=int(len(p)),tetra=int(len(t)),rows=[dict(port_tractions_N=[.5]*len(patches))],physical_fixed_DOF=0,whole_system_release=False))
 return 0
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
