"""Independent actual CAD delta/retained interfaces for same90part P1."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,common,volume,solid_count,bounds
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_splitlands83b/definition.json';d=json.loads(cp.read_text());parent=REPO/d['parent']['path'];old=json.loads(parent.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());newshape=read(REPO/d['part_references']['F0_TERMINAL_FRONT']['path']);oldshape=read(REPO/old['part_references']['F0_TERMINAL_FRONT']['path']);added=cut(newshape,oldshape);removed=cut(oldshape,newshape);slot=box(0,-7.3,-110,60,14.6,35);central_delta=common(added,slot)+common(removed,slot);interfaces=[]
 for axis,values in [(0,[48.9,49.,50.,50.3,50.5]),(1,[-11.,-10.5,-7.3,7.3,10.5,11.]),(2,[-100.5,-100.,-95.,-94.5])]:
  for value in values:
   fs=common_faces(added,oldshape,axis,value);area=sum(surface_moment(f)[0] for f in fs)
   if area>1e-8:interfaces.append(dict(axis=axis,plane_mm=value,added_to_original_material_face_area_mm2=float(area)))
 unchanged=[k for k,r in d['part_references'].items() if r==old['part_references'][k]];checks=dict(valid_single_newFront=bool(BRepCheck_Analyzer(newshape).IsValid() and solid_count(newshape)==1),unchanged89= len(unchanged)==89,onlyFront_changed=set(d['part_references'])-set(unchanged)=={'F0_TERMINAL_FRONT'},no_old_material_removed=volume(removed)<1e-8,central_PET_slot_exact=central_delta<1e-8,finite_original_material_connections=bool(interfaces) and sum(r['added_to_original_material_face_area_mm2'] for r in interfaces)>1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_CAPTURE_CAD_INVARIANTS_LOCAL_PASS' if all(checks.values()) else 'ACTUAL_CAPTURE_CAD_INVARIANT_FAIL',task_id='goal_primary_capture82a_bearing_lips_and_admissible_load83',candidate_reference=ref(cp),parent=ref(parent),verifier=ref(out/'verifier.py'),dependencies=[ref(ROOT/'scripts/primary_anchor_contact38.py'),ref(S1/'scripts/incremental_stage1.py')],checks=checks,added_volume_mm3=volume(added),removed_volume_mm3=volume(removed),central_PET_slot_delta_mm3=central_delta,material_connections=interfaces,unchanged_part_IDs=unchanged,stock_land_thickness_mm=1.,tab_overhang_mm=.2,physical_mass_kg=None,physical_inertia_kg_m2=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Positive CADmaterialarea is not allowable stress/preload/pressure/process/tolerance or physicalfriction. Sharpedge/1mm stock/.2mm overhang manufacturing remains unqualified.','No central PET clearance fitted to a rejectedstate. Same physicalroot/drum/standardmotor/freeRail/cartridge/3Finger/jamming retained.','No actual100g equilibrium/globalenergy/wholeproductrelease inferred.']))
 print(json.dumps(dict(checks=checks,added_volume_mm3=volume(added),connections=interfaces)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
