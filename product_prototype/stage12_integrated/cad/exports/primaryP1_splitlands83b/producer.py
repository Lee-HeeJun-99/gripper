"""Same P1 actual outboard tab Y/Z positive shoulders, finite CAD not capacity."""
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
 cp=ROOT/'cad/exports/primaryP1_backing83a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/q['path'])==q['SHA256'] for q in refs.values());parts={k:read(REPO/q['path']) for k,q in refs.items()}
 original=parts['F0_TERMINAL_FRONT'];connections=[]
 # Nominal positive shoulders on OUTBOARD tab edges, not fitted to any
 # rejected state: 1mm stock lands extend the existing U at x48.9..50.3.
 # Their .2mm overhang crosses tab thickness; split Front closes along X.
 # Upper Z-95 datum preserves the current88mm free Rail; PET slot untouched.
 # Two integral upper split compression lands above the bolt axes Z-88.
 # Fill the measured .5mm split gap only outside Rail/PET, at Y11.5..13.5.
 # Supported directly by the original full Front upper body; no separate shim.
 s=original
 for y in [-13.5,11.5]:s=fuse(s,box(50.,y,-86.,.5,2.,2.))
 connections=[dict(overlap_original_mm3=common(original,s),new_finite_lips=True)]
 s=canonical(s);export(s,out/'F0_TERMINAL_FRONT');parts['F0_TERMINAL_FRONT']=read(out/'F0_TERMINAL_FRONT.step');refs['F0_TERMINAL_FRONT']=ref(out/'F0_TERMINAL_FRONT.step')
 bb={k:bounds(s) for k,s in parts.items()};hits=[];queries=[]
 changed_names=['F0_TERMINAL_FRONT']
 for a,b in itertools.combinations(parts,2):
  if a not in changed_names and b not in changed_names:continue
  if overlap(bb[a],bb[b]):
   v=common(parts[a],parts[b]);queries.append(dict(pair=[a,b],common_mm3=v))
   if v>1e-8:hits.append(queries[-1])
 write(compound(parts.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID'] in changed_names:row.update(STEP=refs[row['part_ID']],interface='1mm tab backing retained; two integral upper split compression lands X50..50.5,Youter11.5..13.5,Z-86..-84 above bolt axes Z-88. Pressure/preload/source/strength unqualified')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in parts.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group)
  rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None,material_minimum_MPa=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 checks=dict(new_solid_valid=all(BRepCheck_Analyzer(parts[k]).IsValid() for k in changed_names),new_solid_single=all(solid_count(parts[k])==1 for k in changed_names),positive_material_connections=all(r['overlap_original_mm3']>0 for r in connections),actual90assembly=solid_count(read(out/'ASSEMBLY.step'))==90,changed_pairs_clear=not hits)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID=k,STEP=refs[k],STL=ref(out/(k+'.stl'))) for k in changed_names],changed_CAD_files=[ref(out/(k+ext)) for k in changed_names for ext in ['.step','.stl']],checks=checks,interferences=hits,changed_pair_queries=queries,material_connections=connections,removed_front_volume_mm3=volume(cut(original,parts['F0_TERMINAL_FRONT'])),added_front_volume_mm3=volume(cut(parts['F0_TERMINAL_FRONT'],original)),slide_contract=dict(front_plane_X_m=.049,front_Z_m=[-.101,-.084],slot_halfwidth_mm=7.3,process='Open end mill slot at existing upper relief datum; tool radius/corners/process/tolerance unqualified',free_tip_rest_Z_mm=-93.2,lower_open_Z_mm=-101,nominal_free_exit_travel_mm=7.8),unchanged_part_STEP_count=89,design_change='Add two integral upper Front/Back split compression lands above the bolt axes to provide a prying moment load path missing from the sole lower locating seat. Actual gap .5mm, two4mm2 seats,4mm3 added. Same90part P1: integral 1mm stock upper/lower/outside lands capture both outboard Rail tabs in Y/Z without relying on unspecified friction. X50.3/50.5 faces retained; upperZ-95 keeps88mm free span. Central PET slot, Motor/Drum/Tendon/Root/Mount/fixture, source standard parts, cartridge/3Finger/jamming interfaces unchanged. No capacity/preload/process claim',status='ACTUAL_CONTACT_GUARD_DESIGN_LOCAL_PASS_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_CONTACT_GUARD_DESIGN_FAIL',whole_system_release=False,newly_qualified_system_gate_ids=[],actual_contact_contract=dict(Rail_tip_relative_XZ_m=[-.0224,-.0025],half_length_m=.0065,rest_face_X_m=.028,rest_edge_Z_m=-.104),physical_mass_kg=None,limitations=['Nominal integral tab lips are new actual solids, not strength. .2mm overhang with 1mm stock needs process/toolradius/source minima and elasticbearing/strain checks.','New positive Y/Z seats do not certify pressure distribution, bolt closure, clearance/tolerance, preload, lip bending, assembly or real operating loads.','Central PET guide/free Rail/cartridge/3Finger/jamming interfaces retained; all22criteria unchanged; noStage3.'])
 dump(out/'summary.json',d);dump(out/'definition.json',d);print(json.dumps(dict(checks=checks,interferences=hits,connections=connections)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
