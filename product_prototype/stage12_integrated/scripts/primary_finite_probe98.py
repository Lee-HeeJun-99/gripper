"""Read actual finite hardware contacting face loops, preserve geometric provenance."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_anchor_contact38 import common_faces,surface_moment
from primary_islands92c import stop
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE,TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve,BRepAdaptor_Surface

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';d=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in d['part_references'].values());back=read(REPO/d['part_references']['F0_TERMINAL_BACK']['path']);rows=[]
 for y in [-9.5,9.5]:
  key='F0_TERMINAL_FLUSH_NUT_'+str(y);nut=read(REPO/d['part_references'][key]['path']);faces=common_faces(nut,back,0,54.);assert len(faces)==1;f=faces[0];edges=[];it=TopExp_Explorer(f,TopAbs_EDGE)
  while it.More():
   e=TopoDS.Edge_s(it.Current());a=BRepAdaptor_Curve(e);r=dict(type=str(a.GetType()),bounds=bounds(e));
   if 'Circle' in r['type']:
    c=a.Circle();p=c.Location();r.update(radius_mm=c.Radius(),center_mm=[p.X(),p.Y(),p.Z()])
   edges.append(r);it.Next()
  rows.append(dict(part=key,reference=d['part_references'][key],shared_area_mm2=surface_moment(f)[0],edges=edges))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_NUT_FACE_SOURCE_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),producer=ref(out/'producer.py'),faces=rows,whole_system_release=False));print(json.dumps(rows),flush=True)
if __name__=='__main__':main(sys.argv[1])
