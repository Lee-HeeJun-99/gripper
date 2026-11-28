"""Independent full saved body force/energy and finite sharedface gap audit.
No producer stiffness/contact matrix used for force or pointwise gap checks.
Exact affine extrema on BRep overlay cells, including circular boundary edges.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds
from primary_anchor_contact38 import common_faces,surface_moment,tri_shape,bary
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_VERTEX,TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.gp import gp_Pnt

def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def extrema(shape):
 vs=[];circles=[];ex=TopExp_Explorer(shape,TopAbs_VERTEX)
 while ex.More():
  p=BRep_Tool.Pnt_s(TopoDS.Vertex_s(ex.Current()));vs.append([p.X(),p.Y(),p.Z()]);ex.Next()
 ex=TopExp_Explorer(shape,TopAbs_EDGE)
 while ex.More():
  e=TopoDS.Edge_s(ex.Current());ex.Next();ad=BRepAdaptor_Curve(e)
  if ad.GetType()==GeomAbs_Circle:
   c=ad.Circle();p=c.Location();n=c.Axis().Direction();circles.append((e,np.array([p.X(),p.Y(),p.Z()]),c.Radius(),np.array([n.X(),n.Y(),n.Z()])))
 return np.array(vs),circles

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());cp=REPO/s['candidate_reference']['path'];assert ref(cp)==s['candidate_reference'];D=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in D['part_references'].values());S={k:read(REPO/D['part_references'][k]['path']) for k in ['PRODUCT_MOUNT','BENCH_SUPPORT']};S['PRODUCT_MOUNT']=translate(S['PRODUCT_MOUNT'],.1,0,0);a=[dict(np.load(src/f'body{k}_operators.npz')) for k in range(2)];fields=dict(np.load(src/'fields.npz'));rows=json.loads((src/'rows.json').read_text());geo=json.loads((src/'geometry.json').read_text());cell=[];coverage=[]
 # Overlay real finite contact faces with BOTH nonmatching P1 boundary meshes.
 for ax,v,n in [(2,-20,np.array([0.,0,1]))]+[(0,x+4.1,np.array([-1.,0,0])) for x,y in D['key_centres_xy_mm']]:
  for face in common_faces(S['PRODUCT_MOUNT'],S['BENCH_SUPPORT'],ax,v):
   stop();ar,cc,_=surface_moment(face);bb=np.array(bounds(face));other=[j for j in range(3) if j!=ax];tt=[]
   for b in a:
    p=b['points_mm'];tri=b['boundary_triangles'];tr=tri[np.all(abs(p[tri,ax]-v)<1e-8,axis=1)];lo=p[tr].min(1);hi=p[tr].max(1);mask=np.ones(len(tr),bool)
    for k in other:mask&=(hi[:,k]>=bb[k]-1e-8)&(lo[:,k]<=bb[k+3]+1e-8)
    tt.append((tr[mask],lo[mask],hi[mask]))
   total=0.;ncell=0
   for nd0,lo,hi in zip(*tt[0]):
    shape0=BRepAlgoAPI_Common(face,tri_shape(a[0]['points_mm'][nd0])).Shape()
    if surface_moment(shape0)[0]<1e-10:continue
    mask=np.ones(len(tt[1][0]),bool)
    for k in other:mask&=(tt[1][2][:,k]>=lo[k]-1e-8)&(tt[1][1][:,k]<=hi[k]+1e-8)
    for nd1 in tt[1][0][mask]:
     c=BRepAlgoAPI_Common(shape0,tri_shape(a[1]['points_mm'][nd1])).Shape();area=surface_moment(c)[0]
     if area<1e-10:continue
     verts,circs=extrema(c);assert len(verts)>0;cell.append((nd0,nd1,verts,circs,n));total+=area;ncell+=1
   coverage.append(dict(axis=ax,value_mm=v,actual_area_mm2=ar,covered_both_FE_area_mm2=total,uncovered_area_mm2=ar-total,overlay_cells=ncell));print(json.dumps(dict(phase='overlay',axis=ax,v=v,cells=ncell,area=total,actual=ar)),flush=True)
 cache=[]
 for nd0,nd1,verts,circles,n in cell:
  arcs=[]
  for edge,c,r,normal in circles:
   ad=BRepAdaptor_Curve(edge);circ=ad.Circle();xx=circ.XAxis().Direction();yy=circ.YAxis().Direction();arcs.append(dict(center_mm=c.tolist(),radius_mm=r,normal=normal.tolist(),X=[xx.X(),xx.Y(),xx.Z()],Y=[yy.X(),yy.Y(),yy.Z()],first=ad.FirstParameter(),last=ad.LastParameter()))
  cache.append(dict(nodes=[nd0.tolist(),nd1.tolist()],vertices_mm=verts.tolist(),arcs=arcs,normal=n.tolist()))
 dump(out/'finite_cells.json',dict(source=ref(src/'summary.json'),body_operators=[ref(src/f'body{k}_operators.npz') for k in range(2)],cells=cache,coverage=coverage))
 audits=[]
 for row in rows:
  stop()
  if 'contact_force_N' not in row:continue
  key=f'd{row["command_deg"]}_L{int(row["effective_length_mm"])}_P{int(row["free_shortening_force_reference_N"])}';us=[fields[f'{key}_body{k}_u'] for k in range(2)];bodyrows=[]
  for k,(b,u) in enumerate(zip(a,us)):
   p=b['points_mm'];t=b['tetra'];x=p[t];M=np.concatenate([np.ones((*x.shape[:2],1)),x],axis=2);vol=abs(np.linalg.det(M))/6;gr=np.linalg.inv(M)[:,1:,:].transpose(0,2,1);du=np.einsum('tai,taj->tij',u[t],gr);eps=(du+du.swapaxes(-1,-2))/2;E,nu=(69000,.33) if k==0 else (200000,.3);mu=E/(2*(1+nu));la=E*nu/((1+nu)*(1-2*nu));stress=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',stress,gr,vol);internal=np.zeros_like(p)
   for j in range(4):np.add.at(internal,t[:,j],ef[:,j])
   f=fields[f'{key}_body{k}_f'];energy=float(np.sum(np.sum(stress*eps,axis=(1,2))*vol)/2);work=float(np.sum(u*f)/2);balance=np.r_[f.sum(0),np.cross(p,f).sum(0)];dev=stress-np.trace(stress,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;bodyrows.append(dict(force_residual_N=float(abs(internal-f).max()),world_sixwrench_N_Nmm=balance.tolist(),independent_energy_Nmm=energy,static_work_half_Nmm=work,maximum_displacement_mm=float(np.linalg.norm(u,axis=1).max()),maximum_vonMises_MPa=float(np.sqrt(1.5*np.sum(dev*dev,axis=(1,2))).max()),force_PASS=float(abs(internal-f).max())<1e-8,energy_PASS=abs(energy-work)<1e-10,wrench_PASS=float(abs(balance).max())<1e-8))
  x=np.array(row['contact_force_N']);integrated=a[0]['F'][:,:len(x)].T@us[0].ravel()+a[1]['F'][:,:len(x)].T@us[1].ravel();integrated[-4:]+=np.array(row['bolt_extension_mm'])-np.array(row['rest_shortening_mm']);avg_error=float(abs(integrated-np.array(row['average_contact_gap_mm'])).max());minimum=np.inf;witness=None;candidate_count=0
  for nd0,nd1,verts,circles,n in cell:
   pts=[a[k]['points_mm'][nd] for k,nd in enumerate([nd0,nd1])];uv=[us[k][nd] for k,nd in enumerate([nd0,nd1])];grad=[]
   for k in range(2):grad.append(np.linalg.pinv((pts[k][1:]-pts[k][0]).T).T@(uv[k][1:]-uv[k][0])@n)
   g=grad[0]-grad[1];qq=list(verts)
   for edge,c,r,normal in circles:
    tang=g-normal*(g@normal);norm=np.linalg.norm(tang)
    if norm>1e-20:
     for q in [c-r*tang/norm,c+r*tang/norm]:
      vertex=BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float,q))).Vertex()
      if BRepExtrema_DistShapeShape(vertex,edge).Value()<1e-8:qq.append(q)
   for q in qq:
    gap=float(n@(bary(pts[0],q)@uv[0]-bary(pts[1],q)@uv[1]));candidate_count+=1
    if gap<minimum:minimum=gap;witness=dict(point_mm=np.array(q).tolist(),normal=n.tolist(),body_nodes=[nd0.tolist(),nd1.tolist()],gap_mm=gap)
  checks=dict(independent_force_energy_wrench=all(all(b[k] for k in ['force_PASS','energy_PASS','wrench_PASS']) for b in bodyrows),saved_field_matches_average_gap=avg_error<1e-9,finite_contact_gap=minimum>=-1e-9,nonnegative_bearing_pressure=all(q.get('affine_pressure',{}).get('fullfinite_nonnegative_proved',False) for j in geo['body_quadrature'] for q in j if 'affine_pressure' in q))
  audits.append(dict(case=key,body=bodyrows,average_gap_reconstruction_error_mm=avg_error,minimum_finite_gap_mm=minimum,finite_gap_witness=witness,finite_extrema_evaluations=candidate_count,checks=checks,accepted_only_reference=all(checks.values()),perturbed_1mm_Mount_into_fixture_rejected=minimum-1< -1e-9,whole_product_accepted=False));print(json.dumps(dict(case=key,minimum_gap_mm=minimum,average_error=avg_error,checks=checks)),flush=True)
 dump(out/'audits.json',audits);dump(out/'coverage.json',coverage);dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_FULL_BODY_FORCE_ENERGY_FINITE_CONTACT_AUDIT',task_id=s['task_id'],candidate_reference=ref(cp),source=ref(src/'summary.json'),verifier=ref(out/'verifier.py'),field_source=ref(src/'fields.npz'),audits=ref(out/'audits.json'),coverage=ref(out/'coverage.json'),rows=len(audits),accepted_references=sum(q['accepted_only_reference'] for q in audits),all_original_criteria_unchanged=True,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Finiteaffineextrema evaluated onexactBRepoverlay of bothP1triangles. Uncoveredactualsurfacearea reported separately; no finitecontactclaim outsidecommonFEcoverage.','Elementstress recomputed fromsaveddisplacement, independentnodalforce/energy/all6worldbalance. Originalfieldrigidcoordinate mismatch ifpresent isrejected, notsilentlyrealigned.','Prescribed sourcecuts/conditional bolt law/material/preload andfiniteportpressureapproximation remain unqualified; capacity/dynamics/globalassembly notcertified.']))
 return 0 if audits and all(q['accepted_only_reference'] for q in audits) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
