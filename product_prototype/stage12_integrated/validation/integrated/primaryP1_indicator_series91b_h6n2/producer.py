"""P1 finitecontact exchange on the existing anchor38 floating body operators.
All original pressure ports retained; exact finitecell affine extrema add paired
P1 virtual-work point columns. Conditional connector/material/sourcecuts retained.
"""
import sys,json,shutil,time,gc
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.linalg import qr
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import linear_elasticity,lame_parameters
import osqp
from indicator_series91b import solve as series_solve,force as disc_force,closure,complementary,inverse,K as boltK
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_anchor_contact38 import H,bary
TASK='goal_primary_indicator90a_coupled_stack_compliance_and_terminal_contact91'
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def features(a,cells,us):
 result=[]
 for idx,c in enumerate(cells):
  pts=[a[k]['points_mm'][c['nodes'][k]] for k in range(2)];uv=[us[k][c['nodes'][k]] for k in range(2)];n=np.array(c['normal']);gr=[]
  for k in range(2):gr.append(np.linalg.pinv((pts[k][1:]-pts[k][0]).T).T@(uv[k][1:]-uv[k][0])@n)
  g=gr[0]-gr[1];qq=list(c['vertices_mm'])
  for arc in c['arcs']:
   normal=np.array(arc['normal']);tang=g-normal*(g@normal);norm=np.linalg.norm(tang)
   if norm>1e-20:
    centre=np.array(arc['center_mm'])
    for q in [centre-arc['radius_mm']*tang/norm,centre+arc['radius_mm']*tang/norm]:
     angle=np.arctan2((q-centre)@arc['Y'],(q-centre)@arc['X'])
     if any(arc['first']-1e-10<=angle+z*2*np.pi<=arc['last']+1e-10 for z in [-1,0,1,2]):qq.append(q.tolist())
  for q in qq:
   weights=[bary(pts[k],np.array(q)) for k in range(2)];gap=float(n@(weights[0]@uv[0]-weights[1]@uv[1]));result.append(dict(cell=idx,nodes=c['nodes'],weights=[w.tolist() for w in weights],point_mm=list(q),normal=n.tolist(),gap_mm=gap))
 return result

def world_wrenches(points,F):
 f=F.reshape(len(points),3,-1);x,y,z=points.T
 return np.vstack([f.sum(0),np.sum(y[:,None]*f[:,2]-z[:,None]*f[:,1],axis=0),np.sum(z[:,None]*f[:,0]-x[:,None]*f[:,2],axis=0),np.sum(x[:,None]*f[:,1]-y[:,None]*f[:,0],axis=0)])
def main(tag,base_tag,cache_tag,bucket):
 bucket_mm=float(bucket)
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');base=ROOT/'validation/integrated'/base_tag;cache=ROOT/'validation/integrated'/cache_tag/'finite_cells.json';cd=json.loads(cache.read_text());assert ref(base/'summary.json')==cd['source'];a=[dict(np.load(base/f'body{k}_operators.npz')) for k in range(2)];assert [ref(base/f'body{k}_operators.npz') for k in range(2)]==cd['body_operators'];cells=cd['cells'];source=json.loads((base/'summary.json').read_text());rows0=[];geo=json.loads((base/'geometry.json').read_text());cp=REPO/source['candidate_reference']['path'];D=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());nc0=len(geo['patches']);nc=nc0;boltids=np.arange(nc0-4,nc0);Us=[b['U'] for b in a];Fs=[b['F'] for b in a];bodies=[];added=[];seen=set()
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),base=ref(base/'summary.json'),cache=ref(cache),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/q) for q in ['primary_anchor_contact38.py','primary_ground_compliant86c.py','axial_bearing86.py','verify_ground86c_cache.py','finite_ground86d.py']],max_exchange=10,max_new_points_per_exchange=64,point_selection=dict(physical_bucket_mm=bucket_mm,rule='Worst finiteextremum per physicalsurfacecell'),predecessor=ref(ROOT/"validation/integrated/primaryP1_groundfinite86d/summary.json"),criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,mesh_relative=.01,time_relative=.001),cases=[dict(command_deg=d,Leff_mm=16.475,reference_disc_deflection_mm=s) for d in [6,20] for s in [.225]],law=ref(ROOT/'scripts/indicator_series91b.py'),law_scope='Normalizedsource209N@.225mm DINshape sensitivity; no installedclamp interval. Actual lowerseat/Mountandnut/fixture footprints. Seats rigid axialreduction; bending/guidance/flatness/capacity unqualified',source_and_material_and_conditional_connector_unchanged=True,operator_output='F/mesh/rigid saved; dense quotient U is transient, physical fields and all exchange fields retained',physical_fixed_DOF=0))
 for k,b in enumerate(a):
  E,nu=(69000.,.33) if k==0 else (200000.,.3);p=b['points_mm'];t=b['tetra'];N=3*len(p);m=MeshTet(p.T,t.T);la,mu=lame_parameters(E,nu);K=sparse.csr_matrix((N,N))
  for first in range(0,len(t),8000):
   stop();K+=asm(linear_elasticity(la,mu),Basis(m,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(first,min(first+8000,len(t)))))
  R,Q=b['rigid'],b['gauge'];_,_,pivot=qr(R.T,mode='economic',pivoting=True);free=np.setdiff1d(np.arange(N),np.sort(pivot[:6]));fac=splu((K[free][:,free]/E).tocsc(),permc_spec='MMD_AT_PLUS_A');bodies.append(dict(K=K,R=R,Q=Q,free=free,fac=fac,E=E))
 cases=[]
 loads=json.loads((ROOT/'validation/integrated/primaryP1_finitearealoadpath85c/loads.json').read_text())
 for load in loads:
  ro=np.array([64.1,0,-7]);mo=np.array([30.1,-6,-20]);rw=np.array(load['root_applied_sixwrench_N_Nmm']);mw=np.array(load['motor_applied_at_mount_origin_sixwrench_N_Nmm']);rw[3:]+=np.cross(ro,rw[:3]);mw[3:]+=np.cross(mo,mw[:3]);w=rw+mw
  for s0 in [.225]:
   cases.append(dict(key=f'd{load["command_deg"]}_s{round(s0*1000)}',command_deg=load['command_deg'],P=float(disc_force(s0)),s0=s0,src=[np.r_[rw,mw],-w]))
 journal=[];final=[];fields={}
 for iteration in range(10):
  stop();Cs=[F.T@U for F,U in zip(Fs,Us)];Aw=[world_wrenches(a[k]['points_mm'],F) for k,F in enumerate(Fs)];eq=np.vstack([q[:,:nc] for q in Aw]);sc=np.tile([1,1,1,.01,.01,.01],2);uu,ss,vv=np.linalg.svd(eq*sc[:,None],full_matrices=False);rank=int(sum(ss>ss[0]*1e-10));ae=uu[:,:rank].T@(eq*sc[:,None]);pending=[];final=[];fields={}
  for case in cases:
   stop();src=case['src'];rhs=np.r_[-Aw[0][:,nc:]@src[0],-Aw[1][:,nc:]@src[1]];be=uu[:,:rank].T@(rhs*sc);spring=np.zeros(nc);spring[boltids]=1/boltK;delta=np.zeros(nc);delta[boltids]=case['s0']+case['P']/boltK;C=Cs[0][:nc,:nc]+Cs[1][:nc,:nc];C=(C+C.T)/2;d=Cs[0][:nc,nc:]@src[0]+Cs[1][:nc,nc:]@src[1];initial=np.pad(case['previous'],(0,nc-len(case['previous']))) if 'previous' in case else None;x,lm,gap,nonlinear=series_solve(C,d,ae,be,boltids,delta[boltids][0],initial);case['previous']=x.copy();rb=(sc*(uu[:,:rank]@lm)).reshape(2,6);disp=[];br=[]
   for k,b in enumerate(bodies):
    coef=np.r_[x,src[k]];f=Fs[k]@coef;u=Us[k]@coef+b['R']@np.r_[rb[k,:3]+np.cross(rb[k,3:],[30.,-6.,-20.]),100*rb[k,3:]];disp.append(u.reshape(-1,3));fields[f'{case["key"]}_body{k}_u']=disp[-1];fields[f'{case["key"]}_body{k}_f']=f.reshape(-1,3);br.append(dict(force_residual_N=float(abs(b['K']@u-f).max()),energy_Nmm=float(u@f/2),world_sixwrench_N_Nmm=(Aw[k]@coef).tolist()))
   ff=features(a,cells,disp);worst=min(q['gap_mm'] for q in ff);viol=sorted([q for q in ff if q['gap_mm']<-1e-9],key=lambda q:q['gap_mm']);diverse={};
   for feature in viol:
    bucket=tuple(np.floor(np.array(feature['point_mm'])/bucket_mm).astype(int))+tuple(feature['normal'])
    if bucket not in diverse:diverse[bucket]=feature
   pending.extend(list(diverse.values())[:96]);checks=dict(solver=nonlinear['success'],all12_equilibrium=float(abs(eq@x-rhs).max())<1e-8,original_average_gaps=float(gap.min())>=-1e-9,nonnegative=float(x.min())>=-1e-9,complementarity=float(abs(x*gap).max())<1e-8,force=all(q['force_residual_N']<1e-8 for q in br),all_finite_surface_gaps=worst>=-1e-9,finite=bool(np.isfinite(x).all()));r=dict(case=case['key'],command_deg=case['command_deg'],effective_length_mm=16.475,free_shortening_force_reference_N=case['P'],reference_disc_deflection_mm=case['s0'],solver_status=nonlinear['message'],iterations=nonlinear['iterations'],nonlinear_series=nonlinear,contact_force_N=x.tolist(),average_contact_gap_mm=gap.tolist(),bolt_tension_N=x[boltids].tolist(),bolt_extension_mm=(x[boltids]*spring[boltids]).tolist(),rest_shortening_mm=delta[boltids].tolist(),rigid_world_twist=rb.tolist(),minimum_finite_gap_mm=worst,violating_finite_extrema=len(viol),worst_witness=min(ff,key=lambda q:q['gap_mm']),all12_residual=float(abs(eq@x-rhs).max()),complementarity_Nmm=float(abs(x*gap).max()),body_results=br,body_strain_energy_Nmm=sum(q['energy_Nmm'] for q in br),series_complementary_energy_Nmm=float(sum(complementary(x[boltids]))),total_strain_energy_Nmm=None,checks=checks,accepted_conditional_reference=all(checks.values()),whole_product_accepted=False);final.append(r);print(json.dumps(dict(exchange=iteration,case=case['key'],ports=nc,minimum_gap_mm=worst,checks=checks)),flush=True)
  journal.append(dict(exchange=iteration,ports=nc,all_original_ports_retained=True,rows=final));dump(out/'exchange.json',journal);np.savez_compressed(out/f'fields_exchange{iteration:02}.npz',**fields)
  if all(q['accepted_conditional_reference'] for q in final) or iteration==9:break
  new=[]
  for q in sorted(pending,key=lambda q:q['gap_mm']):
   key=tuple(np.round(q['point_mm'],9))+tuple(q['normal'])
   if key not in seen:seen.add(key);new.append(q)
   if len(new)>=64:break
  if not new:break
  for k,b in enumerate(bodies):
   Fnew=np.zeros((len(a[k]['points_mm'])*3,len(new)))
   for j,q in enumerate(new):
    for nd,w in zip(q['nodes'][k],q['weights'][k]):Fnew[3*nd:3*nd+3,j]+=np.array(q['normal'])*w*(1 if k==0 else -1)
   R,Q=b['R'],b['Q'];dual=np.linalg.solve(R.T@Q.T,R.T@Fnew);balanced=Fnew-Q.T@dual;Unew=np.zeros_like(Fnew);Unew[b['free']]=b['fac'].solve(balanced[b['free']]/b['E']);
   for refinement in range(3):Unew[b['free']]+=b['fac'].solve((balanced-b['K']@Unew)[b['free']]/b['E'])
   Unew-=R@np.linalg.solve(Q@R,Q@Unew);Fs[k]=np.c_[Fs[k][:,:nc],Fnew,Fs[k][:,nc:]];Us[k]=np.c_[Us[k][:,:nc],Unew,Us[k][:,nc:]]
  added.extend(new);nc+=len(new)
 dump(out/'added_points.json',dict(source_cache=ref(cache),points=added,all_original_ports_retained=True,bolt_columns=boltids.tolist()));dump(out/'rows.json',final);np.savez_compressed(out/'fields.npz',**fields)
 for k in range(2):np.savez_compressed(out/f'body{k}_operators.npz',points_mm=a[k]['points_mm'],tetra=a[k]['tetra'],boundary_triangles=a[k]['boundary_triangles'],F=Fs[k],rigid=a[k]['rigid'],gauge=a[k]['gauge'])
 dump(out/'summary.json',dict(status='ACTUAL_P1_NONLINEAR_INDICATOR_SERIES_FULL_MOUNT_FIXTURE_REFERENCE_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),base=ref(base/'summary.json'),cache=ref(cache),fields=ref(out/'fields.npz'),rows=ref(out/'rows.json'),law=ref(ROOT/'scripts/indicator_series91b.py'),installed_clamp_qualified_interval_N=None,added_points=ref(out/'added_points.json'),exchange=ref(out/'exchange.json'),original_pressure_ports=nc0,final_contact_ports=nc,exchanges=len(journal),case_count=len(final),accepted_conditional_references=sum(q['accepted_conditional_reference'] for q in final),all_original_ports_retained=True,physical_fixed_DOF=0,actual_full_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Existinganchor38/85finitefeature exchange adapted tosameactualtwofullbodies. ExactBRepoverlay coveredfiniteP1surface,alloriginalaveragepressureportconstraints retained. Pairedpointnormalforces arediscretization, notcontactmaterialpenalties.','Actualgeometry but conditional typicalelasticmaterials, signedRoot/Motor/hostNeumanncuts andnominalthreadarea axialconnector/free-shorteningrefs. No installedpreload, bolt bending/head/thread/locking/sourcecapacity orcomplete90bodyoperation.','h6bulk andpressurefeatures only; newindependentforce/energy/fullfinitegap verification and1percentmesh/time.1percent/globalenergy remainrequired.']))
 return 0 if all(q['accepted_conditional_reference'] for q in final) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
