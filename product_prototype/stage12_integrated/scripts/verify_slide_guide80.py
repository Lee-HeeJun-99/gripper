"""Independent actual distal planar-slot / retained Rail grip geometric audit."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,common,volume,bounds,solid_count
from primary_motor_bearing_wrenches import faces
from primary_anchor_contact38 import surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag,candidate):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py')
 cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());old=json.loads((REPO/d['parent']['path']).read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values())
 name='F0_TERMINAL_FRONT';new=read(REPO/d['part_references'][name]['path']);ancestor=read(REPO/old['part_references'][name]['path']);added=volume(cut(new,ancestor));removed=volume(cut(ancestor,new));rows=[]
 # Full lower Rail-capture domain unchanged; this is physical retention geometry,
 # not a force/preload/stiffness rating. Compare exact symmetric differences.
 for label,tool in [('lower5mmRailcapture',box(39,-14,-101,17,28,6)),('swivel_support',box(39,-6,-94,8,12,5)),('left_M3seat',box(39,-13.5,-91,18,6.2,7)),('right_M3seat',box(39,7.3,-91,18,6.2,7)),('guard_and_6mm2_roots',box(27,-6,-105,14,12,15))]:
  a=common(cut(ancestor,new),tool);b=common(cut(new,ancestor),tool);rows.append(dict(feature=label,removed_mm3=a,added_mm3=b,unchanged=a<1e-8 and b<1e-8))
 ff=[]
 for f in faces(new,0,49):
  area,c,cov=surface_moment(f);bb=bounds(f)
  if bb[2]<-90 and bb[5]>-95:ff.append(dict(area_mm2=float(area),centroid_mm=c.tolist(),bounds_mm=bb))
 checks=dict(valid_single=bool(BRepCheck_Analyzer(new).IsValid() and solid_count(new)==1),real_material_removed=removed>1e-8,no_unspecified_added_material=abs(added)<1e-8,lower_Rail_capture_unchanged=rows[0]['unchanged'],swivel_fasteners_guard_unchanged=all(r['unchanged'] for r in rows[1:]),actual_planar_guide_face=bool(ff),unchanged89STEP=sum(d['part_references'][k]==r for k,r in old['part_references'].items())==89)
 dump(out/'summary.json',dict(status='ACTUAL_OPEN_PLANAR_GUIDE_RETAINED_CAPTURE_LOCAL_CHECK' if all(checks.values()) else 'ACTUAL_SLIDE_GUIDE_RETENTION_FAIL',candidate_reference=ref(cp),parent_reference=d['parent'],verifier=ref(out/'verifier.py'),checks=checks,material_removed_mm3=removed,material_added_mm3=added,protected_geometric_features=rows,actual_X49_planar_faces=ff,PET_rest_tip_Z_mm=-93.2,lower_Rail_capture_Z_mm=-95,rest_PET_to_lower_capture_mm=1.8,mechanism='Existing X49 planar upper relief extended to Z-95 to remove curved funnel seam, leaving lower5mm Rail capture, actual guard roots, swivel and two M3 seats unchanged. Sliding travel remains load-dependent, no axial PET tie.',physical_mass_kg=None,physical_slide_friction=None,qualified_retention_capacity_N=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['No endmill corner/tolerance/source material minimum/process or preload certificate.','1.8mm is rest geometric distance to Rail capture, not an admissible loaded stroke. Actual deformed BRep/contact and material-relative tip travel must reject failed states.','Unchanged lower Rail grip geometry does not certify grip force or stiffness. PET may slide/retract and must remain guided without ejection; no hidden axial constraint.']))
 print(json.dumps(dict(checks=checks,protected=rows,removed=removed,added=added)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
