"""Full actual separate fixture normal-port compliance with free rigid-body gauges.
Self equilibrated normal tractions on finite real faces, no fixed mesh node.
Unit pitch transfer is a material-dependent reference, not worst-case fixture.
"""
import sys,json,shutil,time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.optimize import linprog
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from primary_keeper_finite72 import meshpart
from primary_shoulder_elastic73b import skew,clip
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(h,tag,candidate):
 start=time.monotonic();h=float(h);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());step=REPO/d['part_references']['BENCH_SUPPORT']['path'];deps=[ROOT/'scripts/primary_keeper_finite72.py',ROOT/'scripts/primary_shoulder_elastic73b.py'];dump(out/'inputs.json',dict(candidate=ref(cp),STEP=ref(step),dependencies=[ref(p) for p in deps],prescribed=dict(unit_pitch_Nmm=[-1,1],E_ASSUMED_MPa=200000,nu_ASSUMED=.3,force_tolerance_N=1e-8,energy_absolute_tolerance_Nmm=1e-10,spatial_relative_max=.01),physical_fixed_DOF=0,fixture_or_host_stiffness=None))
 p,t,tri,Vcad=meshpart(step,h,0);N=3*len(p);la,mu=lame_parameters(200000,.3);mesh=MeshTet(p.T,t.T);K=sparse.csr_matrix((N,N))
 print(json.dumps(dict(phase='mesh',h=h,nodes=len(p),tetra=len(t))),flush=True)
 for a in range(0,len(t),8000):
  assert not(ROOT/'runtime/STOP').exists();K+=asm(linear_elasticity(la,mu),Basis(mesh,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(a,min(a+8000,len(t)))))
 # Facet-area exact P1 forcepullback over rectangles, clipped geometrically.
 # No nearest-node force projection; all resultants use actualpatchcentroids.
 origin=np.array([30.,-6.,-20.]);patches=[];columns=[]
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
 rootids=[]
 for x in [-32.,92.]:
  for y in [-53.,40.]:rootids.append(patch('Mountface_on_fixture',-20,(x-1,x+1,y-1,y+1),-1))
 for i,(x,y) in enumerate(d['mount_ports_xy_mm']):rootids.append(patch(f'M5nut{i}_on_fixture',-26,(x-3.5,x+3.5,y-3.5,y+3.5),1))
 baseids=[]
 for x in [-85.,127.]:
  for y in [-55.,45.]:baseids.append(patch('externalplate_on_fixture',-130,(x-3,x+3,y-3,y+3),1))
 for i,(x,y) in enumerate([(-65,-35),(107,-35),(-65,15),(107,15)]):baseids.append(patch(f'benchM5head{i}',-124,(x-3.5,x+3.5,y-3.5,y+3.5),-1))
 C=np.array(columns).T;W=np.array([r['wrench_per_N'] for r in patches]).T;dump(out/'ports.json',dict(patches=patches,root_ids=rootids,base_ids=baseids))
 RB=np.zeros((N,6));RB[:,:3]=np.tile(np.eye(3),(len(p),1))
 for i,pt in enumerate(p):RB[3*i:3*i+3,3:]=-skew(pt-origin)
 # Exact consistent P1 volume integral gauges. Samefixedorigin/physical
 # zero volume translation/rotation acrossallmeshes, no fittedalignment.
 xyz=p[t];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6
 gauge=np.zeros_like(RB);rbt=RB.reshape(len(p),3,6)[t]
 for j in range(4):np.add.at(gauge.reshape(len(p),3,6),t[:,j],vol[:,None,None]/20*(rbt.sum(1)+rbt[:,j]))
 Q=np.linalg.qr(gauge)[0];KR=float(abs(K@RB).max());aug=sparse.bmat([[K,sparse.csc_matrix(Q)],[sparse.csc_matrix(Q.T),None]],format='csc');fac=splu(aug);rows=[];fields={};xyz=p[t];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6;grad=np.linalg.inv(D)[:,1:,:].transpose(0,2,1)
 for sign in [-1,1]:
  target=np.array([0,0,0,0,sign,0.]);ri=[0,1,5,7] if sign<0 else [2,3,4,6];bi=[8,9,13,15] if sign<0 else [10,11,12,14]
  def prescribed(ids,desired):
   a=np.r_[W[[2,3,4]][:,ids],[[0,0,1,-1]]];rhs=np.r_[desired[[2,3,4]],0.];v=np.linalg.solve(a,rhs);assert v.min()>-1e-10;return v
  c=np.zeros(len(patches));c[ri]=prescribed(ri,target);c[bi]=prescribed(bi,-target);f=C@c;ans=fac.solve(np.r_[f,np.zeros(6)]);u=ans[:N];gauge=Q@ans[N:];force=K@u;res=force-f;ue=u.reshape(-1,3);dg=np.einsum('tai,taj->tij',ue[t],grad);strain=(dg+dg.transpose(0,2,1))/2;stress=2*mu*strain+la*np.trace(strain,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',stress,grad,vol);internal=np.zeros((len(p),3))
  for j in range(4):np.add.at(internal,t[:,j],ef[:,j])
  energy=float(u@f/2);indenergy=float(np.sum(.5*np.sum(stress*strain,axis=(1,2))*vol));dev=stress-np.trace(stress,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;vm=np.sqrt(1.5*np.sum(dev*dev,axis=(1,2)));balance=np.r_[f.reshape(-1,3).sum(0),np.cross(p-origin,f.reshape(-1,3)).sum(0)];checks=dict(free_body_six_wrench=float(abs(balance).max())<1e-8,zero_gauge_reaction=float(abs(gauge).max())<1e-8,original_force=float(abs(res).max())<1e-8,independent_force=float(abs(internal.ravel()-f).max())<1e-8,independent_energy=abs(indenergy-energy)<1e-10,normal_tractions_nonnegative=float(c.min())>=-1e-10,positive_strain_energy=energy>0)
  rows.append(dict(pitch_Nmm=sign,checks=checks,port_tractions_N=c.tolist(),static_energy_Nmm=energy,independent_energy_Nmm=indenergy,port_work_compliance_rad_Nmm=2*energy,maximum_displacement_mm=float(np.linalg.norm(ue,axis=1).max()),max_element_vonMises_MPa=float(vm.max()),max_original_force_residual_N=float(abs(res).max()),max_independent_force_residual_N=float(abs(internal.ravel()-f).max()),gauge_reaction_N=float(abs(gauge).max()),six_wrench_residual_N_Nmm=balance.tolist()));fields[f'u_{sign}']=ue;fields[f'f_{sign}']=f.reshape(-1,3);fields[f'stress_{sign}']=stress
 np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,boundary_triangles=tri,element_volume_mm3=vol,**fields)
 del fac,aug,K
 import gc
 gc.collect()
 dump(out/'summary.json',dict(status='ACTUAL_FULL_P1_FIXTURE_FREE_BODY_PORT_COMPLIANCE_REFERENCE' if all(all(r['checks'].values()) for r in rows) else 'ACTUAL_P1_FIXTURE_FREE_BODY_COMPLIANCE_FAIL',task_id='goal_primary_standard76h_root_joint_mount_stiffness77',candidate_reference=ref(cp),STEP=ref(step),inputs=ref(out/'inputs.json'),producer=ref(out/'producer.py'),ports=ref(out/'ports.json'),field=ref(out/'field.npz'),h_mm=h,nodes=len(p),tetra=len(t),source_CAD_volume_mm3=Vcad,mesh_volume_mm3=float(vol.sum()),K_rigid_null_error=float(KR),physical_fixed_DOF=0,volume_integral_gauge=True,gauge_origin_mm=origin.tolist(),rows=rows,E_ASSUMED_MPa=200000,nu_ASSUMED=.3,actual_fixture_stiffness_N_mm=None,actual_100g_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['FullactualseparateBENCH_SUPPORT,not a coupon; prescribed normalporttractions onfiniteactualfaces. Prescribednutpair/landpair andbaseface/boltpair,with equalboltforces,defineasinglecomparableloadbranch;NOTcoupledcontact/preloadselectedsolution ormaximum.', 'Selfequilibratedloads andsixneutralgauges; zero gauge reactions independentlyverified. No externalplatefixednodes orfictitiousGround.', 'Typicalsteelmodulus only,sourcecertificate/minimum/processandtolunqualified. Portcompliance isnotfixture/host stiffnessupperbound orcapacitymargin.', 'Unitpitch excludesactualborebearing/shearandmotorloads; externalplate isexplicittractioncut,notfixed; actualfullstroke/fixture/externalplate/contactdemand/full3Finger/mesh1percent/time.1percent/globalenergyremain.']))
 print(json.dumps(dict(rows=rows,nodes=len(p),tetra=len(t))),flush=True);return 0 if all(all(r['checks'].values()) for r in rows) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
