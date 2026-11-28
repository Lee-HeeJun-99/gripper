"""Read actual current P1 contact carrier surfaces; no inferred coincident ties."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from primary_islands92c import stop

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';d=json.loads(cp.read_text());keys=['F0_SWIVEL_AXLE','F0_TERMINAL_FLUSH_BOLT_-9.5','F0_TERMINAL_FLUSH_BOLT_9.5','F0_SKIN'];rows=[]
 for key in keys:
  r=d['part_references'][key];assert ref(REPO/r['path'])==r;s=read(REPO/r['path']);faces=[];it=TopExp_Explorer(s,TopAbs_FACE)
  while it.More():
   f=TopoDS.Face_s(it.Current());a=BRepAdaptor_Surface(f);q=dict(type=str(a.GetType()),bounds=bounds(f))
   if 'Cylinder' in q['type']:
    c=a.Cylinder();p=c.Location();v=c.Axis().Direction();q.update(radius_mm=c.Radius(),axis_location_mm=[p.X(),p.Y(),p.Z()],axis_direction=[v.X(),v.Y(),v.Z()])
   if 'Cone' in q['type']:
    c=a.Cone();p=c.Location();v=c.Axis().Direction();q.update(reference_radius_mm=c.RefRadius(),semiangle_rad=c.SemiAngle(),axis_location_mm=[p.X(),p.Y(),p.Z()],axis_direction=[v.X(),v.Y(),v.Z()])
   faces.append(q);it.Next()
  rows.append(dict(part=key,reference=r,bounds=bounds(s),faces=faces))
 dump(out/'summary.json',dict(status='ACTUAL_P1_CARRIER_SURFACES_NOT_RELEASE',candidate_reference=ref(cp),producer=ref(out/'producer.py'),parts=rows,whole_system_release=False));print(json.dumps(rows),flush=True)
if __name__=='__main__':main(sys.argv[1])
