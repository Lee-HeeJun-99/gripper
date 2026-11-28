"""Bounded actual bar/ear R.4 automatic-blend attempt; reject failed geometry."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,export,canonical,volume,solid_count,common,box
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopExp import TopExp
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_crossbar96d/definition.json';D=json.loads(cp.read_text());part=REPO/D['part_references']['F0_TERMINAL_FRONT']['path'];assert ref(part)==D['part_references']['F0_TERMINAL_FRONT'];S=read(part);mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(S,TopAbs_EDGE,mp);f=BRepFilletAPI_MakeFillet(S);edges=[]
 for i in range(1,mp.Extent()+1):
  e=TopoDS.Edge_s(mp.FindKey(i));a=BRepAdaptor_Curve(e);b=bounds(e)
  if a.GetType()==GeomAbs_Circle and abs(a.Circle().Radius()-.5)<1e-8 and abs(abs(b[1])-5.7)<1e-8 and abs(b[4]-b[1])<1e-8 and a.LastParameter()-a.FirstParameter()>4.:f.Add(.4,e);edges.append(dict(index=i,bounds_mm=b,span_rad=a.LastParameter()-a.FirstParameter(),blend_radius_mm=.4))
 assert len(edges)==2;f.Build();done=f.IsDone();checks=dict(fillet_builder_done=done);files=[];details={}
 if done:
  shape=f.Shape();before=volume(shape);export(canonical(shape),out/'REJECTABLE_FRONT');new=read(out/'REJECTABLE_FRONT.step');band=box(48.5,-7.3,-84.5,.5,14.6,.5);ov=volume(S);nv=volume(new);oldband=common(S,band);newband=common(new,band);overlap=common(S,new);bb=bounds(new);checks.update(valid_single=bool(BRepCheck_Analyzer(new).IsValid() and solid_count(new)==1),STEP_volume_roundtrip=abs(before-nv)/max(abs(before),1e-30)<1e-6,positive_added_blend_material=nv>ov+1e-8,old_actual_front_subset=abs(overlap-ov)<1e-7,unchanged_actual_upper_PET_band=abs(oldband-newband)<1e-7,no_unplanned_top_protrusion=bb[5]<=-84+1e-7);details=dict(old_volume_mm3=ov,built_volume_mm3=before,reimported_volume_mm3=nv,Boolean_common_old_new_mm3=overlap,old_upper_PET_band_mm3=oldband,new_upper_PET_band_mm3=newband,new_bounds_mm=bb);files=[ref(out/('REJECTABLE_FRONT'+e)) for e in ['.step','.stl']]
 dump(out/'summary.json',dict(status='ACTUAL_P1_BAR_EAR_AUTOMATIC_R04_BLEND_REJECTED' if not all(checks.values()) else 'ACTUAL_P1_BAR_EAR_AUTOMATIC_R04_BLEND_GEOMETRY_ONLY_NOT_ADOPTED',task_id=D['task_id'],candidate_reference=ref(cp),producer=ref(out/'producer.py'),source_part=ref(part),attempted_edges=edges,actual_attempt_files=files,checks=checks,geometry=details,adopted=False,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Attempted actual two bar/ear joins, not a coupon. Automaticfillet completion/BRepvalidity alone never sufficient; roundtrip/volume/contactband/actualassembly gates remain.','Booleancommon returning0 here is a failed geometryaudit, not certified complete physical disjointness. No part replacement, oldCAD remains primary.','If rejected, use explicit constructive source-tool-compatible earblend/clearance with independently preserved PET support surface and all actual capture/fastener paths; do not repeat blind automaticfillet.']))
 print(json.dumps(dict(checks=checks,geometry=details,adopted=False)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
