"""Same P1 integral two-rail Terminal contact guard, finite CAD not capacity."""
import sys,json,shutil,itertools
from pathlib import Path
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,fuse,cut,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from primary_standard_root76h import write
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_window79e/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/q['path'])==q['SHA256'] for q in refs.values());parts={k:read(REPO/q['path']) for k,q in refs.items()}
 original=parts['F0_TERMINAL_FRONT'];connections=[]
 # Open planar slot above the retained lower five mm Rail capture. Chosen from
 # existing X49 upper relief datum and existing +/-7.3mm process width, not states.
 tool=box(49,-7.3,-95,1.31,14.6,11.01)
 s=cut(original,tool)
 connections=[dict(y_mm=0,overlap_original_mm3=volume(s))]
 s=canonical(s);export(s,out/'F0_TERMINAL_FRONT');parts['F0_TERMINAL_FRONT']=read(out/'F0_TERMINAL_FRONT.step');refs['F0_TERMINAL_FRONT']=ref(out/'F0_TERMINAL_FRONT.step');bb={k:bounds(s) for k,s in parts.items()};hits=[];queries=[]
 for k,s in parts.items():
  if k=='F0_TERMINAL_FRONT':continue
  if overlap(bb[k],bb['F0_TERMINAL_FRONT']):
   v=common(parts['F0_TERMINAL_FRONT'],s);queries.append(dict(other=k,common_mm3=v))
   if v>1e-8:hits.append(queries[-1])
 write(compound(parts.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']=='F0_TERMINAL_FRONT':row.update(STEP=refs['F0_TERMINAL_FRONT'],interface='Integral twin2mm rails x28..40.2,z-104..-91mm on original exteriorlands; new material, root stress and manufacturing minima UNQUALIFIED')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in parts.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group)
  rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None,material_minimum_MPa=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 checks=dict(new_solid_valid=bool(BRepCheck_Analyzer(parts['F0_TERMINAL_FRONT']).IsValid()),new_solid_single=solid_count(parts['F0_TERMINAL_FRONT'])==1,positive_material_connections=all(r['overlap_original_mm3']>0 for r in connections),actual90assembly=solid_count(read(out/'ASSEMBLY.step'))==90,changed_pairs_clear=not hits)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID='F0_TERMINAL_FRONT',STEP=refs['F0_TERMINAL_FRONT'],STL=ref(out/'F0_TERMINAL_FRONT.stl'))],changed_CAD_files=[refs['F0_TERMINAL_FRONT'],ref(out/'F0_TERMINAL_FRONT.stl')],checks=checks,interferences=hits,changed_pair_queries=queries,material_connections=connections,removed_front_volume_mm3=volume(original)-volume(parts['F0_TERMINAL_FRONT']),slide_contract=dict(front_plane_X_m=.049,front_Z_m=[-.095,-.084],slot_halfwidth_mm=7.3,process='Open end mill slot at existing upper relief datum; tool radius/corners/process/tolerance unqualified',free_tip_rest_Z_mm=-93.2,lower_capture_Z_mm=-95,nominal_PET_to_capture_travel_mm=1.8),unchanged_part_STEP_count=89,design_change='Same90part P1 window79e: remove curved distal front funnel above retained lower5mm Rail grip through an open planar sliding slot at existing X49 relief datum. Preserve actual contact guard, back rail capture, swivel fasteners, motor/root/fixture and standard parts. No added fixity or strength claim.',status='ACTUAL_CONTACT_GUARD_DESIGN_LOCAL_PASS_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_CONTACT_GUARD_DESIGN_FAIL',whole_system_release=False,newly_qualified_system_gate_ids=[],actual_contact_contract=dict(Rail_tip_relative_XZ_m=[-.0224,-.0135],half_length_m=.0065,rest_face_X_m=.028,rest_edge_Z_m=-.104),physical_mass_kg=None,limitations=['Integral guard has only twooriginal6mm2 attachmentlands;12mm cantilever notch/bending/contactpressure/source minimum/material/manufacturing/tolerance unqualified.','Retained contactfaces26mm2each; new open planar guide replaces curved wall. Rail capture and PET ejection need independent check.','OriginaldistalPETsliding/cartridge/3Finger/jamming intents retained; actual assembly revalidation required.','No change to existing numerical1percent/time.1percent/system22criteria.'])
 dump(out/'summary.json',d);dump(out/'definition.json',d);print(json.dumps(dict(checks=checks,interferences=hits,connections=connections)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
