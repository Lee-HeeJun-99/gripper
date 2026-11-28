"""Same P1 full Mount/fixture floating elasticity and finite pressure ports.
Reuses anchor38 compliance/contact variational model. Explicit Neumann load cuts,
conditional thread-area axial springs/rest shortening; NOT host/bolt capacity.
"""
import sys,json,shutil,time,gc
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.optimize import minimize,linprog
from scipy.linalg import qr
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
from primary_keeper_finite72 import meshpart
from primary_anchor_contact38 import H,common_faces,surface_moment,map_patch,planar_triangles,tri_shape,bary
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,box,bounds
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from axial_bearing86 import axial_map
TASK='goal_primary_groundlands88c_real_clamp_interval_and_load_envelope89'
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def body(name,path,h,E,dx):
 p,t,tri,V=meshpart(path,h,0);p[:,0]+=dx;N=3*len(p);la,mu=lame_parameters(E,.33 if name=='PRODUCT_MOUNT' else .3);m=MeshTet(p.T,t.T);K=sparse.csr_matrix((N,N))
 for first in range(0,len(t),8000):
  stop();K+=asm(linear_elasticity(la,mu),Basis(m,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(first,min(first+8000,len(t)))))
 origin=np.array([30.,-6.,-20.]);R=np.zeros((N,6));R[:,:3]=np.tile(np.eye(3),(len(p),1))
 for j,e in enumerate(np.eye(3)):R[:,j+3]=np.cross(e,p-origin).ravel()/100
 Q=R.T/len(p);_,_,pivot=qr(R.T,mode='economic',pivoting=True);anchors=np.sort(pivot[:6]);free=np.setdiff1d(np.arange(N),anchors);fac=splu((K[free][:,free]/E).tocsc(),permc_spec='MMD_AT_PLUS_A');print(json.dumps(dict(phase='body',name=name,nodes=len(p),tetra=len(t))),flush=True)
 return dict(name=name,p=p,t=t,tri=tri,K=K,R=R,Q=Q,free=free,factor=fac,E=E,nu=.33 if name=='PRODUCT_MOUNT' else .3,Vcad=V)
def sources(b,actual):
 F=np.zeros((3*len(b['p']),6));qs=[];der=[H(e)-H(np.zeros(3)) for e in np.eye(3)];M=np.zeros((6,6))
 for ax,v,face in actual:
  bb=np.array(bounds(face));other=[j for j in range(3) if j!=ax]
  for nd,pts in planar_triangles(b,ax,v):
   if any(pts[:,k].max()<bb[k]-1e-8 or pts[:,k].min()>bb[k+3]+1e-8 for k in other):continue
   c=BRepAlgoAPI_Common(face,tri_shape(pts)).Shape();ar,q,cov=surface_moment(c)
   if ar<1e-10:continue
   pinv=np.linalg.pinv((pts[1:]-pts[0]).T);grad=np.vstack([-pinv.sum(0),pinv]);qs.append(dict(nodes=nd.tolist(),barycentric=bary(pts,q).tolist(),point_mm=q.tolist(),area_mm2=ar,central_second_moment_mm4=cov.tolist(),shape_gradients_per_mm=grad.tolist()))
 for q in qs:
  hq=H(q['point_mm']);cov=np.array(q['central_second_moment_mm4']);M+=q['area_mm2']*hq@hq.T
  for i in range(3):
   for j in range(3):M+=cov[i,j]*der[i]@der[j].T
 inv=np.linalg.inv(M)
 for q in qs:
  hq=H(q['point_mm']);cov=np.array(q['central_second_moment_mm4']);grad=np.array(q['shape_gradients_per_mm'])
  for a,nd in enumerate(q['nodes']):
   integ=q['area_mm2']*q['barycentric'][a]*hq.T
   for i in range(3):
    for j in range(3):integ+=grad[a,i]*cov[i,j]*der[j].T
   F[3*nd:3*nd+3]+=integ@inv
 return F,qs

def main(tag,h,n):
 start=time.monotonic();stop();h=float(h);n=int(n);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_standardclamp89b/definition.json';D=json.loads(cp.read_text())
 assert len(D['part_references'])==90 and all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());loadpath=ROOT/'validation/integrated/primaryP1_finitearealoadpath85c/loads.json';loads=json.loads(loadpath.read_text());dx=.1;S={k:read(REPO/D['part_references'][k]['path']) for k in ['PRODUCT_MOUNT','BENCH_SUPPORT','EXTERNAL_BENCH_PLATE','F0_ROOT_BACK','F0_MICRO_MOTOR']+[f'MOUNT_{kind}_{i}' for kind in ['BOLT','NUT'] for i in range(4)]};S['PRODUCT_MOUNT']=translate(S['PRODUCT_MOUNT'],dx,0,0);S['F0_ROOT_BACK']=translate(S['F0_ROOT_BACK'],dx,0,0);S['F0_MICRO_MOTOR']=translate(S['F0_MICRO_MOTOR'],dx,0,0)
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),all90_STEP_hashes_verified=True,load_source=ref(loadpath),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/k) for k in ['primary_anchor_contact38.py','primary_keeper_finite72.py','primary_finite_body34.py','primary_loadpath85c.py','axial_bearing86.py','primary_ground_compliant86.py','primary_ground_compliant86b.py']],h_mm=h,patch_divisions=n,explicit_takeup_x_mm=dx,materials_assumed=dict(Mount=[69000,.33],fixture=[200000,.3]),conditional_bolt=dict(nominal_M5_thread_tensile_area_mm2=14.2,E_assumed_MPa=200000,effective_length_references_mm=[14,28],rest_shortening_equivalent_free_force_N=[0,100,1000,4000],installed_preload=None),criteria=dict(force_N=1e-8,moment_Nmm=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,mesh_relative=.01,time_relative=.001),physical_fixed_DOF=0,bearing_law='Nonnegative affine head/nut pressure at actual boltaxis, actualfiniteface lowerbound checked; previous uniformpressure eccentricity FAIL preserved.',source_scope='Signed exact six-resultant Neumann cuts on actual Root/Mount and motorfloor shared faces. Fixture return on actual externalplate sharedface. Not source-certified connector/friction/host law.'))
 bodies=[body(k,REPO/D['part_references'][k]['path'],h,E,dx if i==0 else 0) for i,(k,E) in enumerate([('PRODUCT_MOUNT',69000),('BENCH_SUPPORT',200000)])];pat=[]
 for ax,v,d,label in [(2,-20,[0,0,1],'seat')]+[(0,x+4.1,[-1,0,0],'key') for x,y in D['key_centres_xy_mm']]:
  for f in common_faces(S['PRODUCT_MOUNT'],S['BENCH_SUPPORT'],ax,v):
   bb=np.array(bounds(f));other=[k for k in range(3) if k!=ax];grid=[np.linspace(bb[k],bb[k+3],n+1) for k in other]
   for a,b in zip(grid[0][:-1],grid[0][1:]):
    for c,e in zip(grid[1][:-1],grid[1][1:]):
     low=bb[:3].copy();size=bb[3:]-low;low[ax]-=.01;size[ax]=.02;low[other]=[a,c];size[other]=[b-a,e-c];f2=BRepAlgoAPI_Common(f,box(*low,*size)).Shape();ar,cent=surface_moment(f2)[:2]
     if ar>1e-8:pat.append(dict(label=label,axis=ax,value=v,d=np.array(d,float),face=f2,area=ar,centroid=cent))
 for i in range(4):
  f=common_faces(S['PRODUCT_MOUNT'],S[f'MOUNT_BOLT_{i}'],2,-12);g=common_faces(S['BENCH_SUPPORT'],S[f'MOUNT_NUT_{i}'],2,-26);assert len(f)==len(g)==1;ar,c=surface_moment(f[0])[:2];pat.append(dict(label=f'M5_{i}',axis=2,value=-12,d=np.array([0,0,-1.]),face=f[0],area=ar,centroid=c,receiver=g[0]))
 nc=len(pat);Fs=[np.zeros((3*len(b['p']),nc+ns)) for b,ns in zip(bodies,[12,6])];journal=[[],[]];meta=[]
 for j,q in enumerate(pat):
  stop();row=dict(label=q['label'],actual_area_mm2=q['area'],actual_centroid_mm=q['centroid'].tolist(),direction=q['d'].tolist(),axis=q['axis'],value=q['value'],bounds_mm=bounds(q['face']),bodies=[])
  for k,b in enumerate(bodies):
   face=q.get('receiver',q['face']) if k else q['face'];v=-26 if k and q['label'].startswith('M5') else q['value'];m=axial_map(b,face,v,q['d']*(-1 if k else 1),D['mount_ports_xy_mm'][int(q['label'].split('_')[1])],j,Fs[k]) if q['label'].startswith('M5') else map_patch(b,face,q['axis'],v,q['d']*(-1 if k else 1),j,Fs[k]);journal[k].append(m);row['bodies'].append({a:v for a,v in m.items() if a!='quadrature'})
  meta.append(row)
 root=[(2,-7,f) for f in common_faces(S['PRODUCT_MOUNT'],S['F0_ROOT_BACK'],2,-7)];motor=[(2,14,f) for f in common_faces(S['PRODUCT_MOUNT'],S['F0_MICRO_MOTOR'],2,14)];host=[(2,-130,f) for f in common_faces(S['BENCH_SUPPORT'],S['EXTERNAL_BENCH_PLATE'],2,-130)];sj=[]
 for k,defs in [(0,[root,motor]),(1,[host])]:
  for z,df in enumerate(defs):
   ff,jj=sources(bodies[k],df);Fs[k][:,nc+6*z:nc+6*z+6]=ff;sj.append(dict(body=k,loadcut=z,quadrature=jj))
 dump(out/'geometry.json',dict(patches=meta,body_quadrature=journal,source_quadrature=sj,contact_is_average_gap_NOT_pointwise=True,physical_fixed_DOF=0));Us=[];Cs=[];Aw=[]
 for k,b in enumerate(bodies):
  stop();F=Fs[k];R,Q=b['R'],b['Q'];dual=np.linalg.solve(R.T@Q.T,R.T@F);bal=F-Q.T@dual;U=np.zeros_like(F);U[b['free']]=b['factor'].solve(bal[b['free']]/b['E']);U-=R@np.linalg.solve(Q@R,Q@U);del b['factor'];Us.append(U);Cs.append(F.T@U);Aw.append(np.column_stack([sum((H(p)@f for p,f in zip(b['p'],F[:,j].reshape(-1,3))),np.zeros(6)) for j in range(F.shape[1])]));np.savez_compressed(out/f'body{k}_operators.npz',points_mm=b['p'],tetra=b['t'],boundary_triangles=b['tri'],F=F,U=U,rigid=R,gauge=Q,source_projection_dual=dual);gc.collect();print(json.dumps(dict(phase='condensed',body=k,ports=nc)),flush=True)
 eq=np.vstack([a[:,:nc] for a in Aw]);sc=np.tile([1,1,1,.01,.01,.01],2);ae0=eq*sc[:,None];u,s,v=np.linalg.svd(ae0,full_matrices=False);rank=int(sum(s>s[0]*1e-10));ae=u[:,:rank].T@ae0;rows=[];fields={};C0=Cs[0][:nc,:nc]+Cs[1][:nc,:nc];source_error=max(float(abs(a[:,nc:]-np.tile(np.eye(6),(1,(a.shape[1]-nc)//6))).max()) for a in Aw)
 for load in loads:
  ro=np.array([64.1,0,-7]);mo=np.array([30.1,-6,-20]);rw=np.array(load['root_applied_sixwrench_N_Nmm']);mw=np.array(load['motor_applied_at_mount_origin_sixwrench_N_Nmm']);rw[3:]+=np.cross(ro,rw[:3]);mw[3:]+=np.cross(mo,mw[:3]);w=rw+mw;src=[np.r_[rw,mw],-w];rhs=np.r_[-w,w];rs=rhs*sc;be=u[:,:rank].T@rs;compat=float(abs(rs-u[:,:rank]@be).max());feas=linprog(np.zeros(nc),A_eq=ae,b_eq=be,bounds=(0,None),method='highs')
  for Leff in [14.,28.]:
   for Pfree in [0.,100.,1000.,4000.]:
    stop();spring=np.zeros(nc);spring[-4:]=Leff/(200000*14.2);delta=spring*Pfree;C=(C0+C0.T)/2+np.diag(spring);d=Cs[0][:nc,nc:]@src[0]+Cs[1][:nc,nc:]@src[1]-delta;r=dict(command_deg=load['command_deg'],effective_length_mm=Leff,free_shortening_force_reference_N=Pfree,LP_feasible=bool(feas.success),equality_compatibility=compat,actual_installed_preload_N=None)
    if feas.success and compat<1e-8:
     cs=max(abs(C).max(),1e-12);opt=minimize(lambda x:(.5*x@C@x+d@x)/cs,feas.x,jac=lambda x:(C@x+d)/cs,method='SLSQP',bounds=[(0,None)]*nc,constraints=[dict(type='eq',fun=lambda x:ae@x-be,jac=lambda x:ae)],options=dict(ftol=1e-12,maxiter=1500));x=opt.x;g=C@x+d;active=x>1e-7;gs=max(abs(g).max(),1e-15);at=ae.T;dual=linprog(np.r_[np.zeros(rank),1.],A_ub=np.vstack([np.c_[-at,-np.ones(nc)],np.c_[at[active],-np.ones(active.sum())]]),b_ub=np.r_[g/gs,-g[active]/gs],bounds=[(None,None)]*rank+[(0,None)],method='highs');lm=dual.x[:rank]*gs if dual.success else np.linalg.lstsq(ae[:,active].T,-g[active],rcond=None)[0];gap=g+ae.T@lm;rb=(sc*(u[:,:rank]@lm)).reshape(2,6);energy=[];bodychecks=[];key=f'd{load["command_deg"]}_L{int(Leff)}_P{int(Pfree)}'
     for k,b in enumerate(bodies):
      coeff=np.r_[x,src[k]];force=Fs[k]@coeff;ue=Us[k]@coeff;physicalrig=np.r_[rb[k,:3]+np.cross(rb[k,3:],np.array([30.,-6.,-20.])),100*rb[k,3:]];disp=ue+b['R']@physicalrig;res=b['K']@disp-force;en=float(ue@force/2);energy.append(en);fields[f'{key}_body{k}_u']=disp.reshape(-1,3);fields[f'{key}_body{k}_f']=force.reshape(-1,3);bodychecks.append(dict(force_residual_N=float(abs(res).max()),world_sixwrench=(Aw[k]@coeff).tolist(),strain_energy_Nmm=en,max_displacement_mm=float(np.linalg.norm(disp.reshape(-1,3),axis=1).max())))
     checks=dict(optimizer=bool(opt.success),all12equilibrium=float(abs(eq@x-rhs).max())<1e-8,average_gap=float(gap.min())>=-1e-9,nonnegative=float(x.min())>=-1e-9,complementarity=float(abs(x*gap).max())<1e-8,element_force=all(q['force_residual_N']<1e-8 for q in bodychecks),finite=bool(np.isfinite(x).all()));r.update(checks=checks,optimizer_message=str(opt.message),iterations=int(opt.nit),contact_force_N=x.tolist(),average_contact_gap_mm=gap.tolist(),equality_multiplier=lm.tolist(),rigid_world_twist=rb.tolist(),body_results=bodychecks,bolt_tension_N=x[-4:].tolist(),bolt_extension_mm=(x[-4:]*spring[-4:]).tolist(),rest_shortening_mm=delta[-4:].tolist(),total_strain_energy_Nmm=sum(energy)+float(np.dot(x*x,spring))/2,maximum_average_penetration_mm=max(0.,-float(gap.min())),maximum_complementarity_Nmm=float(abs(x*gap).max()),maximum_12row_residual=float(abs(eq@x-rhs).max()),accepted_reference=all(checks.values()),actual_product_equilibrium=False)
    rows.append(r);print(json.dumps({k:v for k,v in r.items() if k not in ['contact_force_N','average_contact_gap_mm','equality_multiplier','body_results']}),flush=True)
 np.savez_compressed(out/'fields.npz',**fields);np.savez_compressed(out/'operators.npz',body_compliance_0=Cs[0],body_compliance_1=Cs[1],world_wrench_0=Aw[0],world_wrench_1=Aw[1],equality=eq,reduced_equality=ae)
 dump(out/'rows.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_FULL_MOUNT_FIXTURE_COMPLIANT_FINITE_PORT_REFERENCE_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),geometry=ref(out/'geometry.json'),rows=ref(out/'rows.json'),field=ref(out/'fields.npz'),h_mm=h,patch_divisions=n,pressure_ports=nc,source_wrench_identity_error=source_error,algebraic_equality_rank=rank,nodes=[len(b['p']) for b in bodies],tetra=[len(b['t']) for b in bodies],accepted_conditional_average_gap_references=sum(q.get('accepted_reference',False) for q in rows),physical_fixed_DOF=0,actual_changed_CAD=[],actual_full_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Full actual Mount AND fixture elasticity; not coupons. All6 relative rigid modes solved by12worldbalance; algebraic null modes restored. Free unloaded commonworldmotion gauged, not Groundfixation.','Existing anchor38 finite pressure ports enforce integrated averagegap. Independent pointwise gap/coverage audit REQUIRED, no continuous contact PASS inferred.','Actual Root/Motor force/moment cuts and fixtureexternalplate return are signedNeumann functionals on real sharedfaces, not solved Root/Motor/host clamping.','Nominalthread-area E200GPa M5 spring with14/28mm effective length and0/100/1000/4000N freeshorteningreference is sensitivity only. Not actual preload, certified stiffnessbounds, head/nut/thread/locking or allowable.','Both adjacent and basefinest1percent remain required; time/globalenergy/fullstroke/physicalmass/minima/host/protectedpeak/final3Finger remain open.']))
 return 0 if source_error<1e-8 and all(q.get('accepted_reference',False) for q in rows) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
