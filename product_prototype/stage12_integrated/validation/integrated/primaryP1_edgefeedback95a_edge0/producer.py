"""Actual P1 finite material-owned edge/contact contrast using existing elastic QP.
Endpoint trace contact replaces prescribed uniform mean-port pressures. Fixed force
rays and planar rigid counterfaces remain conditional; no full Coulomb/rod claim.
"""
import sys,json,time,shutil,hashlib,zipfile
import numpy as np
from scipy import sparse
from scipy.linalg import qr
from scipy.sparse.linalg import splu
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import lame_parameters,linear_elasticity
import osqp
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_terminal_pair93d import stream_ref,stop
TASK='goal_primary_gusset92a_finite_edge_pressure_and_material_owned_load_footprint95'
def main(tag,source='primaryP1_pair93d_ports_h1',state_source='primaryP1_feedback94b',case_source='primaryP1_ledger94/fresh_cases.json'):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in cad['part_references'].values())
 prior=ROOT/'validation/integrated'/source;old=json.loads((prior/'summary.json').read_text());assert old['candidate_reference']==ref(cp)
 f=np.load(REPO/old['field']['path']);p=[f[f'points_{i}_mm'] for i in range(2)];tt=[f[f'tetra_{i}'] for i in range(2)];tri=f['boundary_triangles_0'];offset=[0,len(p[0])];N=3*sum(map(len,p));features=json.loads((REPO/old['contact_features']['path']).read_text());nc=len(features)
 c=np.load(REPO/old['condensed']['path']);d=np.load(prior/'three_planar_port_condensation.npz');prov=json.loads((REPO/old['operator_provenance']['path']).read_text());rawpath=REPO/prov['raw_operator']['path'];assert stream_ref(rawpath)==prov['raw_operator']
 rawdir=ROOT/'build/raw'/tag;rawdir.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(rawpath) as z,z.open('port_elastic_response_mm_N.npy') as src,(rawdir/'old_response.npy').open('wb') as dst:shutil.copyfileobj(src,dst,1024*1024)
 U=np.load(rawdir/'old_response.npy',mmap_mode='r');RB=c['rigid_basis'];oldn=nc+2;assert U.shape==(N,oldn)
 # Reconstruct original physical contact/bolt pullbacks, never a fitted support.
 rr=[];cc=[];vv=[]
 for i,q in enumerate(features):
  for term in q['terms']:
   for nd,w in zip(term['nodes'],term['weights']):
    for j,norm in enumerate(term['normal']):
     if w*norm:rr.append(i);cc.append(3*(offset[term['body']]+nd)+j);vv.append(w*norm)
 A=sparse.coo_matrix((vv,(rr,cc)),shape=(nc,N)).tocsr();head=np.load(ROOT/'validation/integrated/primaryP1_elastic93e_h1/loads.npz');seed=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/summary.json').read_text())['cases'][0];nuts=json.loads((REPO/old['bolt_ports']['path']).read_text());B=[]
 assert old['h_mm']==1.,'Head source currently guarded to h1 only'
 for i,y in enumerate([-9.5,9.5]):
  b=np.zeros((N//3,3));b[:len(p[0])]=head['bolt_head_'+str(y)]/seed['bolt_axial_tension_N'][i]
  for patch,pressure in zip(nuts[i]['patches'],nuts[i]['pressure_per_N_MPa']):np.add.at(b[:,0],offset[1]+np.array(patch['nodes']),-pressure*patch['area_mm2']*np.array(patch['weights']))
  B.append(b.ravel())
 D=sparse.vstack([A,sparse.csr_matrix(B)],format='csr');assert abs(np.asarray(D@RB).T-c['rigid_pullback']).max()<1e-12
 states=ROOT/'validation/integrated'/case_source;case=next(x for x in json.loads(states.read_text()) if x['mesh']==64);statepath=ROOT/'validation/integrated'/state_source/'coupled_state.npz';state=np.load(statepath);coef=state['force_coefficients_N'];station=case['corner_station_m'];half=(.024-.12*(station+.007))*500
 from primary_islands92c import t
 R=t.terminal(np.array(case['state']),64)[2];guard_normal=R.T@np.array([1.,0.]);guard_gravity=R.T@np.array([0.,-.1*9.80665/3]);directions=[guard_normal,-coef[4:]/np.linalg.norm(coef[4:]),guard_gravity/np.linalg.norm(guard_gravity)];magnitudes=[case['normal_N'],float(np.linalg.norm(coef[4:])),float(np.linalg.norm(guard_gravity))];assert abs(coef[:2]-guard_normal*magnitudes[0]-guard_gravity).max()<1e-12
 edges=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0);pp=p[0];edgeinfo=[];columns=[];groups=[]
 for group,(name,x,z,intervals,normal) in enumerate([('guard',28.,-104.,[(-7.7,-5.7),(5.7,7.7)],directions[0]),('PET',49.,-84.,[(-half,-5.7),(5.7,half)],directions[1]),('guard_tangent',28.,-104.,[(-7.7,-5.7),(5.7,7.7)],directions[2])]):
  candidates=edges[np.all(abs(pp[edges,0]-x)<1e-7,axis=1)&np.all(abs(pp[edges,2]-z)<1e-7,axis=1)];nodes={};segments=[]
  for a,b in candidates:
   if pp[a,1]>pp[b,1]:a,b=b,a
   den=pp[b,1]-pp[a,1]
   for low,high in intervals:
    lo=max(low,pp[a,1]);hi=min(high,pp[b,1])
    if hi-lo<1e-12:continue
    ids=[]
    for y in [lo,hi]:
     key=round(float(y),11);s=(y-pp[a,1])/den
     if key not in nodes:nodes[key]=dict(y=float(y),nodes=[int(a),int(b)],weights=[float(1-s),float(s)],tributary=0.)
     nodes[key]['tributary']+=(hi-lo)/2;ids.append(key)
    segments.append(dict(y_mm=[float(lo),float(hi)],endpoints=ids,length_mm=float(hi-lo)))
  length=sum(q['length_mm'] for q in segments);expected=sum(b-a for a,b in intervals);assert abs(length-expected)<1e-7
  for key,q in sorted(nodes.items()):
   col={}
   for nd,w in zip(q['nodes'],q['weights']):
    for j,v in zip([0,2],normal):
     if w*v:col[3*nd+j]=w*v
   groups.append(group);columns.append(col);edgeinfo.append(dict(group=group,name=name,point_mm=[x,q['y'],z],nodes=q['nodes'],weights=q['weights'],tributary_mm=q['tributary'],unit_force_XZ=normal.tolist()))
  dump(out/(name+'_trace.json'),dict(name=name,material_station_m=station if group==1 else None,half_width_mm=half if group==1 else None,length_mm=length,expected_length_mm=expected,segments=segments,endpoint_count=len(nodes),force_ray_XZ=normal.tolist(),force_magnitude_N=magnitudes[group],contact_model='Normal nonnegative/signed tangent endpoint reactions on exact clipped P1 line trace; tributary nodal quadrature. Counterface translates and rolls; resultant and zero transverse first moment prescribed. Not a resolved continuous pressure or Coulomb law.'))
 rows=[];cols=[];vals=[]
 for j,col in enumerate(columns):
  for i,v in col.items():rows.append(i);cols.append(j);vals.append(v)
 G=sparse.coo_matrix((vals,(rows,cols)),shape=(N,len(columns))).tocsc();ng=G.shape[1];groups=np.array(groups);ys=np.array([q['point_mm'][1] for q in edgeinfo]);dump(out/'edge_modes.json',edgeinfo)
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),original_operator=stream_ref(rawpath),original_pair=ref(prior/'summary.json'),fresh_rod_states=ref(states),fresh_load_state=ref(statepath),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/q) for q in ['primary_terminal_pair93d.py','primary_shoulder_elastic73b.py','primary_feedback_ledger94.py']],force_coefficients_N=coef.tolist(),actual_PET_half_width_mm=half,edge_modes=ng,actual_CAD_changed=[],physical_fixed_DOF=0,criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,energy_Nmm=1e-10,mesh=.01,time=.001)))
 print(json.dumps(dict(phase='finite_edge_modes',modes=ng,PET_half_width_mm=half,nodes=list(map(len,p)))),flush=True)
 la,mu=lame_parameters(69000,.3);blocks=[];VG=np.zeros((N,12));origin=np.array([50.4,0.,-97.5])
 for bi,(pts,tet) in enumerate(zip(p,tt)):
  stop();mesh=MeshTet(pts.T,tet.T);K=sparse.csr_matrix((3*len(pts),3*len(pts)))
  for a in range(0,len(tet),8000):stop();K+=asm(linear_elasticity(la,mu),Basis(mesh,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(a,min(a+8000,len(tet)))))
  blocks.append(K);xyz=pts[tet];vol=abs(np.linalg.det(np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2)))/6;sl=slice(3*offset[bi],3*(offset[bi]+len(pts)));rbt=RB[sl,6*bi:6*bi+6].reshape(len(pts),3,6)[tet];gv=np.zeros((len(pts),3,6))
  for j in range(4):np.add.at(gv,tet[:,j],vol[:,None,None]/20*(rbt.sum(1)+rbt[:,j]))
  VG[sl,6*bi:6*bi+6]=gv.reshape(-1,6)
 K=sparse.block_diag(blocks,format='csr');Q=np.linalg.qr(VG)[0];fac=splu(sparse.bmat([[K,sparse.csc_matrix(Q)],[sparse.csc_matrix(Q.T),None]],format='csc'));V=fac.solve(np.r_[G.toarray(),np.zeros((12,ng))])[:N];del fac
 quotient=K@V-G.toarray();quotient-=Q@(Q.T@quotient);assert abs(quotient).max()<1e-8
 F=d['force_basis_N'][:,2:4]@coef[2:4];UF=d['elastic_response_mm_N'][:,2:4]@coef[2:4];cross=np.asarray(D@V);H=np.block([[c['H_mm_N'],cross],[cross.T,np.asarray(G.T@V)]]);asym=float(abs(H-H.T).max());H=(H+H.T)/2;h=np.r_[D@UF,G.T@UF]
 E=np.c_[c['rigid_pullback'],np.asarray(RB.T@G)];eq=np.zeros((18,oldn+ng));eq[:12]=E;target=np.r_[-RB.T@F,np.zeros(6)]
 for group in range(3):
  eq[12+2*group,oldn:]=(groups==group);eq[13+2*group,oldn:]=ys*(groups==group);target[12+2*group]=magnitudes[group]
 _,qrR,piv=qr(eq.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(qrR))>1e-10));sel=piv[:rank];scale=.001
 lower=np.zeros(len(H));lower[oldn+np.flatnonzero(groups==2)]=-np.inf
 solver=osqp.OSQP();solver.setup(P=sparse.csc_matrix(H/scale),q=h/scale,A=sparse.vstack([sparse.csc_matrix(eq[sel]),sparse.eye(len(H))],format='csc'),l=np.r_[target[sel],lower],u=np.r_[target[sel],np.full(len(H),np.inf)],eps_abs=1e-12,eps_rel=1e-12,max_iter=200000,polishing=True,verbose=False);sol=solver.solve();dump(out/'qp.json',dict(status=sol.info.status,iterations=int(sol.info.iter),primal=float(sol.info.prim_res),dual=float(sol.info.dual_res),rank=rank,selected_rows=sel.tolist()));assert sol.x is not None and sol.info.status_val in [1,2],sol.info.status
 reaction=sol.x;dual=np.zeros(18);dual[sel]=scale*sol.y[:rank];lm=reaction[:oldn];edge=reaction[oldn:];u=UF+U@lm+V@edge+RB@dual[:12];gap=H@reaction+h+eq.T@dual;external=F+G@edge;total=external+D.T@lm;res=K@u-total;bolt_k=old['bolt_reference_stiffness_N_mm'];boltenergy=float(np.sum(lm[-2:]**2/(2*bolt_k)));elastic=float(u@(K@u)/2);counterfacework=float(-target[12:]@dual[12:]);halfwork=float((F@u+counterfacework)/2);finite=[];reference=[];xyz=np.r_[p[0],p[1]];uu=u.reshape(-1,3);tot=total.reshape(-1,3)
 for bi,pts in enumerate(p):
  sl=slice(offset[bi],offset[bi]+len(pts))
  for pos,rows_ in [(pts,reference),(pts+uu[sl],finite)]:rows_.append(np.r_[tot[sl].sum(0),np.cross(pos-origin,tot[sl]).sum(0)].tolist())
 trace=[]
 for group in range(3):
  mask=groups==group;plane=-dual[12+2*group]-dual[13+2*group]*ys[mask];normal_disp=np.asarray(G[:,mask].T@u);gg=normal_disp-plane;trace.append(dict(name=['guard','PET','guard_tangent'][group],endpoint_count=int(mask.sum()),active_endpoint_count=int(np.sum(abs(edge[mask])>1e-9)),counterface_normal_translation_mm=float(-dual[12+2*group]),counterface_normal_slope=float(-dual[13+2*group]),minimum_gap_mm=float(gg.min()),maximum_gap_mm=float(gg.max()),complementarity_Nmm=float(abs(gg*edge[mask]).max()),reaction_N=edge[mask].tolist(),normal_gap_mm=gg.tolist(),displacement_XZ_mm=[[float(np.array(q['weights'])@uu[np.array(q['nodes']),j]) for j in [0,2]] for q in edgeinfo if q['group']==group]))
 forceerr=float(abs(res).max());balerr=float(abs(eq@reaction-target).max());workerr=abs(elastic+boltenergy-halfwork);checks=dict(all102_CAD_hashes=True,original_element_matrix_force=forceerr<1e-8,all12_rigid_force_and_moment=balerr<1e-8,finite_edge_trace_nonpenetration=min(q['minimum_gap_mm'] for q in trace[:2])>=-1e-9,finite_edge_trace_complementarity=max(q['complementarity_Nmm'] for q in trace)<1e-8,all_nominal_Tab_and_split_overlay_gaps=float(gap[:nc].min())>=-1e-9,nonnegative_contact_reactions=float(np.r_[lm,edge[groups!=2]].min())>=-1e-9,tangent_rigid_counterface_compatibility=bool(abs(gap[oldn:][groups==2]).max()<1e-9),all_contact_complementarity=float(abs(gap*reaction).max())<1e-8,elastic_and_bolt_work=workerr<1e-10,reciprocity=asym<1e-10,material_footprint_reintegrated=True)
 mu_assumed=.4;guard_mask=groups==0;guard_tangent_demand=edge[groups==2];guard_cone_margin=mu_assumed*edge[guard_mask]-abs(guard_tangent_demand);dump(out/'guard_friction_audit.json',dict(friction_ASSUMED=mu_assumed,normal_ray_XZ=guard_normal.tolist(),gravity_tangent_ray_XZ=guard_gravity.tolist(),normal_endpoint_N=edge[guard_mask].tolist(),tangent_endpoint_N=guard_tangent_demand.tolist(),local_cone_margin_N=guard_cone_margin.tolist(),all_local_cones_feasible=bool(guard_cone_margin.min()>=-1e-9),installed_friction_and_tangent_law_qualified=False))
 np.savez_compressed(out/'field.npz',points_mm=xyz,displacement_mm=uu,external_axle_force_N=F.reshape(-1,3),edge_force_N=np.asarray(G@edge).reshape(-1,3),total_force_N=tot,normal_force_N=lm,edge_reaction_N=edge,contact_gap_mm=gap,counterface_dual=dual,body_offset=np.array(offset))
 np.savez_compressed(out/'finite_edge_condensation.npz',H_mm_N=H,h_mm=h,equality=eq,target=target,reaction_N=reaction,dual=dual,edge_basis=G.toarray(),edge_response_mm_N=V,force_coefficients_N=coef)
 dump(out/'summary.json',dict(status='ACTUAL_P1_MATERIAL_OWNED_FINITE_EDGE_CONTACT_CONDITIONAL_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),field=ref(out/'field.npz'),condensation=ref(out/'finite_edge_condensation.npz'),trace_modes=ref(out/'edge_modes.json'),qp=ref(out/'qp.json'),checks={k:bool(v) for k,v in checks.items()},force_residual_N=forceerr,rigid_and_resultant_error_N_Nmm=balerr,elastic_energy_Nmm=elastic,bolt_energy_Nmm=boltenergy,external_plus_counterface_halfwork_Nmm=halfwork,energy_error_Nmm=workerr,reference_wrenches_N_Nmm=reference,finite_deformed_wrenches_N_Nmm=finite,max_finite_deformed_wrench_N_Nmm=float(np.max(np.abs(finite))),finite_deformed_wrench_pass=bool(np.max(np.abs(finite))<1e-8),bolt_N=lm[-2:].tolist(),actual_PET_half_width_mm=half,edge_contact_traces=trace,guard_friction_audit=ref(out/'guard_friction_audit.json'),minimum_guard_Coulomb_margin_N=float(guard_cone_margin.min()),guard_normal_separate_from_gravity=True,edge_mode_count=ng,original_contact_row_count=nc,physical_fixed_DOF=0,actual_CAD_changed=[],newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,elapsed_s=time.monotonic()-start,limitations=['Actual entire Front/Back/10Railfaces/8mm2splitoverlay/bore/conicalhead/hexnut paths retained. New exact material-owned PET endpoints and guard endpoints carry solved nonnegative reactions, replacing uniform prescribed edge pressure.','Actual transformed Guard normal and signed tangent reactions solved separately with rigid counterface tangential compatibility; PET normal fixed to fresh rod contact branch. Conditional all-stick reference at zero initial tangential offset; each local Coulomb cone independently checked, no incremental slip/history or certified no-slip claim. Fixed normal force rays and planar rigid counterfaces with zero transverse resultant moment are conditional branch reductions. Full tangential Coulomb contact, flexible counterbody, finite rotation, rod re-feedback and capturedRail deformation not solved. Nodal line contact is singular; this does not certify converged continuous pressure or stress.','Typical69GPa/.3, assumed bolt core/E/length, zero retained preload, rigid capturedRail and idealRoot retained; full102body/mass/sourcecapacity/fullstroke/mesh1percent/time.1percent/globalenergy/3Finger/all22 remain unqualified.','Nominal contact inequalities at all P1 edge endpoints bound projected gap over these straight interpolated traces only. They are not curved PET surface CCD or finite-deformation contact certification.']))
 print(json.dumps(dict(checks=checks,force_N=forceerr,work_Nmm=workerr,bolt_N=lm[-2:].tolist(),traces=trace,finite_wrench=float(np.max(np.abs(finite))))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
