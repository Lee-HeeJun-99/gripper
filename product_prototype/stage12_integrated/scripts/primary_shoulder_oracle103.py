"""Actual plane-owned axial shoulder distances, separate from global nearest features.
Retains both earlier incorrect all-feature .05mm oracle failures without changing a gate.
"""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,common
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json';D=json.loads(cp.read_text());front=read(REPO/D['part_references']['F0_TERMINAL_FRONT']['path']);faces=[];it=TopExp_Explorer(front,TopAbs_FACE)
 while it.More():
  f=TopoDS.Face_s(it.Current());a=BRepAdaptor_Surface(f)
  if 'Plane' in str(a.GetType()):
   p=a.Plane();n=p.Axis().Direction();b=bounds(f)
   if abs(abs(n.Y())-1)<1e-12:faces.append((f,(b[1]+b[4])/2))
  it.Next()
 rows=[]
 for k,planes in [('F0_SWIVEL_AXLE',[-5.5]),('F0_SWIVEL_AXLE_NUT',[5.5]),('F0_SWIVEL_SPACER_L',[-3.5]),('F0_SWIVEL_SPACER_R',[3.5]),('F0_SWIVEL_SPACER_OUT',[5,5.5]),('F0_SWIVEL_SLEEVE',[-3.5,3.5])]:
  s=read(REPO/D['part_references'][k]['path']);globalq=BRepExtrema_DistShapeShape(front,s);globalq.Perform();gaps=[]
  for yy in planes:
   ff=[f for f,y in faces if abs(y-yy)<1e-8];assert ff;rr=[]
   for f in ff:
    q=BRepExtrema_DistShapeShape(f,s);q.Perform();assert q.IsDone();pr=GProp_GProps();BRepGProp.SurfaceProperties_s(f,pr);rr.append(dict(face_bounds_mm=bounds(f),face_area_mm2=pr.Mass(),distance_mm=q.Value()))
   gaps.append(dict(actual_Front_plane_Y_mm=yy,nearest_shoulder_distance_mm=min(r['distance_mm'] for r in rr),actual_faces=rr))
  p=globalq.PointOnShape1(1);q=globalq.PointOnShape2(1);rows.append(dict(part_ID=k,STEP=D['part_references'][k],global_nearest_distance_mm=globalq.Value(),global_nearest_Front_mm=[p.X(),p.Y(),p.Z()],global_nearest_hardware_mm=[q.X(),q.Y(),q.Z()],plane_owned_shoulders=gaps,nominal_common_mm3=common(front,s)))
 checks=dict(all_nominal_plane_owned_axial_gaps=all(abs(g['nearest_shoulder_distance_mm']-.05)<1e-8 for r in rows for g in r['plane_owned_shoulders']),all_global_gaps_positive=all(r['global_nearest_distance_mm']>0 for r in rows),nominal_no_penetrations=all(r['nominal_common_mm3']<=1e-8 for r in rows))
 dump(out/'summary.json',dict(status='ACTUAL_P1_PLANE_OWNED_AXIAL_SHOULDERS_NOT_GLOBAL_NEAREST_CLEARANCE_NOT_RELEASE',task_id=D['task_id'],candidate_reference=ref(cp),producer=ref(out/'producer.py'),shoulder_measurements=rows,checks={k:bool(v) for k,v in checks.items()},preserved_failed_oracles=[ref(ROOT/'validation/integrated'/t/'summary.json') for t in ['primaryP1_endfloataudit103a','primaryP1_endfloataudit103b']],correction='Earlier audit measured global minimum to all Front surfaces, even after clipping head. Nominal .05mm applies to specific axial bearing planes, not the unrelated nearest side edge. All original system/Boolean criteria unchanged; actual2.35384e-2mm smaller sidefeature clearance retained explicitly.',newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Nominal specificface clearance only. This does not provide machining tolerances, retainedpreload, tilted loaded axialsettling or retention/contact strength. All22 gates remain.']))
 print(json.dumps(dict(checks=checks,gaps=[(r['part_ID'],r['global_nearest_distance_mm'],[g['nearest_shoulder_distance_mm'] for g in r['plane_owned_shoulders']]) for r in rows])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
