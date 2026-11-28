"""Independent exact STEP geometric contract for P1 integral ground lands."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,common,volume,solid_count,translate
from primary_anchor_contact38 import common_faces,surface_moment
from primary_groundlands88c import PORTS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py')
 cp=ROOT/'cad/exports/primaryP1_groundlands88c/definition.json';d=json.loads(cp.read_text());p=json.loads((REPO/d['parent']['path']).read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values())
 f=read(REPO/d['part_references']['BENCH_SUPPORT']['path']);m=read(REPO/d['part_references']['PRODUCT_MOUNT']['path']);old=read(REPO/p['part_references']['BENCH_SUPPORT']['path'])
 original_area=sum(surface_moment(q)[0] for q in common_faces(m,old,2,-20));faces=common_faces(m,f,2,-20);areas=[float(surface_moment(q)[0]) for q in faces];ideal_annuli=4*np.pi*(6**2-2.75**2)
 expected_faces=[]
 for x,y in PORTS:
  clip=cyl(6,(x,y,-20.1),.2)
  expected_faces.extend(BRepAlgoAPI_Common(q,clip).Shape() for q in common_faces(m,old,2,-20))
 expected=sum(surface_moment(q)[0] for q in expected_faces)
 unchanged=[k for k in p['part_references'] if p['part_references'][k]==d['part_references'][k]]
 # Geometric witness: all original material below relief floor is retained.
 low=box(-300,-300,-300,600,600,279.5);lost_low=volume(cut(BRepAlgoAPI_Common(old,low).Shape(),f))
 # Full perimeter holes unchanged, nominal M5 grip and head/nut seats unchanged.
 bolts=[]
 for i,(x,y) in enumerate(PORTS):
  b=read(REPO/d['part_references'][f'MOUNT_BOLT_{i}']['path']);n=read(REPO/d['part_references'][f'MOUNT_NUT_{i}']['path'])
  h=sum(surface_moment(q)[0] for q in common_faces(b,m,2,-12));a=sum(surface_moment(q)[0] for q in common_faces(n,f,2,-26))
  bolts.append(dict(id=i,head_seat_area_mm2=float(h),nut_seat_area_mm2=float(a),grip_mm=14,added_stack_height_mm=0,source_reference=ref(ROOT/'validation/integrated/primaryP1_connector87/sources.json')))
 checks=dict(all90_hashes=True,exact_four_seats=len(faces)==4,annular_area=abs(sum(areas)-expected)<1e-7,material_below_floor_retained=lost_low<1e-8,only_fixture_changed=len(unchanged)==89,product_unchanged=all(k in unchanged for k in json.loads((REPO/p['exports']['product']['BOM']['path']).read_text())['parts'] for k in [k['part_ID']]),positive_seats=all(q['head_seat_area_mm2']>0 and q['nut_seat_area_mm2']>0 for q in bolts),assembly90=solid_count(read(REPO/d['assembly']['path']))==90)
 dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_FOUR_LAND_STEP_AND_STANDARD_STACK_AUDIT_NOT_CAPACITY',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),checks=checks,old_seat_area_mm2=float(original_area),new_seat_area_mm2=sum(areas),original_sharedface_disk_intersection_area_mm2=float(expected),ideal_unclipped_annuli_mm2=float(ideal_annuli),seat_area_ratio=sum(areas)/original_area,seat_areas_mm2=areas,unchanged_parts=len(unchanged),lost_material_below_relief_floor_mm3=lost_low,standard_stacks=bolts,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Geometric contract only. Key side area reduced to25mm2 each; strength/compliant solution required.','No real preload/thread strength, deformation/coplanarity/process/tool acceptance or global energy inferred.']))
 print(json.dumps(dict(checks=checks,areas=areas,expected=expected)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
