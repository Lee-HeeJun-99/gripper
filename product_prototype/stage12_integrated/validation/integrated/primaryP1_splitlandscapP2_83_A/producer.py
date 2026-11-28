"""Actual whole Terminal P2 Neumann branch; same CAD, areas and unit load as81.
Reuse existing skfem P2 and independently integrated gradients/rigid quotient.
No operating load, source allowable, physical restraint or release implied.
"""
import sys,json,time,shutil,gc
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg,LinearOperator
from skfem import MeshTet,Basis,ElementVector,ElementTetP2,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from skfem.quadrature import get_quadrature_tet
import pyamg
from primary_shoulder_elastic73b import clip,skew
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_capture82a_bearing_lips_and_admissible_load83'
def main(h,tag,source):
 start=time.monotonic();h=float(h);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_splitlands83b/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in cad['part_references'].values());src=ROOT/'validation/integrated'/source/'summary.json';old=json.loads(src.read_text());assert old['candidate_reference']==ref(cp);data=np.load(REPO/old['field']['path']);p=data['points_mm'];t=data['tetra'];tri=data['boundary_triangles'];oldF=data['f_1'];step=REPO/cad['part_references']['F0_TERMINAL_FRONT']['path'];assert old['STEP']==ref(step)
 deps=[ROOT/'scripts/primary_backing_mesh83.py',ROOT/'scripts/primary_backing_capmesh83.py']+[ROOT/'scripts'/q for q in ['primary_quotient57.py','primary_guard_transfer81b.py','primary_shoulder_elastic73b.py']]
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),mesh_source=ref(src),mesh_field=ref(REPO/old['field']['path']),dependencies=[ref(q) for q in deps],E_ASSUMED_MPa=69000,nu_ASSUMED=.3,physical_fixed_DOF=0,criteria=dict(force_N=1e-8,energy_absolute_Nmm=1e-10,mesh=.01,time=.001),load='Same opposing 1N cap opening finite tractions, exact polynomial clipped-face integration; not operating edgecontact'))
 m=MeshTet(p.T,t.T);sb=Basis(m,ElementTetP2(),intorder=2);pos=sb.doflocs.T;nn=int(sb.N);ed=sb.element_dofs.T.copy();edgeids=sb.dofs.edge_dofs.copy();N=3*nn;el=ElementVector(ElementTetP2());la,mu=lame_parameters(69000,.3);K=sparse.csr_matrix((N,N));edges={tuple(x):int(edgeids[0,i]) for i,x in enumerate(m.edges.T)};del sb
 print(json.dumps(dict(phase='P2_mesh',h=h,vertices=len(p),scalar_nodes=nn,tetra=len(t),DOF=N)),flush=True)
 for first in range(0,len(t),1600):
  assert not(ROOT/'runtime/STOP').exists();bs=Basis(m,el,intorder=2,elements=np.arange(first,min(first+1600,len(t))));K+=asm(linear_elasticity(la,mu),bs)
 del bs;gc.collect();origin=np.array([50.4,0.,-97.5]);F=np.zeros((nn,3));ports=[]
 # Degree2 triangle rule; clipped triangles use ORIGINAL face barycentrics.
 quad=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3]])
 oldports=json.loads((REPO/old['ports']['path']).read_text())['patches'];coeff=old['rows'][0]['port_tractions_N']
 for patch,amplitude in zip(oldports,coeff):
  name=patch['name'];x=patch['z_mm'];rect=patch['rect_mm'];sign=patch['normal_sign']
  f=np.zeros_like(F);area=0.;centroid=np.zeros(3)
  for nd in tri[np.all(abs(p[tri,2]-x)<1e-8,axis=1)]:
   poly=list(np.eye(3));r0,r1,s0,s1=rect
   for ax,lim,ss in [(0,r0,1),(0,r1,-1),(1,s0,1),(1,s1,-1)]:
    poly=clip(poly,p[nd],ax,lim,ss)
    if not poly:break
   if len(poly)<3:continue
   ids=list(nd)+[edges[tuple(sorted((int(nd[i]),int(nd[j]))))] for i,j in [(0,1),(1,2),(0,2)]]
   for a,b in zip(poly[1:-1],poly[2:]):
    verts=np.array([poly[0],a,b]);xyz=verts@p[nd];ar=np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))/2
    if ar<1e-16:continue
    bc=quad@verts;sh=np.column_stack([bc*(2*bc-1),4*bc[:,0]*bc[:,1],4*bc[:,1]*bc[:,2],4*bc[:,0]*bc[:,2]])
    np.add.at(f[:,2],ids,sign*ar*sh.mean(0));area+=ar;centroid+=ar*xyz.mean(0)
  assert area>1e-8;f*=amplitude/area;F+=f;ports.append(dict(name=name,area_mm2=area,centroid_mm=(centroid/area).tolist(),force_N=f.sum(0).tolist(),moment_Nmm=np.cross(pos-origin,f).sum(0).tolist()))
 dump(out/'ports.json',dict(ports=ports));restricted=F[:len(p)].copy()
 for i,(a,b) in enumerate(m.edges.T):restricted[a]+=F[edgeids[0,i]]/2;restricted[b]+=F[edgeids[0,i]]/2
 restriction=float(abs(restricted-oldF).max());R=np.zeros((N,6))
 for j,e in enumerate(np.eye(3)):R[:,j]=np.broadcast_to(e,pos.shape).ravel();R[:,j+3]=(np.cross(e,pos-origin)/100).ravel()
 gram=np.linalg.inv(R.T@R)
 def project(x):return x-R@(gram@(R.T@x))
 K.data/=69000.;op=LinearOperator((N,N),matvec=lambda x:project(K@project(x)),dtype=float);print(json.dumps(dict(phase='AMG',nnz=K.nnz,restriction_error_N=restriction)),flush=True);ml=pyamg.smoothed_aggregation_solver(K,B=R.copy(),symmetry='symmetric',max_coarse=60);amg=ml.aspreconditioner();pre=LinearOperator((N,N),matvec=lambda x:project(amg@project(x)),dtype=float);hist=[]
 def cb(x):
  assert not(ROOT/'runtime/STOP').exists();hist.append(float(np.linalg.norm(op@x-project(F.ravel()/69000))))
 sol,info=cg(op,project(F.ravel()/69000),M=pre,rtol=1e-11,atol=1e-16,maxiter=3000,callback=cb);dump(out/'iterations.json',dict(info=int(info),history=hist));assert info==0;u=project(sol);del ml,amg,pre,op;gc.collect()
 # Exact continuous volume integral gauge, including quadratic edge DOFs.
 x,w=get_quadrature_tet(2);bc=np.vstack([1-x.sum(0),x]).T;dx=p[t[:,1:]]-p[t[:,0,None]];vol=abs(np.linalg.det(dx))/6;inv=np.linalg.inv(dx);gl=np.concatenate([-inv.sum(2)[:,None,:],inv.transpose(0,2,1)],axis=1);loc_edges=[(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)];sh=np.column_stack([bc*(2*bc-1),*[4*bc[:,i]*bc[:,j] for i,j in loc_edges]]);Q=np.zeros((6,N))
 for first in range(0,len(t),1200):
  sl=slice(first,min(first+1200,len(t)));nd=ed[sl];points=np.einsum('qa,tai->qti',sh,pos[nd]);weights=6*w[:,None]*vol[sl];rb=np.zeros((len(w),len(nd),3,6));rb[:,:,:,:3]=np.eye(3)
  for j,e in enumerate(np.eye(3)):rb[:,:,:,j+3]=np.cross(e,points-origin)/100
  vals=np.einsum('qtij,qa,qt->taij',rb,sh,weights)
  for a in range(10):
   for j in range(3):
    for k in range(6):np.add.at(Q[k],3*nd[:,a]+j,vals[:,a,j,k])
 u-=R@np.linalg.solve(Q@R,Q@u);u3=u.reshape(-1,3);internal=np.zeros_like(F);energy=0.;peak=0.
 for first in range(0,len(t),1200):
  sl=slice(first,min(first+1200,len(t)));g=gl[sl];gg=np.stack([(4*bc[:,i,None,None]-1)*g[None,:,i,:] for i in range(4)]+[4*(bc[:,i,None,None]*g[None,:,j,:]+bc[:,j,None,None]*g[None,:,i,:]) for i,j in loc_edges],axis=2);G=np.einsum('qtai,taj->qtji',gg,u3[ed[sl]]);eps=(G+G.swapaxes(-1,-2))/2;sig=2*mu*eps+la*np.trace(eps,axis1=-2,axis2=-1)[...,None,None]*np.eye(3);weights=6*w[:,None]*vol[sl];energy+=float(np.einsum('qtij,qtij,qt->',eps,sig,weights)/2);ef=np.einsum('qtij,qtaj,qt->tai',sig,gg,weights)
  for a in range(10):np.add.at(internal,ed[sl,a],ef[:,a,:])
  dev=sig-np.trace(sig,axis1=-2,axis2=-1)[...,None,None]*np.eye(3)/3;peak=max(peak,float(np.sqrt(1.5*np.sum(dev*dev,axis=(-1,-2))).max()))
 work=float(F.ravel()@u/2);res=float(abs(K@u*69000-F.ravel()).max());indres=float(abs(internal-F).max());balance=np.r_[F.sum(0),np.cross(pos-origin,F).sum(0)];checks=dict(P1_load_restriction=restriction<1e-8,free_body_six_wrench=float(abs(balance).max())<1e-8,original_force=res<1e-8,independent_force=indres<1e-8,independent_energy=abs(energy-work)<1e-10,positive_energy=energy>0,finite=bool(np.isfinite(u).all()),areas=max(abs(q['area_mm2']-v) for q,v in zip(ports,[q['area_mm2'] for q in oldports]))<1e-8)
 checks={k:bool(v) for k,v in checks.items()};del K;gc.collect();np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,boundary_triangles=tri,P2_points_mm=pos,P2_element_nodes=ed,displacement_mm=u3,load_N=F,independent_internal_force_N=internal)
 dump(out/'summary.json',dict(status='ACTUAL_FULL_TERMINAL_AXIAL_CAP_P2_REFERENCE_LOCAL_CHECKS_PASS' if all(checks.values()) else 'ACTUAL_FULL_TERMINAL_AXIAL_CAP_P2_FAIL',task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),inputs=ref(out/'inputs.json'),producer=ref(out/'producer.py'),ports=ref(out/'ports.json'),field=ref(out/'field.npz'),h_mm=h,nodes=int(nn),tetra=len(t),order=2,physical_fixed_DOF=0,volume_integral_gauge=True,checks=checks,P1_load_restriction_error_N=restriction,max_original_force_residual_N=res,max_independent_force_residual_N=indres,six_wrench_residual_N_Nmm=balance.tolist(),independent_energy_Nmm=energy,static_energy_Nmm=work,axial_opening_compliance_mm_N=2*work,maximum_displacement_mm=float(np.linalg.norm(u3,axis=1).max()),max_element_vonMises_MPa=peak,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,actual_90part_operating_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Same whole actual Terminal with new axial lips and same finite-face unit tractions; quadratic displacement on inherited affine mesh, not new geometry or operating load.','Typical E only. Sharp edge peak, preload, real contact/host, mesh/time convergence, strength/global energy and all22 gates unqualified.']))
 print(json.dumps(dict(checks=checks,compliance=2*work,res=res,indres=indres,energy=energy,work=work)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
