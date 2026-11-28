"""All nominal planar common Front/Back seats, actual BRep not envelope."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_anchor_contact38 import surface_moment
from primary_motor_bearing_wrenches import faces
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());a,b=[read(REPO/cad['part_references'][k]['path']) for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']];rows=[];planar_faces=[];it=TopExp_Explorer(a,TopAbs_FACE)
 while it.More():
  f=TopoDS.Face_s(it.Current());it.Next();ad=BRepAdaptor_Surface(f)
  if ad.GetType()!=GeomAbs_Plane:continue
  normal=ad.Plane().Axis().Direction();normal=np.array([normal.X(),normal.Y(),normal.Z()]);normal*=(-1 if f.Orientation()==TopAbs_REVERSED else 1);axis=int(abs(normal).argmax());bb=bounds(f)
  if max(abs(np.delete(normal,axis)))>1e-8:continue
  ar,c,cov=surface_moment(f);planar_faces.append(dict(owner="Front",axis=axis,bounds=bb,area=float(ar),centroid=c.tolist(),outward=normal.tolist()))
  value=(bb[axis]+bb[axis+3])/2
  for g in faces(b,axis,value):
   common=BRepAlgoAPI_Common(f,g).Shape();area,c,cov=surface_moment(common)
   if area>1e-8:rows.append(dict(axis=axis,plane_mm=float(value),normal_on_Back=normal.tolist(),area_mm2=float(area),centroid_mm=c.tolist(),bounds_mm=bounds(common)))
 dump(out/'summary.json',dict(status='ACTUAL_ALL_PLANAR_SPLIT_TERMINAL_SEATS',candidate_reference=ref(cp),producer=ref(out/'producer.py'),rows=rows,Front_planar_faces=planar_faces,total_area_mm2=sum(q['area_mm2'] for q in rows),whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Actual shared planar surfaces only; no curvedseat/thread/pressure/preload or tolerance qualification.','Outward Front normals define compressive force on Back; nominal geometry alone is not active-contact certification.']))
 print(json.dumps(planar_faces),flush=True);return 0
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
