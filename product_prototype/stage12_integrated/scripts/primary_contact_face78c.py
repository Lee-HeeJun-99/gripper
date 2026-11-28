"""Actual P1 external Terminal face inventory for a finite contact load port."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_anchor_contact38 import surface_moment
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane

def main(tag):
 assert not(ROOT/'runtime/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_standard77a/definition.json';d=json.loads(cp.read_text());rows=[]
 for part in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']:
  source=d['part_references'][part];assert sha(REPO/source['path'])==source['SHA256'];s=read(REPO/source['path']);ex=TopExp_Explorer(s,TopAbs_FACE)
  while ex.More():
   f=TopoDS.Face_s(ex.Current());surf=BRepAdaptor_Surface(f)
   if surf.GetType()==GeomAbs_Plane:
    ar,c,cov=surface_moment(f);di=surf.Plane().Axis().Direction();normal=np.array([di.X(),di.Y(),di.Z()])*(-1 if f.Orientation()==TopAbs_REVERSED else 1)
    if normal[0]<-.999:
     rows.append(dict(part=part,STEP=source,area_mm2=float(ar),centroid_mm=c.tolist(),outward_normal=normal.tolist(),bounds_mm=bounds(f)))
   ex.Next()
 dump(out/'face_inventory.json',dict(rows=rows))
 selected=[q for q in rows if abs(q['centroid_mm'][0]-40)<1e-7];assert len(selected)==2
 area=sum(q['area_mm2'] for q in selected);center=sum(np.array(q['centroid_mm'])*q['area_mm2'] for q in selected)/area
 assert abs(center[1])<1e-12
 q=dict(part='F0_TERMINAL_FRONT',STEP=selected[0]['STEP'],area_mm2=area,centroid_mm=center.tolist(),outward_normal=[-1,0,0],finite_patches=selected)
 q['Rail_tip_relative_XZ_m']=[(center[0]-50.4)*.001,(center[2]+84)*.001]
 dump(out/'summary.json',dict(status='ACTUAL_TERMINAL_EXTERNAL_FACE_PORT_IDENTIFIED_NOT_CONTACT_CERTIFICATE',candidate_reference=ref(cp),producer=ref(out/'producer.py'),all_negativeX_planar_faces=rows,selected_face=q,actual_normal_pressure=None,physical_friction=None,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Nominalwholefacearea/centroidisnotactualobjectcontactarea or pressure.','WorldXloadrequiresseparatecurrentnormal/frictiondecomposition asface rotates;notassumedpure normal throughstroke.','No sourcefrictionbound,objectsurfacecontactequilibrium ormanufacturingqualification.']))
 print(json.dumps(q))
if __name__=='__main__':main(sys.argv[1])
