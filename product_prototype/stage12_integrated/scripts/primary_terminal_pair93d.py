"""P1 actual split Terminal, specialized existing floating-body contact QP.
Reuse Neumann compliance/contact reduction from primary_shoulder_elastic73b.
Real full Front/Back meshes, all clipped planar tab gaps and interface overlay.
Finite positive bearing-port axial connectors; zero-preload contrast only.
"""
import sys,json,time,shutil,hashlib,zipfile
import numpy as np
from scipy import sparse
from scipy.linalg import qr
from scipy.sparse.linalg import splu
from scipy.optimize import linprog
import osqp
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import lame_parameters,linear_elasticity
from primary_keeper_finite72 import meshpart
from primary_shoulder_elastic73b import skew,clip
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_gusset92a_compliant_terminal_contact_and_joint93'
def stream_ref(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return dict(path=str(path.relative_to(REPO)),SHA256=h.hexdigest())
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag,frontsource,h,reuse=""):
 start=time.monotonic();stop();h=float(h);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());src=ROOT/'validation/integrated'/frontsource/'summary.json';sd=json.loads(src.read_text());assert sd['candidate_reference']==ref(cp) and all(sd['checks'].values());ffile=REPO/sd['loads']['path'];fd=np.load(ffile);ps=[fd['points_mm']];ts=[fd['tetra']];tris=[fd['boundary_triangles']];backstep=REPO/cad['part_references']['F0_TERMINAL_BACK']['path'];pb,tb,trib,Vcad=meshpart(backstep,h,0);ps.append(pb);ts.append(tb);tris.append(trib);sizes=[len(q) for q in ps];offset=[0,sizes[0]];p=np.concatenate(ps);N=3*len(p);origin=np.array([50.4,0.,-97.5]);la,mu=lame_parameters(69000,.3);blocks=[];vols=[];grads=[];RB=np.zeros((N,12));volume_gauge=np.zeros_like(RB)
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),Front_STEP=cad['part_references']['F0_TERMINAL_FRONT'],Back_STEP=ref(backstep),Front_physical_port_source=ref(src),Front_load_field=ref(ffile),dependencies=[ref(ROOT/'scripts'/n) for n in ['primary_keeper_finite72.py','primary_shoulder_elastic73b.py','primary_terminal_elastic93e.py']],h_mm=h,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,physical_fixed_DOF=0,connector=dict(model='Unilateral linear tensile axial connector through fixed nonnegative actual conical head and finite Back seat pressure port shapes',E_ASSUMED_MPa=200000,core_diameter_ASSUMED_mm=2.386,effective_length_ASSUMED_mm=6.8,installed_preload_N=0,calibrated_installed_clamp_N=None),criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,energy_Nmm=1e-10,mesh=.01,time=.001),reference='Rigid actual Rail capture cut, typical material, local40 external loads; NOT full rod/contact/joint/wholeproduct equilibrium'))
 print(json.dumps(dict(phase='mesh',nodes=sizes,tetra=[len(q) for q in ts])),flush=True)
 for bi,(pp,tt) in enumerate(zip(ps,ts)):
  mesh=MeshTet(pp.T,tt.T);K=sparse.csr_matrix((3*len(pp),3*len(pp)))
  for a in range(0,len(tt),8000):stop();K+=asm(linear_elasticity(la,mu),Basis(mesh,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(a,min(a+8000,len(tt)))))
  blocks.append(K);xyz=pp[tt];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6;grads.append(np.linalg.inv(D)[:,1:,:].transpose(0,2,1));vols.append(vol);R=np.zeros((3*len(pp),6));R[:,:3]=np.tile(np.eye(3),(len(pp),1))
  for j,pt in enumerate(pp):R[3*j:3*j+3,3:]=-skew(pt-origin)/10
  RB[3*offset[bi]:3*(offset[bi]+len(pp)),6*bi:6*bi+6]=R;G=np.zeros_like(R);rbt=R.reshape(len(pp),3,6)[tt]
  for j in range(4):np.add.at(G.reshape(len(pp),3,6),tt[:,j],vol[:,None,None]/20*(rbt.sum(1)+rbt[:,j]))
  volume_gauge[3*offset[bi]:3*(offset[bi]+len(pp)),6*bi:6*bi+6]=G
 K=sparse.block_diag(blocks,format='csr');F=np.zeros_like(p);oldcase=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/summary.json').read_text())['cases'][0];obj=np.array(oldcase['object_force_local_N']);pet=np.array(oldcase['PET_on_Front_force_local_N']);cable=np.array(oldcase['cable_force_local_N']);wg=fd['object_guard']@obj/(obj@obj);wp=fd['PET_corner']@pet/(pet@pet);modes=np.zeros((N,6));modes[0:3*sizes[0]:3,0]=wg;modes[2:3*sizes[0]:3,1]=wg;modes[0:3*sizes[0]:3,4]=-wp;modes[2:3*sizes[0]:3,5]=-wp
 inv=json.loads((REPO/sd['ports']['path']).read_text())['inventory'];axle=next(q for q in inv if q['name']=='axle_cable');ids=np.array(axle['boundary_triangles']);pp=ps[0];cc=pp[ids].mean(1);cross=np.cross(pp[ids[:,1]]-pp[ids[:,0]],pp[ids[:,2]]-pp[ids[:,0]]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/(2*area[:,None]);rad=cc-[43.,0.,-92.];rad[:,1]=0;normal*=np.where(np.sum(normal*rad,axis=1)>0,1.,-1.)[:,None];fv=normal*area[:,None];W=np.r_[fv.T,np.cross(cc-origin,fv).T];_,rr,piv=qr(W.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];bearing=[]
 for mi,force in [(2,np.array([-1.,0.,0.])),(3,np.array([0.,0.,1.]))]:
  target=np.r_[force,np.cross(np.array([43.,0.,-92.])-origin,force)];fit=linprog(np.r_[np.zeros(len(ids)),1.],A_ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))],b_ub=np.zeros(len(ids)),A_eq=np.c_[W[sel],np.zeros(rank)],b_eq=target[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;ff=np.zeros_like(pp)
  for j in range(3):np.add.at(ff,ids[:,j],fit.x[:-1,None]*fv/3)
  modes[:3*sizes[0],mi]=ff.ravel();bearing.append(dict(component=mi,normal_pressure_per_N_MPa=fit.x[:-1].tolist(),six_wrench_error_N_Nmm=float(abs(W@fit.x[:-1]-target).max())))
 coefficients=np.array([obj[0],obj[2],-cable[0],cable[2],-pet[0],-pet[2]]);assert coefficients[2]>=0 and coefficients[3]>=0;F=modes@coefficients;newloads={k:fd[k] for k in fd.files if k.startswith('bolt_head_')};newloads.update(object_guard=(modes[:,0]*coefficients[0]+modes[:,1]*coefficients[1]).reshape(-1,3)[:sizes[0]],axle_cable=(modes[:,2]*coefficients[2]+modes[:,3]*coefficients[3]).reshape(-1,3)[:sizes[0]],PET_corner=(modes[:,4]*coefficients[4]+modes[:,5]*coefficients[5]).reshape(-1,3)[:sizes[0]]);np.savez_compressed(out/'actual_loads.npz',**newloads);dump(out/'actual_load_source.json',dict(status='ACTUAL_THREE_PLANAR_PORT_POSITIVE_BEARING_BASIS_LOAD_CONTRAST',candidate_reference=ref(cp),loads=ref(out/'actual_loads.npz'),parent_physical_port_load=ref(src),coefficients_N=coefficients.tolist(),axle_component_pressure_modes=bearing));ci=json.loads((out/'inputs.json').read_text());ci['Front_physical_port_source']=ref(out/'actual_load_source.json');ci['reused_Front_geometry_and_head_source']=ref(src);ci['new_physical_mechanism']='Three actual planar mechanical ports with six work-conjugate force components. Axle two positive unit pressure distributions superposed with positive coefficients, not the old combined minimax distribution. Coupled rod not solved.';dump(out/'coupled_inputs.json',ci);arows=[];features=[];seen=set();tab_ports=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/ports.json').read_text());groups={}
 for c in tab_ports['tab_cells']:groups.setdefault((c['owner'],c['label']),[]).append(c)
 def addrow(kind,point,terms,key):
  if key in seen:return
  seen.add(key);row={}
  for bi,nodes,bary,normal in terms:
   for nd,wt in zip(nodes,bary):
    for j in range(3):
     val=float(wt*normal[j])
     if val:row[3*(offset[bi]+int(nd))+j]=row.get(3*(offset[bi]+int(nd))+j,0.)+val
  arows.append(row);features.append(dict(kind=kind,point_mm=np.array(point).tolist(),terms=[dict(body=bi,nodes=np.array(nd).tolist(),weights=np.array(wt).tolist(),normal=np.array(n).tolist()) for bi,nd,wt,n in terms]))
 for (owner,label),group in groups.items():
  bi=0 if owner=='F0_TERMINAL_FRONT' else 1;pp=ps[bi];normal=np.array(group[0]['normal_on_Terminal']);axis=int(np.argmax(abs(normal)));other=[j for j in range(3) if j!=axis];cc=np.array([q['centroid_mm'] for q in group]);half=(cc[:,other].max(0)-cc[:,other].min(0))/2;lo=cc[:,other].min(0)-half;hi=cc[:,other].max(0)+half;x=cc[0,axis]
  for nd in tris[bi][np.all(abs(pp[tris[bi],axis]-x)<1e-7,axis=1)]:
   poly=list(np.eye(3))
   for j,l,u in zip(other,lo,hi):
    for lim,sg in [(l,1),(u,-1)]:
     poly=clip(poly,pp[nd],j,lim,sg)
     if not poly:break
    if not poly:break
   for wt in poly:
    pt=wt@pp[nd];addrow('Rigid_Rail_'+owner+'_'+label,pt,[(bi,nd,wt,normal)],(bi,label,*np.round(pt,10)))
 # All overlay vertices of the two actual matching split-plane triangle traces.
 # Linear P1 difference over each overlay polygon reaches minima at vertices.
 for face in tab_ports['Front_Back_compression_faces']:
  bb=np.array(face['bounds_mm']);x=bb[0];ft=tris[0][np.all(abs(ps[0][tris[0],0]-x)<1e-7,axis=1)];bt=tris[1][np.all(abs(ps[1][tris[1],0]-x)<1e-7,axis=1)]
  for nf in ft:
   poly=list(np.eye(3))
   for ax,lim,sg in [(1,bb[1],1),(1,bb[4],-1),(2,bb[2],1),(2,bb[5],-1)]:
    poly=clip(poly,ps[0][nf],ax,lim,sg)
    if not poly:break
   if len(poly)<3:continue
   fxyz=ps[0][nf];fyz=fxyz[:,1:];bbox=(np.array(poly)@fxyz)[:,1:]
   for nb in bt:
    byz=ps[1][nb,1:]
    if np.any(byz.max(0)<bbox.min(0)-1e-9) or np.any(byz.min(0)>bbox.max(0)+1e-9):continue
    # Barycentric Back coordinates affine in Front barycentric coordinates.
    transform=np.c_[np.ones(3),fyz]@np.linalg.inv(np.c_[np.ones(3),byz]);overlay=poly.copy()
    for col in range(3):
     new=[]
     for a,b in zip(overlay,overlay[1:]+overlay[:1]):
      da=a@transform[:,col];db=b@transform[:,col]
      if da>=-1e-12:new.append(a)
      if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
     overlay=new
     if not overlay:break
    for wt in overlay:
     pt=wt@fxyz;wb=wt@transform;addrow('Front_Back_overlay',pt,[(0,nf,wt,[-1,0,0]),(1,nb,wb,[1,0,0])],('interface',*np.round(pt,10)))
 rr=[];cc=[];vv=[]
 for i,row in enumerate(arows):
  for j,v in row.items():rr.append(i);cc.append(j);vv.append(v)
 A=sparse.coo_matrix((vv,(rr,cc)),shape=(len(arows),N)).tocsr();B=[];nutinfo=[]
 def wrench(pp,f):return np.r_[f.sum(0),np.cross(pp-origin,f).sum(0)]
 for y in [-9.5,9.5]:
  oldcase=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/summary.json').read_text())['cases'][0];oldt=oldcase['bolt_axial_tension_N'][0 if y<0 else 1];bf=fd['bolt_head_'+str(y)]/oldt;pp=ps[1];tt=tris[1]
  # Actual hex nut / Back contact footprint, not an inscribed sampled disk.
  from baseline_registry import S1
  sys.path.insert(0,str(S1/'scripts'))
  from incremental_stage1 import read,bounds
  from primary_anchor_contact38 import common_faces,surface_moment
  from OCP.TopExp import TopExp_Explorer
  from OCP.TopAbs import TopAbs_VERTEX
  from OCP.BRep import BRep_Tool
  from OCP.TopoDS import TopoDS
  from scipy.spatial import ConvexHull
  nutname='F0_TERMINAL_FLUSH_NUT_'+str(y);nutstep=REPO/cad['part_references'][nutname]['path'];fs=common_faces(read(nutstep),read(backstep),0,54.);assert len(fs)==1;vertices=[];it=TopExp_Explorer(fs[0],TopAbs_VERTEX)
  while it.More():
   pt=BRep_Tool.Pnt_s(TopoDS.Vertex_s(it.Current()));vertices.append([pt.Y(),pt.Z()]);it.Next()
  verts=np.unique(np.round(vertices,12),axis=0);hull=ConvexHull(verts);ids=tt[np.all(abs(pp[tt,0]-54)<1e-7,axis=1)];records=[]
  for nd in ids:
   poly=list(np.eye(3));xyz=pp[nd]
   for normal in hull.equations:
    new=[];val=xyz[:,1:]@normal[:2]+normal[2]
    for a,b in zip(poly,poly[1:]+poly[:1]):
     da=-a@val;db=-b@val
     if da>=-1e-12:new.append(a)
     if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
    poly=new
    if not poly:break
   for a,b in zip(poly[1:-1],poly[2:]):
    bc=np.array([poly[0],a,b]);pts=bc@xyz;ar=np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))/2
    if ar>1e-14:records.append((nd,bc.mean(0),ar,pts.mean(0)))
  assert records;area=np.array([q[2] for q in records]);points=np.array([q[3] for q in records]);cols=np.zeros((6,len(records)));cols[0]=-area;cols[4]=-(points[:,2]+88)*area;cols[5]=(points[:,1]-y)*area;sel=[0,4,5];eq=np.c_[cols[sel],np.zeros(3)];ub=np.c_[np.eye(len(records)),-np.ones(len(records))];fit=linprog(np.r_[np.zeros(len(records)),1.],A_ub=ub,b_ub=np.zeros(len(records)),A_eq=eq,b_eq=[-1,0,0],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;bn=np.zeros_like(pp)
  for (nd,weights,ar,pt),pressure in zip(records,fit.x[:-1]):np.add.at(bn[:,0],nd,-pressure*ar*weights)
  assert abs(wrench(pp,bn)+wrench(ps[0],bf)).max()<1e-8;B.append(np.r_[bf.ravel(),bn.ravel()]);nutinfo.append(dict(y_mm=y,actual_nut_STEP=ref(nutstep),hull_YZ_mm=verts[hull.vertices].tolist(),mesh_clipped_area_mm2=float(area.sum()),BRep_shared_area_mm2=surface_moment(fs[0])[0],patches=[dict(nodes=q[0].tolist(),weights=q[1].tolist(),area_mm2=q[2],centroid_mm=q[3].tolist()) for q in records],pressure_per_N_MPa=fit.x[:-1].tolist(),pressure_shape_not_contact_law=True))
 B=sparse.csr_matrix(np.array(B));D=sparse.vstack([A,B],format='csr');nc=A.shape[0];npres=D.shape[0];bolt_k=200000*np.pi*2.386**2/4/6.8;Q=np.linalg.qr(volume_gauge)[0];fac=splu(sparse.bmat([[K,sparse.csc_matrix(Q)],[sparse.csc_matrix(Q.T),None]],format='csc'));UF=fac.solve(np.r_[F,np.zeros(12)])[:N];U=None if reuse else np.empty((N,npres))
 print(json.dumps(dict(phase='compliance',contact_rows=nc,DOF=N,bolt_reference_k_N_mm=bolt_k)),flush=True)
 reuse_guard=None
 if reuse:
  prior=ROOT/'validation/integrated'/reuse;previous=json.loads((prior/'summary.json').read_text());assert previous['candidate_reference']==ref(cp) and previous['h_mm']==h;pf=np.load(REPO/previous['field']['path'])
  for bi in range(2):assert np.array_equal(ps[bi],pf[f'points_{bi}_mm']) and np.array_equal(ts[bi],pf[f'tetra_{bi}']) and np.array_equal(tris[bi],pf[f'boundary_triangles_{bi}'])
  assert features==json.loads((REPO/previous['contact_features']['path']).read_text())
  operator=REPO/previous['condensed']['path']
  if not operator.exists():
   relocation=ROOT/'validation/integrated/primary93_raw_relocation/summary.json';rr=json.loads(relocation.read_text());assert rr['original_path']==str(operator.relative_to(REPO));operator=REPO/rr['preserved_path'];assert stream_ref(operator)['SHA256']==rr['SHA256']
  prevop=np.load(operator);assert np.array_equal(np.asarray(A@RB).T,prevop['rigid_pullback'][:,:nc]);del prevop;cache_dir=ROOT/'build/raw'/(tag+'_verified_cache');cache_dir.mkdir(parents=True,exist_ok=False);cache=cache_dir/'contact_operator.npy'
  with zipfile.ZipFile(operator) as z, z.open('port_elastic_response_mm_N.npy') as source_stream, cache.open('wb') as target_stream:shutil.copyfileobj(source_stream,target_stream,1024*1024)
  U=np.load(cache,mmap_mode='c');assert U.shape==(N,npres)
  rhs=B.T.toarray();U[:,nc:]=fac.solve(np.r_[rhs,np.zeros((12,2))])[:N]
  rng=np.random.default_rng(93);errors=[]
  for j in range(3):
   direction=rng.normal(size=nc);zz=K@(U[:,:nc]@direction)-A.T@direction;zz-=Q@(Q.T@zz);errors.append(float(abs(zz).max()))
  assert max(errors)<1e-8;reuse_guard=dict(source=ref(prior/'summary.json'),operator=stream_ref(operator),exact_candidate_mesh_contact_features_and_rigid_pullback=True,stream_extracted_cache=stream_ref(cache),private_copy_on_write_mapping=True,recomputed_bolt_modes=2,random_quotient_equation_errors_N=errors)
 else:
  for i in range(0,npres,32):stop();rhs=D[i:i+32].T.toarray();U[:,i:i+32]=fac.solve(np.r_[rhs,np.zeros((12,rhs.shape[1]))])[:N]

 UE=fac.solve(np.r_[modes,np.zeros((12,6))])[:N];cross_port=D@UE;port_compliance=modes.T@UE;gauge_residual=modes-K@UE;gauge_error=float(abs(gauge_residual-Q@(Q.T@gauge_residual)).max());reciprocity=float(abs(port_compliance-port_compliance.T).max());assert gauge_error<1e-8 and reciprocity<1e-10;np.savez_compressed(out/'three_planar_port_condensation.npz',force_basis_N=modes,elastic_response_mm_N=UE,contact_cross_compliance_mm_N=cross_port,port_compliance_mm_N=port_compliance,rigid_force_target_per_N=-RB.T@modes,port_rigid_pullback=modes.T@RB,reference_coefficients_N=coefficients);dump(out/'three_planar_ports.json',dict(names=['guard_X','guard_Z','axle_minusX','axle_plusZ','PET_minusX','PET_minusZ'],meaning='Three actual planar ports, six scalar force components; NOT6DOFwrenchclosure. Fixed positive bore pressure shapes; pointwork-conjugate small displacement reference.',condensation=ref(out/'three_planar_port_condensation.npz'),original_quotient_equation_error_N=gauge_error,reciprocity_error_mm_N=reciprocity,coefficients_N=coefficients.tolist(),axle_pressure_modes=bearing,contact_QP_not_rod_coupled=True))
 del fac;H=np.asarray(D@U);asym=float(abs(H-H.T).max());H=(H+H.T)/2;H[nc:,nc:]+=np.eye(2)/bolt_k;hv=np.asarray(D@UF);E=np.asarray(D@RB).T;target=-RB.T@F;_,rr,piv=qr(E.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];scale=.001;solver=osqp.OSQP();solver.setup(P=sparse.csc_matrix(H/scale),q=hv/scale,A=sparse.vstack([sparse.csc_matrix(E[sel]),sparse.eye(npres)],format='csc'),l=np.r_[target[sel],np.zeros(npres)],u=np.r_[target[sel],np.full(npres,np.inf)],eps_abs=1e-12,eps_rel=1e-12,max_iter=200000,polishing=True,verbose=False);sol=solver.solve();dump(out/'qp.json',dict(status=sol.info.status,iterations=int(sol.info.iter),primal_residual=float(sol.info.prim_res),dual_residual=float(sol.info.dual_res),rigid_rank=rank,selected_rigid_rows=sel.tolist(),normal_force_N=sol.x.tolist() if sol.x is not None else None));assert sol.x is not None and sol.info.status_val in [1,2],sol.info.status;lam=sol.x;alpha=np.zeros(12);alpha[sel]=scale*sol.y[:rank];u=UF+U@lam+RB@alpha;force=F+D.T@lam;gap=A@u;bolt_extension=-B@u;res=K@u-force;wbal=RB.T@force;contact_comp=abs(lam[:nc]*gap);bolt_error=bolt_extension-lam[nc:]/bolt_k;energy=0.;internal=np.zeros(N);stress_fields=[];peak=[]
 for bi,(pp,tt,vol,grad) in enumerate(zip(ps,ts,vols,grads)):
  sl=slice(3*offset[bi],3*(offset[bi]+len(pp)));uu=u[sl].reshape(-1,3);dg=np.einsum('tai,taj->tij',uu[tt],grad);eps=(dg+dg.transpose(0,2,1))/2;sig=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',sig,grad,vol);fi=np.zeros_like(pp)
  for j in range(4):np.add.at(fi,tt[:,j],ef[:,j])
  internal[sl]=fi.ravel();energy+=float(np.sum(.5*np.sum(sig*eps,axis=(1,2))*vol));dev=sig-np.trace(sig,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;peak.append(float(np.sqrt(1.5*np.sum(dev*dev,axis=(1,2))).max()));stress_fields.append(sig)
 boltenergy=float(np.sum(lam[nc:]**2/(2*bolt_k)));work=float(u@F/2);indres=float(abs(internal-force).max());checks=dict(original_force=float(abs(res).max())<1e-8,independent_element_force=indres<1e-8,all12_rigid_wrenches=float(abs(wbal).max())<1e-8,all_clipped_planar_gaps=float(gap.min())>=-1e-9,nonnegative=float(lam.min())>=-1e-9,complementarity=float(contact_comp.max())<1e-8,bolt_tensile_law=float(abs(bolt_error).max())<1e-9,independent_elastic_plus_bolt_work=abs(energy+boltenergy-work)<1e-10,compliance_reciprocity=asym<1e-10,finite=bool(np.isfinite(u).all()))
 save=dict(displacement_mm=u.reshape(-1,3),external_force_N=F.reshape(-1,3),total_force_N=force.reshape(-1,3),independent_internal_force_N=internal.reshape(-1,3),normal_force_N=lam[:nc],contact_gap_mm=gap,bolt_tension_N=lam[nc:],bolt_extension_mm=bolt_extension,rigid_increment=alpha)
 for i in range(2):save.update({f'points_{i}_mm':ps[i],f'tetra_{i}':ts[i],f'boundary_triangles_{i}':tris[i],f'stress_{i}_MPa':stress_fields[i]})
 np.savez_compressed(out/'field.npz',**save);operator_dir=ROOT/'build/raw'/tag;operator_dir.mkdir(parents=True,exist_ok=False);operator=operator_dir/'elastic_operator.npz';np.savez_compressed(operator,port_elastic_response_mm_N=U,rigid_basis=RB);np.savez_compressed(out/'condensed.npz',H_mm_N=H,h_mm=hv,rigid_pullback=E,external_rigid_target_N_Nmm_scaled=target,contact_force_N=lam,rigid_basis=RB,elastic_free_response_mm=UF,bolt_elastic_response_mm_N=U[:,nc:]);dump(out/'operator_provenance.json',dict(raw_operator=stream_ref(operator),bytes=operator.stat().st_size,reuse_guard=reuse_guard,stored_under_existing_ignored_build_raw=True));dump(out/'contact_features.json',features);dump(out/'bolt_ports.json',nutinfo)
 dump(out/'port_displacement.json',dict(work_conjugate_displacements_mm=(modes.T@u).tolist(),guard_XZ_mm=(modes.T@u)[:2].tolist(),axle_XZ_mm=[float(-(modes.T@u)[2]),float((modes.T@u)[3])],PET_XZ_mm=(-(modes.T@u)[4:]).tolist(),note='Reference physical port shapes, not actual bearing contact interpolation or a solved rod feedback.'));dump(out/'summary.json',dict(port_displacement=ref(out/'port_displacement.json'),status='ACTUAL_SPLIT_TERMINAL_ELASTIC_CONTACT_ZERO_PRELOAD_REFERENCE' if all(checks.values()) else 'ACTUAL_SPLIT_TERMINAL_ELASTIC_CONTACT_FAIL',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'coupled_inputs.json'),three_planar_ports=ref(out/'three_planar_ports.json'),field=ref(out/'field.npz'),condensed=ref(out/'condensed.npz'),contact_features=ref(out/'contact_features.json'),bolt_ports=ref(out/'bolt_ports.json'),qp=ref(out/'qp.json'),operator_provenance=ref(out/'operator_provenance.json'),checks=checks,h_mm=h,nodes=sizes,tetra=[len(q) for q in ts],physical_fixed_DOF=0,free_body_DOF=12,rigid_reaction_rank=rank,neutral_rigid_modes=12-rank,contact_rows=nc,active_rows=int(np.sum(lam[:nc]>1e-9)),bolt_tension_N=lam[nc:].tolist(),bolt_extension_mm=bolt_extension.tolist(),installed_preload_N=0,actual_installed_retained_clamp_N=None,bolt_reference_stiffness_N_mm=bolt_k,max_original_force_residual_N=float(abs(res).max()),max_independent_force_residual_N=indres,max12_rigid_wrench_scaled_N=float(abs(wbal).max()),minimum_clipped_gap_mm=float(gap.min()),complementarity_Nmm=float(contact_comp.max()),bolt_law_error_mm=float(abs(bolt_error).max()),static_elastic_energy_Nmm=energy,bolt_energy_Nmm=boltenergy,external_halfwork_Nmm=work,energy_error_Nmm=abs(energy+boltenergy-work),max_displacement_mm=float(np.linalg.norm(u.reshape(-1,3),axis=1).max()),max_element_vonMises_MPa=peak,compliance_asymmetry_mm_N=asym,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Entire actual Front and Back, finite rigid Rail contact seats and complete planar P1 overlay gaps. Typical69GPa/.3; ideal rigid Rail captured cut. Rod deformation feedback not solved. No actual whole102body equilibrium.','Zero installed preload contrast; assumed bolt core/E/effective length and unilateral axial stiffness. Finite conical head/actual hex nut-Back finite clipped seat port shapes carry exact forces and moments but fixed pressure shapes are not solved elastic head/nut/thread contact, tightening/locking or source capacity.','Three Back in-plane neutral modes retain zero load, not stability/fixation proof. Contact is linearized nominal planar reference, no finite deformation/curved free-surface CCD certificate.','Guard/PET actual edge loads singular; no converged peak/strength. Conditional100g3share/mu.4 and idealRoot remain; fullstroke/mesh1percent/time.1percent/globalenergy/materialminima/calibratedclamp/3Finger/all22 unqualified.','Static elastic+bolt work identity is local linear reference only, not global stored-energy closure or released load capacity.']))
 print(json.dumps(dict(checks=checks,bolt_N=lam[nc:].tolist(),gap_mm=float(gap.min()),force_N=float(abs(res).max()),independent_N=indres,energy_error_Nmm=abs(energy+boltenergy-work),rigid_rank=rank)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
