"""Actual material Back clearance plus moving nut's OWN bore, independently.
Fixed material clipping maps through each P1 triangle; moving owner clipping
then differentiates current projected area and gap. No frozen nut patch.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_moving_nut98d import clip,integral,planes as oldplanes
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from primary_anchor_contact38 import faces
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
PREPARED=None

def circles(shape):
 out=[]
 for face in faces(shape,0,54.):
  it=TopExp_Explorer(face,TopAbs_EDGE)
  while it.More():
   a=BRepAdaptor_Curve(TopoDS.Edge_s(it.Current()))
   if 'Circle' in str(a.GetType()):
    c=a.Circle();p=c.Location();q=dict(radius_mm=c.Radius(),center_YZ_mm=[p.Y(),p.Z()]);
    if q not in out:out.append(q)
   it.Next()
 return out

def circleplanes(center,r,n,mode):
 angle=(np.arange(n)+.5)*2*np.pi/n;norm=np.c_[np.cos(angle),np.sin(angle)];apothem=r*(np.cos(np.pi/n) if mode=='inscribed' else 1.);return [(a,-a@center-apothem) for a in norm]

def subtract(poly,eq):
 result=[];remaining=poly
 for a,b in eq:
  if not remaining:break
  dd=[q[0][1:]@a+b for q in remaining]
  if max(dd)<=0:continue
  if min(dd)>=0:result.append(remaining);return result
  outside=clip(remaining,[(-a,-b)])
  if len(outside)>=3:result.append(outside)
  remaining=clip(remaining,[(a,b)])
 return result

def prepare(X,tri,holes,n=256,mode='circumscribed'):
 parts=[]
 for ids in tri:
  pts=X[ids];polygons=[[(pts[j],np.eye(9)[3*j:3*j+3]) for j in range(3)]]
  for hole in holes:
   center=np.array(hole['center_YZ_mm']);r=hole['radius_mm'];lo=pts[:,1:].min(0);hi=pts[:,1:].max(0)
   if np.linalg.norm(np.maximum(np.maximum(lo-center,center-hi),0))>=r:continue
   eq=circleplanes(center,r,n,mode);polygons=[p for old in polygons for p in subtract(old,eq)]
  for poly in polygons:
   if integral(poly)[2]<=1e-14:continue
   xyz=np.array([a[0] for a in poly]);A=np.vstack([pts[:,1:].T,np.ones(3)]);bary=np.linalg.solve(A,np.vstack([xyz[:,1:].T,np.ones(len(xyz))])).T
   for j in range(1,len(bary)-1):parts.append((ids,np.array([bary[0],bary[j],bary[j+1]])))
 return parts

def evaluate(x,tri,outer,hole,gradient=True):
 assert PREPARED is not None
 total=area=0.;g=np.zeros_like(x);ag=np.zeros_like(x);active=0
 for ids,bary in PREPARED:
  pp=bary@x[ids]
  if any(np.min(pp[:,1:]@a+b)>1e-10 for a,b in outer):continue
  jets=[(pp[j],np.kron(bary[j][None,:],np.eye(3))) for j in range(3)];poly=clip(jets,outer);v,d,A,ad=integral(poly)
  if A<=1e-14:continue
  hv,hd,ha,had=integral(clip(poly,hole));v-=hv;d-=hd;A-=ha;ad-=had;total+=v;area+=A
  if A>1e-12:active+=1
  np.add.at(g,ids,d.reshape(3,3));np.add.at(ag,ids,ad.reshape(3,3))
 return total,g,area,ag,active

def planes(hull,y,n,mode):
 outer,_=oldplanes(hull,y,n,mode);return outer,circleplanes(np.array([y,-88]),1.5,n,mode)

def main(tag,source):
 global PREPARED
 import primary_moving_nut98d as engine
 src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());D=json.loads((REPO/d['candidate_reference']['path']).read_text());materialholes=circles(read(REPO/D['part_references']['F0_TERMINAL_BACK']['path']));nutcircles=[circles(read(REPO/D['part_references']['F0_TERMINAL_FLUSH_NUT_'+str(y)]['path'])) for y in [-9.5,9.5]];assert len(materialholes)==2 and all(abs(q['radius_mm']-1.7)<1e-9 for q in materialholes);assert all(len(cs)==1 and abs(cs[0]['radius_mm']-1.5)<1e-9 for cs in nutcircles)
 f=np.load(REPO/d['field']['path']);X=f['points_1_mm'];tri=f['boundary_triangles_1'];tri=tri[np.all(abs(X[tri,0]-54)<1e-7,axis=1)];PREPARED=prepare(X,tri,materialholes);engine.evaluate=evaluate;engine.planes=planes
 # engine preserves immutable source/field/finite variation test harness. Its
 # per-call bracket compares OWNER1.5circle; material1.7circle is fixed256.
 code=engine.main.__code__;result=engine.main(tag,source);out=ROOT/'validation/integrated'/tag
 p=out/'summary.json';s=json.loads(p.read_text());s.update(status='ACTUAL_P1_FIXED_MATERIAL_BACK_CLEARANCE_AND_MOVING_ACTUAL_NUT_BORE_NOT_EQUILIBRIUM',producer=ref(__file_path()),reused_harness=ref(ROOT/'scripts/primary_moving_nut98d.py'),material_clearance_circles=materialholes,actual_nut_bore_circles=nutcircles,material_polygon_sides=256,material_subtriangles=len(PREPARED),material_domain_fixed_in_reference=True,actual_owner_bore_radius_mm=1.5,earlier_shared_face_circle_not_owner_bore=True)
 s['limitations'].append('Earlier98d used sharedface1.7circle as nut bore; excluded for movingdomain applicability. ActualBack1.7 and nut1.5 are now separate. Reference256materialcircle approximation remains; independent exactSTEP movingoverlap audit required.');s['checks']['domain_256_brackets_exact']=False;s['checks']['reference_material_circle_bracket_not_asserted']=True
 # This harness bracket is not valid after fixing material polygon: retain
 # every numerical result but explicitly reject that inherited bracket label.
 dump(p,s);shutil.copyfile(__file__,out/'material_domain_producer.py');return result

def __file_path():return ROOT/'scripts/primary_material_nut98.py'
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
