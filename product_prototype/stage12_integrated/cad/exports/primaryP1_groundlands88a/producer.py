"""P1 four integral fixture bearing lands: actual full assembly evolution."""
import json,sys,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,fuse,canonical,export,common,bounds,overlap,solid_count,volume,translate
from build_stage1 import compound
from primary_standard_root76h import write
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer
PORTS=[(-29,-49),(89,-49),(-29,37),(89,37)]
def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
 out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO[r['path']])==r['SHA256'] for r in refs.values())
 parts={k:read(REPO[r['path']]) for k,r in refs.items()};original=parts['BENCH_SUPPORT']
 # Open face milling .5mm deep. Four integral radius6 pads remain at original Z.
 tool=box(-37,-57,-20.5,134,102,.6)
 for x,y in PORTS:tool=cut(tool,cyl(6,(x,y,-20.6),.8))
 fixture=canonical(cut(original,tool));export(fixture,out/'BENCH_SUPPORT');parts['BENCH_SUPPORT']=read(out/'BENCH_SUPPORT.step');refs['BENCH_SUPPORT']=ref(out/'BENCH_SUPPORT.step')
 bb={k:bounds(s) for k,s in parts.items()};queries=[]
 for k,s in parts.items():
  if k!='BENCH_SUPPORT' and overlap(bb[k],bb['BENCH_SUPPORT']):queries.append(dict(pair=['BENCH_SUPPORT',k],common_mm3=common(s,parts['BENCH_SUPPORT'])))
 hits=[q for q in queries if q['common_mm3']>1e-8]
 faces=common_faces(parts['PRODUCT_MOUNT'],parts['BENCH_SUPPORT'],2,-20);seat=[dict(area_mm2=float(surface_moment(f)[0]),centroid_mm=surface_moment(f)[1].tolist()) for f in faces]
 # Finite upward withdrawal of whole product with all its fasteners removed.
 moving={k:s for k,s in parts.items() if not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE' or k.startswith('MOUNT_BOLT_') or k.startswith('MOUNT_NUT_'))}
 insertion=[]
 for z in [.25,.5,1,2,3.2,6,12]:
  conflicts=[]
  for k,s in moving.items():
   t=translate(s,0,0,z)
   if overlap(bounds(t),bb['BENCH_SUPPORT']):
    v=common(t,fixture)
    if v>1e-8:conflicts.append(dict(part=k,volume_mm3=v))
  insertion.append(dict(lift_mm=z,conflicts=conflicts))
 key=[]
 for x in [0,60]:
  a=sum(surface_moment(f)[0] for f in common_faces(translate(parts['PRODUCT_MOUNT'],.1,0,0),fixture,0,x+4.1))
  key.append(dict(key_x_mm=x,positive_x_contact_area_after_take_up_mm2=float(a),nominal_take_up_mm=.1,remaining_vertical_engagement_mm=2.5,original_engagement_mm=3))
 write(compound(parts.values()),out/'ASSEMBLY.step');exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in parts.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'))
  rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(group),volume_mm3=sum(q['volume_mm3'] for q in rows),physical_mass_kg=None)
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']=='BENCH_SUPPORT':row.update(STEP=refs['BENCH_SUPPORT'],interface='Integral four radius6mm bearing lands, .5mm open face relief; positive shear pockets retained with2.5mm engagement. Process tolerances unqualified.')
 dump(out/'BOM.json',bom)
 checks=dict(valid_single=BRepCheck_Analyzer(fixture).IsValid() and solid_count(fixture)==1,only_removes_material=volume(cut(fixture,original))<1e-8,actual90assembly=solid_count(read(out/'ASSEMBLY.step'))==90,changed_pairs_clear=not hits,four_finite_seats=len(seat)==4,positive_two_keys=all(q['positive_x_contact_area_after_take_up_mm2']>0 for q in key),sampled_vertical_insertion_clear=all(not q['conflicts'] for q in insertion))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID='BENCH_SUPPORT',STEP=refs['BENCH_SUPPORT'],STL=ref(out/'BENCH_SUPPORT.stl'))],changed_CAD_files=[ref(out/'BENCH_SUPPORT.step'),ref(out/'BENCH_SUPPORT.stl')],checks=checks,interferences=hits,changed_pair_queries=queries,seat_faces=seat,key_faces=key,insertion=insertion,removed_volume_mm3=volume(cut(original,fixture)),unchanged_part_STEP_count=89,design_change='Same P1 actual fixture open face relief .5mm leaving four integral radius6 bearing lands concentric with M5 axes. Product/bolt grip/datums unchanged; two shear keys retain2.5mm vertical engagement versus3mm original. No preload or capacity assumed.',status='ACTUAL_FOUR_LAND_DESIGN_CHECKED_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_FOUR_LAND_DESIGN_FAIL',whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Sampled assembly withdrawal is not continuous sweep or tool certification.','Milling cutter radius, edge transition, flatness, coplanarity, material and process need Stage1 revalidation.','Reduced shear-key engagement needs capacity and compliant-contact evaluation; old broadseat operators invalid.','All22 gates unqualified; actual connectors/preload/strength/fullstroke/mesh/time/global energy remain open.'])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,seat=seat,key=key,hits=hits,removed_volume_mm3=d['removed_volume_mm3'])));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
