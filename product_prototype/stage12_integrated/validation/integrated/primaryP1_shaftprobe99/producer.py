"""Actual P1 axial bearing surfaces, preserved read-only CAD receipt."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface

def main(tag):
 stop();o=ROOT/'validation/integrated'/tag;o.mkdir();shutil.copyfile(__file__,o/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';d=json.loads(cp.read_text());rows=[]
 for k,r in d['part_references'].items():
  if not (k.startswith('F0_SWIVEL') or k=='F0_TERMINAL_FRONT'):continue
  assert ref(REPO/r['path'])==r;s=read(REPO/r['path']);faces=[];it=TopExp_Explorer(s,TopAbs_FACE)
  while it.More():
   f=TopoDS.Face_s(it.Current());a=BRepAdaptor_Surface(f)
   if 'Cylinder' in str(a.GetType()):
    c=a.Cylinder();p=c.Location();v=c.Axis().Direction();faces.append(dict(radius_mm=c.Radius(),location_mm=[p.X(),p.Y(),p.Z()],axis=[v.X(),v.Y(),v.Z()],bounds_mm=bounds(f)))
   it.Next()
  rows.append(dict(part=k,reference=r,bounds_mm=bounds(s),cylinders=faces))
 dump(o/'summary.json',dict(status='ACTUAL_P1_AXIAL_BEARING_SURFACE_RECEIPT_NOT_RELEASE',candidate_reference=ref(cp),producer=ref(o/'producer.py'),parts=rows,whole_system_release=False));print(json.dumps(rows))
if __name__=='__main__':main(sys.argv[1])
