"""Same P1 Front: complete finite planar contact feature exchange, conical preload.
Reuse shoulder73b floating-body contact condensation, not a new general solver.
Rigid Back and captured Rail cuts are explicit; no physical fixed Front DOFs.
"""
import sys,json,shutil,time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.linalg import qr
import osqp
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from primary_keeper_finite72 import meshpart
from primary_shoulder_elastic73b import skew
from preload_finite_features85 import features
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.gp import gp_Pnt
TASK='goal_primary_threadreserve84a_preloaded_transfer_and_motion_envelope85'
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(h,tag):
 start=time.monotonic();h=float(h);stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());step=REPO/cad['part_references']['F0_TERMINAL_FRONT']['path'];dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/x) for x in ['primary_keeper_finite72.py','primary_shoulder_elastic73b.py','primary_preload_elastic85.py','preload_finite_features85.py','verify_preload85.py']],E_ASSUMED_MPa=69000,nu_ASSUMED=.3,prescribed_each_head_axial_N=10.,physical_fixed_Front_DOF=0,explicit_rigid_cuts=['F0_TERMINAL_BACK','F0_RAIL_L captured terminal tab','F0_RAIL_R captured terminal tab'],criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,spatial_relative=.01,time_relative=.001),limits='P1 faceted cone traction and nodal mating contact discretization. Typical Front modulus; mating Back/Rail rigid. Not actual installed preload, full assembly or exact curved contact certification.'))
 p,t,tri,Vcad=meshpart(step,h,0);N=3*len(p);print(json.dumps(dict(phase='mesh',nodes=len(p),tetra=len(t))),flush=True);m=MeshTet(p.T,t.T);la,mu=lame_parameters(69000,.3);K=sparse.csr_matrix((N,N))
 for first in range(0,len(t),8000):
  stop();K+=asm(linear_elasticity(la,mu),Basis(m,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(first,min(first+8000,len(t)))))
 F=np.zeros((len(p),3));heads=[];quad=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3]])
 for y in [-9.5,9.5]:
  rad=np.linalg.norm(p[:,1:]-[y,-88],axis=1);on=(abs(p[:,0]+rad-50.2)<1e-7)&(p[:,0]>=47.2-1e-8)&(p[:,0]<=48.5+1e-8);tt=tri[np.all(on[tri],axis=1)];f=np.zeros_like(F);area=0.
  for nd in tt:
   xyz=p[nd];ar=np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))/2;xx=quad@xyz;r=xx[:,1:]-[y,-88];norm=np.c_[np.ones(3),r/np.linalg.norm(r,axis=1)[:,None]]/np.sqrt(2);np.add.at(f,nd,ar/3*(quad.T@norm));area+=ar
  assert area>1.;f*=10/f[:,0].sum();F+=f;heads.append(dict(y_mm=y,triangles=len(tt),faceted_area_mm2=area,force_N=f.sum(0).tolist(),moment_Nmm=np.cross(p-[50.4,0,-97.5],f).sum(0).tolist()))
 # Only real mating surfaces; retain independent transverse/rotational modes.
 partners={k:read(REPO/cad['part_references'][k]['path']) for k in ['F0_TERMINAL_BACK','F0_RAIL_L','F0_RAIL_R']};nodes=np.unique(tri);rr=[];cc=[];vv=[];points=[];normals=[];owners=[];seen=set()
 def touching(k,pt):return BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float,pt))).Vertex(),partners[k]).Value()<1e-8
 def add(k,node,normal):
  key=(node,*normal)
  if key in seen:return
  seen.add(key);row=len(points);points.append(p[node]);normals.append(normal);owners.append(k)
  for ax,v in enumerate(normal):
   if v:rr.append(row);cc.append(3*int(node)+ax);vv.append(v)
 for nd in nodes:
  pt=p[nd]
  if min(abs(pt[0]-49),abs(pt[0]-50.5))<1e-8 and touching('F0_TERMINAL_BACK',pt):add('F0_TERMINAL_BACK',nd,[-1.,0,0])
  if 50.2-1e-8<=pt[0]<=50.6+1e-8 and -100-1e-8<=pt[2]<=-95+1e-8:
   for k,ylo,yhi in [('F0_RAIL_L',-10.5,-7.3),('F0_RAIL_R',7.3,10.5)]:
    if ylo-1e-8<=pt[1]<=yhi+1e-8 and touching(k,pt):
     for ax,plane,normal in [(0,50.3,[-1.,0,0]),(0,50.5,[1.,0,0]),(1,ylo,[0,-1.,0]),(1,yhi,[0,1.,0]),(2,-100,[0,0,-1.]),(2,-95,[0,0,1.])]:
      if abs(pt[ax]-plane)<1e-8:add(k,nd,normal)
 # Preserve every original mating-node row, then exact clipped affine features.
 patchpath=ROOT/'validation/integrated/primaryP1_preloadaudit85/actual_shared_patches.json';pd=json.loads(patchpath.read_text());assert pd['candidate_reference']==ref(cp);patches=pd['patches'];featurelog=[]
 def add_feature(q):
  key=tuple(np.round(q['point_mm'],10))+tuple(q['normal'])
  if key in feature_seen:return False
  feature_seen.add(key);row=len(points);points.append(np.array(q['point_mm']));normals.append(q['normal']);owners.append(q['owner']);featurelog.append(q)
  for node,w in zip(q['nodes'],q['weights']):
   for ax,normal in enumerate(q['normal']):
    if w and normal:rr.append(row);cc.append(3*int(node)+ax);vv.append(w*normal)
  return True
 feature_seen={tuple(np.round(pt,10))+tuple(normal) for pt,normal in zip(points,normals)}
 for q in features(p,tri,patches):add_feature(q)
 A=sparse.coo_matrix((vv,(rr,cc)),shape=(len(points),N)).tocsr();pts=np.array(points);RB=np.zeros((N,6));RB[:,:3]=np.tile(np.eye(3),(len(p),1));origin=np.array([50.4,0,-97.5])
 for i,pt in enumerate(p):RB[3*i:3*i+3,3:]=-skew(pt-origin)
 dump(out/'ports.json',dict(heads=heads,contact_points_mm=pts.tolist(),normal_on_Front=normals,partner=owners,rows=len(pts),sampling='Actual Front boundary nodes at nominal mating faces; independently zero distance to actual partner BRep. Curved edge inter-node admissibility NOT certified.'))
 print(json.dumps(dict(phase='condense',DOF=N,rows=len(pts))),flush=True);L=.001;OBJ=.0001;G=np.linalg.qr(RB)[0];P=K*(L*L/OBJ);f=F.ravel()*L/OBJ;aug=sparse.bmat([[P,sparse.csc_matrix(G)],[sparse.csc_matrix(G.T),None]],format='csc');fac=splu(aug);journal=[]
 for exchange in range(10):
  stop();A=sparse.coo_matrix((vv,(rr,cc)),shape=(len(points),N)).tocsr();pts=np.array(points);rhs=np.c_[f,A.T.toarray()];ans=fac.solve(np.r_[rhs,np.zeros((6,rhs.shape[1]))]);del rhs;U=ans[:N];C=np.asarray(A@U[:,1:]);C=(C+C.T)/2;hd=np.asarray(A@U[:,0]);B=np.asarray(A@RB);eq=B.T;target=-RB.T@f;_,r,piv=qr(eq.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(r))>1e-10));sel=piv[:rank]
  qp=osqp.OSQP();qp.setup(P=sparse.csc_matrix(C),q=hd,A=sparse.vstack([sparse.csc_matrix(eq[sel]),sparse.eye(len(pts))],format='csc'),l=np.r_[target[sel],np.zeros(len(pts))],u=np.r_[target[sel],np.full(len(pts),np.inf)],eps_abs=1e-11,eps_rel=1e-11,max_iter=100000,polishing=True,verbose=False);result=qp.solve()
  if result.info.status_val not in [1,2]:
   dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_PRELOAD_SOLVER_FAIL',candidate_reference=ref(cp),inputs=ref(out/'inputs.json'),ports=ref(out/'ports.json'),h_mm=h,nodes=len(p),rows=len(pts),solver_status=result.info.status,newly_qualified_system_gate_ids=[],whole_system_release=False));return 2
  eta=result.x;lam=eta*OBJ/L;ue=U[:,0]+U[:,1:]@eta;active=lam>1e-7;z=np.linalg.lstsq(B[active],-A[active]@ue,rcond=1e-11)[0];u=(ue+RB@z)*L;gap=A@u
  allfeatures=features(p,tri,patches,u.reshape(-1,3));worst=min(q['gap_mm'] for q in allfeatures);viol=[q for q in allfeatures if q['gap_mm']<-1e-9];entry=dict(exchange=exchange,original_rows_retained=True,rows=len(points),minimum_finite_gap_mm=worst,violating_extrema=len(viol),solver_status=result.info.status,iterations=int(result.info.iter));journal.append(entry);dump(out/'exchange.json',journal);print(json.dumps(entry),flush=True)
  if not viol or exchange==9:break
  added=sum(add_feature(q) for q in viol)
  if not added:break
  del ans,U,C,qp
 del fac,aug
 dump(out/'added_features.json',dict(actual_patch_source=ref(patchpath),rows=featurelog));dump(out/'solver.json',dict(status=result.info.status,iterations=int(result.info.iter),primal_residual=float(result.info.prim_res),dual_residual=float(result.info.dual_res)))
 force=A.T@lam;res=K@u-force-F.ravel();gauge=(ans[-6:,0]+ans[-6:,1:]@eta)*OBJ/L;uu=u.reshape(-1,3);xyz=p[t];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6;grad=np.linalg.inv(D)[:,1:,:].transpose(0,2,1);dg=np.einsum('tai,taj->tij',uu[t],grad);eps=(dg+dg.swapaxes(-1,-2))/2;stress=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',stress,grad,vol);internal=np.zeros_like(F)
 for j in range(4):np.add.at(internal,t[:,j],ef[:,j])
 ind=float(abs(internal.ravel()-force-F.ravel()).max());energy=float(u@K@u/2);ien=float(np.sum(np.sum(stress*eps,axis=(1,2))*vol)/2);balance=np.r_[(F+force.reshape(-1,3)).sum(0),np.cross(p-origin,F+force.reshape(-1,3)).sum(0)];dev=stress-np.trace(stress,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;vm=np.sqrt(1.5*np.sum(dev*dev,axis=(1,2)));checks=dict(all_finite_clipped_surface_gaps=worst>=-1e-9,all6_original_rigid_balance=float(abs(eq@eta-target).max())*OBJ/L<1e-8,original_force=float(abs(res).max())<1e-8,independent_element_force=ind<1e-8,independent_energy=abs(ien-energy)<1e-10,all_sampled_gaps=float(gap.min())>=-1e-9,nonnegative_force=float(lam.min())>=-1e-9,complementarity=float(abs(lam*gap).max())<1e-8,zero_gauge_force=float(abs(gauge).max())<1e-8,sixwrench=float(abs(balance).max())<1e-8,finite=bool(np.isfinite(u).all()))
 np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,boundary_triangles=tri,displacement_mm=uu,head_force_N=F,contact_force_N=force.reshape(-1,3),contact_points_mm=pts,normal_force_N=lam,gap_mm=gap,stress_MPa=stress,element_volume_mm3=vol)
 owners=np.array(owners);reactions={k:dict(normal_sum_N=float(lam[owners==k].sum()),wrench_N_Nmm=np.r_[force.reshape(-1,3).sum(0),np.cross(p-origin,force.reshape(-1,3)).sum(0)].tolist()) for k in []}
 for k in sorted(set(owners)):
  ids=owners==k;ff=lam[ids,None]*np.array(normals)[ids];reactions[k]=dict(normal_sum_N=float(lam[ids].sum()),wrench_N_Nmm=np.r_[ff.sum(0),np.cross(pts[ids]-origin,ff).sum(0)].tolist())
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CONICAL_PRELOAD_ELASTIC_REFERENCE_CHECKS_PASS' if all(checks.values()) else 'ACTUAL_P1_FINITE_CONICAL_PRELOAD_ELASTIC_REFERENCE_FAIL',task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),ports=ref(out/'ports.json'),field=ref(out/'field.npz'),checks={k:bool(v) for k,v in checks.items()},h_mm=h,nodes=len(p),tetra=len(t),finite_contact_exchange=ref(out/'exchange.json'),added_features=ref(out/'added_features.json'),minimum_full_finite_gap_mm=worst,contact_rows=len(pts),active_rows=int(active.sum()),rigid_reaction_rank=rank,physical_fixed_Front_DOF=0,head_axial_force_N=[10,10],head_wrenches=heads,cut_reactions=reactions,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,energy_Nmm=energy,independent_energy_Nmm=ien,max_element_vonMises_MPa=float(vm.max()),maximum_displacement_mm=float(np.linalg.norm(uu,axis=1).max()),force_residual_N=float(abs(res).max()),independent_force_residual_N=ind,minimum_gap_mm=float(gap.min()),complementarity_Nmm=float(abs(lam*gap).max()),sixwrench_residual_N_Nmm=balance.tolist(),gauge_reaction_N=float(abs(gauge).max()),solver_status=result.info.status,installed_preload_N=None,allowable_MPa=None,actual_full_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Actual entire Front solid under faceted conical normal traction; prescribed10N/head axial reference, not installed torque/preload or bolt connector stiffness. Back/Rail surfaces are explicit rigid mating cuts, not physical whole-product fixation.','All original mating-node rows retained and actual clipped planar rectangle/disk affinegap extrema exchanged and checked. Curved head faceting, spatial convergence and finite deformation remain unqualified. Mesh changes geometry approximation, not material.','Typical elastic Front modulus only; no reduced-head/thread/material minimum, preload uncertainty, Back/Rail compliance, operating+preload coupling, source capacity or assembly energy closure.','Gauge eliminates only elasticnull modes; actual sixforcebalance and zero gauge reactions mandatory. No bolt bending/frictional tie or fabricated compensating load.']))
 print(json.dumps(dict(checks=checks,energy=energy,maxvm=float(vm.max()),reactions=reactions)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
