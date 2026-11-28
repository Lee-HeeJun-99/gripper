"""Independent saved-field force/energy, exact surface coverage and finite gap audit.
No producer stiffness, contact matrix, solver or gauge reused.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
from primary_shoulder_elastic73b import clip
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
def disk_triangle_area(vertices,center,radius):
 total=0.
 for first,last in zip(vertices,np.roll(vertices,-1,axis=0)):
  a=first-center;b=last-center;dv=b-a;ts=[0.,1.]
  for root in np.roots([dv@dv,2*dv@a,a@a-radius*radius]):
   if abs(root.imag)<1e-12 and 0<root.real<1:ts.append(float(root.real))
  ts=sorted(ts)
  for lo,hi in zip(ts[:-1],ts[1:]):
   x=a+lo*dv;y=a+hi*dv;mid=(x+y)/2;cross=x[0]*y[1]-x[1]*y[0]
   total+=cross/2 if mid@mid<=radius*radius+1e-12 else radius*radius*np.arctan2(cross,x@y)/2
 return abs(total)

TASK='goal_primary_threadreserve84a_preloaded_transfer_and_motion_envelope85'
def main(tag,*sources):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());part={k:read(REPO/cad['part_references'][k]['path']) for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_RAIL_L','F0_RAIL_R']};patches=[]
 def add(face,normal,owner):
  ar,c,_=surface_moment(face);bb=np.array(bounds(face));axis=int(np.argmax(abs(np.array(normal))));other=[j for j in range(3) if j!=axis];rect=abs(np.prod((bb[3:]-bb[:3])[other])-ar)<1e-7;disk=abs(ar-np.pi*((bb[other[0]+3]-bb[other[0]])/2)**2)<1e-7
  assert rect or disk,('Unrecognized shared face',bb,ar)
  patches.append(dict(area_mm2=float(ar),centroid_mm=c.tolist(),bounds_mm=bb.tolist(),axis=axis,other=other,normal=normal,owner=owner,type='rectangle' if rect else 'disk'))
 for x in [49.,50.5]:
  for face in common_faces(part['F0_TERMINAL_FRONT'],part['F0_TERMINAL_BACK'],0,x):add(face,[-1.,0,0],'F0_TERMINAL_BACK')
 for k,y,ylo,yhi in [('F0_RAIL_L',-10.5,-10.5,-7.3),('F0_RAIL_R',7.3,7.3,10.5)]:
  rail=BRepAlgoAPI_Common(part[k],box(50.2,y,-100,.4,3.2,5)).Shape()
  for ax,plane,normal in [(0,50.3,[-1.,0,0]),(0,50.5,[1.,0,0]),(1,ylo,[0,-1.,0]),(1,yhi,[0,1.,0]),(2,-100,[0,0,-1.]),(2,-95,[0,0,1.])]:
   for face in common_faces(rail,part['F0_TERMINAL_FRONT'],ax,plane):add(face,normal,k)
 dump(out/'actual_shared_patches.json',dict(candidate_reference=ref(cp),patches=patches))
 rows=[]
 for source in sources:
  assert not(ROOT/'runtime/STOP').exists();sp=ROOT/'validation/integrated'/source/'summary.json';s=json.loads(sp.read_text());assert s['candidate_reference']==ref(cp);fp=REPO/s['field']['path'];assert sha(fp)==s['field']['SHA256'];d=np.load(fp);p=d['points_mm'];tet=d['tetra'];u=d['displacement_mm'];F=d['head_force_N'];C=d['contact_force_N'];x=p[tet];M=np.concatenate([np.ones((*x.shape[:2],1)),x],axis=2);vol=abs(np.linalg.det(M))/6;grad=np.linalg.inv(M)[:,1:,:].transpose(0,2,1);du=np.einsum('tai,taj->tij',u[tet],grad);eps=(du+du.swapaxes(-1,-2))/2;E=69000.;nu=.3;mu=E/(2*(1+nu));la=E*nu/((1+nu)*(1-2*nu));sig=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',sig,grad,vol);internal=np.zeros_like(p)
  for j in range(4):np.add.at(internal,tet[:,j],ef[:,j])
  force=float(abs(internal-F-C).max());energy=float(np.sum(np.sum(sig*eps,axis=(1,2))*vol)/2);work=float(np.sum((F+C)*u))/2;balance=np.r_[(F+C).sum(0),np.cross(p-[50.4,0,-97.5],F+C).sum(0)];patchrows=[];tri=d['boundary_triangles'];globalmin=np.inf;witness=None
  for pi,patch in enumerate(patches):
   ax=patch['axis'];ot=patch['other'];bb=np.array(patch['bounds_mm']);normal=np.array(patch['normal']);tt=tri[np.all(abs(p[tri,ax]-bb[ax])<1e-8,axis=1)];best=np.inf;where=None;tested=0;covered=0.
   for nd in tt:
    xyz=p[nd];qs=[]
    if patch['type']=='rectangle':
     poly=list(np.eye(3))
     for aa in ot:
      for limit,sign in [(bb[aa],1),(bb[aa+3],-1)]:poly=clip(poly,xyz,aa,limit,sign)
     if len(poly)<3:continue
     qs=poly
     verts=np.array(poly)@xyz
     for a,b in zip(verts[1:-1],verts[2:]):covered+=np.linalg.norm(np.cross(a-verts[0],b-verts[0]))/2
    else:
     center=np.array(patch['centroid_mm'])[ot];rad=(bb[ot[0]+3]-bb[ot[0]])/2;zz=xyz[:,ot];covered+=disk_triangle_area(zz,center,rad);imat=np.linalg.inv(np.c_[np.ones(3),zz].T)
     for j in range(3):
      if np.linalg.norm(zz[j]-center)<=rad+1e-12:qs.append(np.eye(3)[j])
     for a,b in [(0,1),(1,2),(2,0)]:
      dv=zz[b]-zz[a];rel=zz[a]-center;roots=np.roots([dv@dv,2*dv@rel,rel@rel-rad*rad])
      for root in roots:
       if abs(root.imag)<1e-12 and 0<=root.real<=1:qs.append((1-root.real)*np.eye(3)[a]+root.real*np.eye(3)[b])
     # Exact affine-gap circle extrema, including the curved boundary arcs.
     values=u[nd]@normal;aff=np.linalg.solve(np.c_[np.ones(3),zz],values);vv=aff[1:];norm=np.linalg.norm(vv)
     directions=[vv/norm,-vv/norm] if norm>1e-20 else [np.array([1.,0]),np.array([0.,1.]),np.array([-1.,0]),np.array([0.,-1.])]
     for direction in directions:
      q=imat@np.r_[1.,center+rad*direction]
      if q.min()>=-1e-12:qs.append(q)
    for bary in qs:
     val=float((bary@u[nd])@normal);tested+=1
     if val<best:best=val;where=dict(point_mm=(bary@xyz).tolist(),triangle=nd.tolist(),barycentric=np.array(bary).tolist())
   assert tested>0
   if best<globalmin:globalmin=best;witness=dict(patch=pi,**where)
   patchrows.append(dict(patch=pi,owner=patch['owner'],shape=patch['type'],tested_extrema=tested,minimum_finite_gap_mm=best,witness=where,represented_actual_area_mm2=covered,area_coverage_error_mm2=abs(covered-patch['area_mm2']),CAD_area_mm2=patch['area_mm2']))
  perturb=u.copy();perturb[tet[0,0],0]+=1e-4;dg=np.einsum('tai,taj->tij',perturb[tet],grad);ee=(dg+dg.swapaxes(-1,-2))/2;ss=2*mu*ee+la*np.trace(ee,axis1=1,axis2=2)[:,None,None]*np.eye(3);eef=np.einsum('tij,taj,t->tai',ss,grad,vol);pin=np.zeros_like(p)
  for j in range(4):np.add.at(pin,tet[:,j],eef[:,j])
  negative=float(abs(pin-F-C).max());checks=dict(all_shared_area_coverage=max(q['area_coverage_error_mm2'] for q in patchrows)<1e-7,independent_force=force<1e-8,element_energy=abs(energy-s['energy_Nmm'])<1e-10,external_static_work=abs(energy-work)<1e-10,stress_reproduction=float(abs(sig-d['stress_MPa']).max())<1e-8,all6wrenches=float(abs(balance).max())<1e-8,finite_shared_surface_gap=globalmin>=-1e-9,negative_perturbed_displacement_rejected=negative>1e-8)
  rows.append(dict(source=ref(sp),field=ref(fp),h_mm=s['h_mm'],checks={k:bool(v) for k,v in checks.items()},force_N=force,energy_Nmm=energy,external_work_half_Nmm=work,global_finite_gap_minimum_mm=globalmin,witness=witness,patches=patchrows,negative_perturbed_force_N=negative,negative_drop_allcontact_force_N=float(abs(internal-F).max()),accepted_only_finite_linearized_reference=all(checks.values())))
 dump(out/'audits.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_PRELOAD_INDEPENDENT_FORCE_FINITE_SURFACE_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),patches=ref(out/'actual_shared_patches.json'),audits=ref(out/'audits.json'),rows=len(rows),accepted_finite_linearized_references=sum(q['accepted_only_finite_linearized_reference'] for q in rows),minimum_finite_gap_mm=min(q['global_finite_gap_minimum_mm'] for q in rows),whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Independent savedP1 field reconstruction and exact affinegap extrema on actual shared planar rectangle/disk intersections. Faceted cone/meshgeometry remains a discretization and no spatialcertificate is implied.','Back/Rails explicit rigidcut reference, not full90body preload/host. Actual installed preload, bolt stiffness/head/thread capacity and operating coupling unknown.']))
 print(json.dumps([{k:v for k,v in q.items() if k not in ['patches']} for q in rows]),flush=True);return 0 if all(q['accepted_only_finite_linearized_reference'] for q in rows) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
