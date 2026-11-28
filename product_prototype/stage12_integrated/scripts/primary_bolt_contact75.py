"""Actual threaded P1 bolt: floating full solid elastic / actual rigid cut contact.
No bolt DOF fixed; nut, keeper and Root are explicit rigid CUT references.
Contact closest points are recomputed on actual finite BReps, not tied interfaces.
Node contact is not complete facet contact and is explicitly unqualified.
"""
import sys,json,time,shutil
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.linalg import qr
import osqp
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
from primary_keeper_finite72 import meshpart
from primary_shoulder_elastic73b import skew
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
from OCP.gp import gp_Pnt

def main():
 start=time.monotonic();h=float(sys.argv[1]);out=ROOT/'validation/integrated'/sys.argv[2];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_thread75a/summary.json';cad=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in [*cad['part_references'].values(),cad['assembly'],cad['BOM']]);bn='F0_RF0_BOLT';step=REPO/cad['part_references'][bn]['path'];p,t,tri,Vcad=meshpart(step,h,12);p=p-np.array([64,-16,-9]);N=3*len(p);m=MeshTet(p.T,t.T);la,mu=lame_parameters(200000.,.3);K=sparse.csr_matrix((N,N));origin=np.array([64,-16,-9.]);surfnodes=np.unique(tri);body_names=['F0_RF0_NUT','ROOT_SOCKET_KEEPER','F0_ROOT_BACK'];bodies=[read(REPO/cad['part_references'][n]['path']) for n in body_names];bbs=[bounds(b) for b in bodies];pairs=[]
 for bi,bb in enumerate(bbs):
  ids=surfnodes[np.all((p[surfnodes]+origin>=np.array(bb[:3])-.35)&(p[surfnodes]+origin<=np.array(bb[3:])+.35),axis=1)]
  pairs.extend((bi,int(n)) for n in ids)
 print(json.dumps(dict(phase='mesh',nodes=len(p),tetra=len(t),candidate_contact_rows=len(pairs))),flush=True)
 for first in range(0,len(t),8000):
  assert not(ROOT/'runtime/STOP').exists();K+=asm(linear_elasticity(la,mu),Basis(m,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(first,min(first+8000,len(t)))))
 xyz=p[t];mat=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);iv=np.linalg.inv(mat);grad=iv[:,1:,:].transpose(0,2,1);vol=abs(np.linalg.det(mat))/6;weights=np.zeros(len(p))
 for j in range(4):np.add.at(weights,t[:,j],vol/4)
 f=np.zeros((len(p),3));f[:,2]=-7.9e-6*9.80665*weights*Vcad/vol.sum();source=ROOT/'validation/integrated/primaryP1_boltseat74/summary.json';torque=-float(json.loads(source.read_text())['external_body_wrenches_N_Nmm'][1][5]);top=surfnodes[(abs(p[surfnodes,2]-9)<1e-7)&(np.linalg.norm(p[surfnodes,:2],axis=1)>1.8)];W=np.concatenate([np.concatenate([np.eye(3),skew(pt)],axis=0) for pt in p[top]],axis=1);force=(W.T@np.linalg.solve(W@W.T,np.array([0.,0.,0.,0.,0.,torque]))).reshape(-1,3);f[top]+=force;f=f.ravel();RB=np.zeros((N,6));RB[:,:3]=np.tile(np.eye(3),(len(p),1))
 for i,pt in enumerate(p):RB[3*i:3*i+3,3:]=-skew(pt)
 G=np.linalg.qr(RB)[0];L=.05;OBJ=.01;lastnormal={};geomcalls=0
 def geometry(u):
  nonlocal geomcalls
  pp=p+u.reshape(-1,3)+origin;norm=[];gap=[];target=[]
  for row,(bi,nd) in enumerate(pairs):
   if row%200==0:assert not(ROOT/'runtime/STOP').exists()
   pt=pp[nd];v=BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float,pt))).Vertex();ex=BRepExtrema_DistShapeShape(bodies[bi],v);ex.Perform();assert ex.IsDone();distance=float(ex.Value());q=ex.PointOnShape1(1);q=np.array([q.X(),q.Y(),q.Z()]);inside=BRepClass3d_SolidClassifier(bodies[bi],gp_Pnt(*map(float,pt)),1e-10).State()==TopAbs_IN
   if distance>1e-10:n=(pt-q)/distance*(-1 if inside else 1)
   elif row in lastnormal:n=lastnormal[row]
   else:
    assert bi==2 and abs(pt[2]+3)<1e-7,(bi,pt);n=np.array([0.,0.,1.])
   lastnormal[row]=n;norm.append(n);gap.append(-distance if inside else distance);target.append(q)
  norm=np.array(norm);A=sparse.coo_matrix((norm.ravel(),(np.repeat(np.arange(len(pairs)),3),np.array([[3*nd+j for j in range(3)] for bi,nd in pairs]).ravel())),shape=(len(pairs),N)).tocsr();geomcalls+=1
  return np.array(gap),A,np.array(target),norm
 dofs=(3*t[:,:,None]+np.arange(3)).reshape(len(t),12);ir=np.repeat(dofs,12,axis=1).ravel();ic=np.tile(dofs,(1,12)).ravel()
 def elastic(u,tangent=True):
  uu=u.reshape(-1,3);DG=np.einsum('tai,taj->tij',uu[t],grad);FG=DG+np.eye(3);EE=(FG.transpose(0,2,1)@FG-np.eye(3))/2;SS=2*mu*EE+la*np.trace(EE,axis1=1,axis2=2)[:,None,None]*np.eye(3);PK=FG@SS;ef=np.einsum('tij,taj,t->tai',PK,grad,vol);ff=np.zeros((len(p),3))
  for jj in range(4):np.add.at(ff,t[:,jj],ef[:,jj])
  en=float(np.sum((mu*np.sum(EE*EE,axis=(1,2))+.5*la*np.trace(EE,axis1=1,axis2=2)**2)*vol))
  if not tangent:return ff.ravel(),en,None
  H=np.zeros((len(t),4,3,4,3));B=FG@FG.transpose(0,2,1)
  for ii in range(3):
   for kk in range(3):
    aa=(SS if ii==kk else np.zeros_like(SS))+la*FG[:,ii,:,None]*FG[:,kk,None,:]+mu*FG[:,kk,:,None]*FG[:,ii,None,:]+mu*B[:,ii,kk,None,None]*np.eye(3)
    H[:,:,ii,:,kk]=np.einsum('taj,tjl,tbl,t->tab',grad,aa,grad,vol)
  KT=sparse.coo_matrix((H.reshape(len(t),144).ravel(),(ir,ic)),shape=(N,N)).tocsc();return ff.ravel(),en,KT
 u=np.zeros(N);journal=[];lam=None;status='NOT_SOLVED';final=None
 for it in range(14):
  gap,A,targets,norm=geometry(u);internal,en,KT=elastic(u);P=KT*L*L/OBJ;F=(KT@u-internal+f)*L/OBJ;aug=sparse.bmat([[P,sparse.csc_matrix(G)],[sparse.csc_matrix(G.T),None]],format='csc');fac=splu(aug);rhs=np.c_[F,A.T.toarray()];ans=fac.solve(np.r_[rhs,np.zeros((6,rhs.shape[1]))]);del fac,aug,rhs;U=ans[:N];C=np.asarray(A@U[:,1:]);C=(C+C.T)/2;hd=gap/L-A@u/L+A@U[:,0];B=np.asarray(A@RB);target=-RB.T@F;eq=B.T;_,r,piv=qr(eq.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(r))>1e-10));sel=piv[:rank];E=eq[sel];v=target[sel];dual=osqp.OSQP();dual.setup(P=sparse.csc_matrix(C),q=hd,A=sparse.vstack([sparse.csc_matrix(E),sparse.eye(len(pairs))],format='csc'),l=np.r_[v,np.zeros(len(pairs))],u=np.r_[v,np.full(len(pairs),np.inf)],eps_abs=1e-10,eps_rel=1e-10,max_iter=30000,polishing=True,verbose=False);result=dual.solve();status=result.info.status
  if result.info.status_val not in [1,2]:
   journal.append(dict(iteration=it,status=status,solver_iterations=int(result.info.iter)));break
  eta=result.x;lam=eta*OBJ/L;ue=U[:,0]+U[:,1:]@eta;active=eta>1e-7;z=np.linalg.lstsq(B[active],-hd[active]-(C@eta)[active],rcond=1e-11)[0];un=(ue+RB@z)*L
  gn,An,pn,nn=geometry(un);fn=(An.T@lam).reshape(-1,3);internal,en,_=elastic(un,False);res=internal-f-fn.ravel();gauge=ans[-6:,0]+ans[-6:,1:]@eta;net=fn+f.reshape(-1,3);wrench=np.r_[net.sum(0),np.cross(p+un.reshape(-1,3),net).sum(0)];entry=dict(iteration=it,status=status,solver_iterations=int(result.info.iter),energy_Nmm=en,min_gap_mm=float(gn.min()),max_force_residual_N=float(abs(res).max()),min_normal_force_N=float(lam.min()),complementarity_Nmm=float(abs(lam*gn).max()),deformed_wrench_N_Nmm=wrench.tolist(),decomposition_gauge_N=float(abs(gauge).max()*OBJ/L),max_delta_mm=float(abs(un-u).max()),max_displacement_mm=float(np.linalg.norm(un.reshape(-1,3),axis=1).max()));journal.append(entry);print(json.dumps(entry),flush=True);np.savez_compressed(out/f'iterate_{it:02}.npz',displacement_mm=un.reshape(-1,3),normal_force_N=lam,gap_mm=gn);u=un;final=(gn,An,pn,nn,fn,en,res,wrench,gauge)
  if abs(res).max()<1e-8 and gn.min()>=-1e-9 and lam.min()>=-1e-9 and abs(lam*gn).max()<1e-8 and abs(wrench).max()<1e-8:break
  if np.linalg.norm(un.reshape(-1,3),axis=1).max()>.25:status='REJECTED_CONTACT_CANDIDATE_MARGIN';break
 checks=dict(all83_actual_identity=True,solver_solved=status in ['solved','solved inaccurate'],full_objective_elastic_force=False,all_sampled_contact_gaps=False,nonnegative_normal=False,complementarity=False,all6_deformed_wrench=False,decomposition_gauge_zero=False)
 if final is not None:
  gn,An,pn,nn,fn,en,res,wrench,gauge=final;checks.update(full_objective_elastic_force=float(abs(res).max())<1e-8,all_sampled_contact_gaps=float(gn.min())>=-1e-9,nonnegative_normal=float(lam.min())>=-1e-9,complementarity=float(abs(lam*gn).max())<1e-8,all6_deformed_wrench=float(abs(wrench).max())<1e-8,decomposition_gauge_zero=float(abs(gauge).max()*OBJ/L)<1e-8);np.savez_compressed(out/'field.npz',points_mm=p+origin,tetra=t,boundary_triangles=tri,displacement_mm=u.reshape(-1,3),contact_nodal_force_N=fn,external_nodal_force_N=f.reshape(-1,3),normal_force_N=lam,gap_mm=gn,contact_point_on_rigid_mm=pn,contact_normal_on_bolt=nn,contact_body_index=np.array([bi for bi,nd in pairs]),contact_node=np.array([nd for bi,nd in pairs]))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FLOATING_THREADED_BOLT_CUT_REFERENCE' if all(checks.values()) else 'ACTUAL_P1_FLOATING_THREADED_BOLT_CUT_FAIL',candidate_reference=ref(cp),producer=ref(out/'producer.py'),STEP=ref(step),dependencies=[ref(ROOT/'scripts'/s) for s in ['primary_keeper_finite72.py','primary_shoulder_elastic73b.py']],checks={k:bool(v) for k,v in checks.items()},field=None if final is None else ref(out/'field.npz'),physical_bolt_fixed_DOF=0,restored_bolt_rigid_modes=6,nut_keeper_Root_boundary='All three actual finite solids held as explicit rigid cut references. NOT nut/cage/keeper/pin/Root equilibrium or actualglobalground.',h_mm=h,nodes=len(p),tetra=len(t),contact_rows=len(pairs),geometry_calls=geomcalls,external_torque_Nmm=torque,torque_source=ref(source),source_torque_sign_reversed_for_tightening=True,E_ASSUMED_MPa=200000,nu_ASSUMED=.3,volume_mm3=Vcad,exact_CAD_mass_conserved=True,elastic_law='objective totalLagrangian StVK',journal=journal,solver_status=status,accepted83body_physical_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Actual full threaded bolt finiteelasticDOFs/free6modes, finite nut/keeper/Root BRep nodal unilateralcontact. No physicalfixedbolt DOF or fictitiousthreadties.','Rigid cut substructures supply explicit missingreactions; fulljoint free6DOF/cage/pin/Root/preload NOTSOLVED.','Nodal contact is NOT completefacet nonpenetration/normalcone/convergedcontactintegration. No strengthminimum/capacity or mesh/time/globalenergy/systemPASS.','One reversed conditional leadtorque plus typicalgravity; not actual100g/preload or tighteningprocedure qualification.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},status=status,rows=len(pairs))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main())
