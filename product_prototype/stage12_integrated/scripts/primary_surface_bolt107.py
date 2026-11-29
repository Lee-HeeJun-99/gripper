"""Actual P1 smooth cone vertices and full hex polygon corner unilateral ports.
Frozen actual Front/Back diagnostic, not a complete product equilibrium.
"""
import sys,json,shutil
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize,nnls
from scipy.spatial import ConvexHull
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_counterbody106 import CP,TASK
from primary_carrier_frame104 import stop
from primary_unilateral_bolt106 import K,skew

def values(q,points,center,nut):
 R=expm(skew(q[3:6]));z=(points-center-q[:3])@R
 radial=np.sqrt(np.sum(z[:,1:]**2,axis=1));g=(z[:,0]+radial)/np.sqrt(2)
 g[nut]=3.8+q[6]-z[nut,0]
 return g

def jac(q,*args):
 J=np.empty((len(args[0]),7))
 for j in range(7):
  z=q.astype(complex);z[j]+=1j*1e-25;J[:,j]=np.imag(values(z,*args))/1e-25
 return J

def main(tag,source,seed):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());assert s['candidate_reference']==ref(CP)
 obj=REPO/s['source_result']['path'];os=json.loads(obj.read_text());base=REPO/os['source_result']['path'];d=np.load(base.parent/'field.npz');f=np.load(obj.parent/'field.npz');X=f['points_mm'];x=X+f['displacement_mm'];off=int(d['body_offset'][1]);patches=json.loads((src/'patches.json').read_text());nuts=json.loads((base.parent/'bolt_ports.json').read_text());results=[];total=np.zeros_like(x);ports=[]
 for bi,y in enumerate([-9.5,9.5]):
  center=np.array([50.2,y,-88.]);head=[r for r in patches if r['kind']=='conical_head' and (r['point_mm'][1]<0)==(y<0)];nd=np.unique(np.concatenate([r['nodes'] for r in head]));rows=[dict(kind='smooth_cone_vertex',nodes=[int(i)],weights=[1.]) for i in nd]
  nut=nuts[bi];hullobj=ConvexHull(np.array(nut['hull_YZ_mm']));pp=d['points_1_mm'];tris=d['boundary_triangles_1'];tri=tris[np.all(abs(pp[tris,0]-54)<1e-7,axis=1)];count=0
  for ids in tri:
   poly=list(np.eye(3));xyz=pp[ids]
   for normal in hullobj.equations:
    new=[];vv=xyz[:,1:]@normal[:2]+normal[2]
    for a,b in zip(poly,poly[1:]+poly[:1]):
     da=-a@vv;db=-b@vv
     if da>=-1e-12:new.append(a)
     if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
    poly=new
    if not poly:break
   if len(poly)<3:continue
   for a,b in zip(poly[1:-1],poly[2:]):
    weights=np.array([poly[0],a,b]);rest=weights@xyz;area=np.linalg.norm(np.cross(rest[1]-rest[0],rest[2]-rest[0]))/2
    if area<=1e-14:continue
    count+=1
    for w in weights:rows.append(dict(kind='hexnut_corner',nodes=(ids+off).tolist(),weights=w.tolist()))
  assert count==len(nut['patches'])
  # Exact duplicate physical points share a constraint, never average gaps.
  unique={}
  for r in rows:
   key=(r['kind'],tuple(np.round(np.array(r['weights'])@X[r['nodes']],12)))
   unique.setdefault(key,r)
  rows=list(unique.values());points=np.array([np.array(r['weights'])@x[r['nodes']] for r in rows]);isnut=np.array([r['kind']=='hexnut_corner' for r in rows]);args=(points,center,isnut)
  sol=json.loads((ROOT/'validation/integrated'/seed/f'bolt{bi}.json').read_text());q0=np.array(sol['coordinates']);hist=[]
  def energy(q):return K*q[6]**2/2
  def grad(q):return np.r_[np.zeros(6),K*q[6]]
  def cb(q):
   stop();hist.append(dict(iteration=len(hist),energy_Nmm=float(energy(q)),min_gap_mm=float(values(q,*args).min())));dump(out/f'bolt{bi}_iterations.json',hist)
  fit=minimize(energy,q0,jac=grad,method='SLSQP',constraints=[dict(type='ineq',fun=lambda q:values(q,*args),jac=lambda q:jac(q,*args))],callback=cb,options={'maxiter':180,'ftol':1e-14})
  q=fit.x;g=values(q,*args);J=jac(q,*args);active=np.where(g<=1e-9)[0];forces=np.zeros(len(rows));failure=None
  try:forces[active],_=nnls(J[active].T,grad(q),maxiter=10000,atol=1e-13)
  except Exception as er:failure=str(er)
  R=expm(skew(q[3:6]));z=(points-center-q[:3])@R;normals=np.c_[np.ones(len(rows)),z[:,1:]/np.linalg.norm(z[:,1:],axis=1)[:,None]]/np.sqrt(2);normals[isnut]=[-1,0,0];normals=normals@R.T;body=np.zeros_like(x)
  for i,r in enumerate(rows):
   np.add.at(body,np.array(r['nodes']),forces[i]*np.array(r['weights'])[:,None]*normals[i]);r.update(gap_mm=float(g[i]),force_N=float(forces[i]),normal=normals[i].tolist())
  total+=body;station=grad(q)-J.T@forces;bw=np.r_[body.sum(0),np.cross(x-center-q[:3],body).sum(0)];rng=np.random.default_rng(107+bi);dq=rng.normal(size=7);eps=1e-6;der=float(abs((values(q+eps*dq,*args)-values(q-eps*dq,*args))/(2*eps)-J@dq).max());comp=float(abs(forces*g).max())
  checks=dict(smooth_cone_vertices=float(g[~isnut].min())>=-1e-9,all_hex_polygon_corners=float(g[isnut].min())>=-1e-9,nonnegative=float(forces.min())>=-1e-9,complementarity=comp<1e-8,stationarity=float(abs(station).max())<1e-8,body_wrench=float(abs(bw).max())<1e-8,directional_derivative=der<1e-8)
  result=dict(y_mm=y,source=ref(src/'summary.json'),rows=len(rows),cone_vertices=int((~isnut).sum()),hex_unique_corners=int(isnut.sum()),full_hex_triangles=count,coordinates=q.tolist(),rotation=R.tolist(),head_center_mm=(center+q[:3]).tolist(),axial_extension_mm=float(q[6]),axial_force_N=float(K*q[6]),spring_energy_Nmm=float(energy(q)),minimum_cone_gap_mm=float(g[~isnut].min()),minimum_nut_gap_mm=float(g[isnut].min()),stationarity_N_Nmm=station.tolist(),body_wrench_N_Nmm=bw.tolist(),maximum_complementarity_Nmm=comp,derivative_error=der,checks=checks,scipy_success=bool(fit.success),scipy_message=fit.message,iterations=int(fit.nit),pressure_recovery_failure=failure)
  dump(out/f'bolt{bi}.json',result);results.append(result);ports.append(rows)
 np.savez_compressed(out/'field.npz',points_mm=x,surface_bolt_force_N=total,original_affine_bolt_force_N=np.load(src/'field.npz')['original_affine_bolt_force_N'])
 dump(out/'surface_rows.json',ports);dump(out/'summary.json',dict(status='ACTUAL_P1_SMOOTH_CONE_AND_FULL_HEXNUT_CORNER_CONTACT_FROZEN_FRAME_NOT_PRODUCT_RELEASE',task_id=TASK,candidate_reference=ref(CP),source_result=ref(src/'summary.json'),seed_result=ref(ROOT/'validation/integrated'/seed/'summary.json'),producer=ref(out/'producer.py'),bolts=results,all_local_checks=all(all(r['checks'].values()) for r in results),accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,manufacturing_CAD_changed_files=[],limitations=['Frozen actual loaded FrontBack is explicit one-way contrast, not adopted physical fixation.','Exact smooth cone gap at actual surface mesh vertices, all full clipped nut polygon corners. Curved face interior/edge minima and finite sliding support require independent bounds.','Conditional same200GPa bolt core2.386mm length6.8mm; no preload/source allowable certification.','All22 gates and original mesh/time/history/globalenergy/wholeFrame/Rail/rod feedback failures remain.']))
 print(json.dumps(results),flush=True);return 0 if all(all(r['checks'].values()) for r in results) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
