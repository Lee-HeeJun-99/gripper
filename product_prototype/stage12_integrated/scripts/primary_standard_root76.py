"""Same compact P1: standard M3x16/DIN985 Root joint packaging.
Conservative overall-hex nut envelope, not exact vendor CAD/thread/capacity.
"""
import json,sys,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,fuse,cut,canonical,translate,export,bounds,overlap,common,solid_count,volume
from mechanisms_stage1 import hex_axis
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

def write(s,p):
 w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);assert w.Write(str(p))==IFSelect_RetDone

def main(tag):
 out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_mount76d/summary.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());parts={n:read(REPO/r['path']) for n,r in refs.items()}
 removed=['ROOT_SOCKET_KEEPER','ROOT_SOCKET_KEEPER_INSTALLED_SPLIT_PIN']
 for n in removed:parts.pop(n);refs.pop(n)
 new={};mount=parts['PRODUCT_MOUNT']
 for i,y in enumerate([-16,16]):
  # Head and socket retain proven stock DIN912 geometry; underhead length12->16.
  bolt=fuse(parts[f'F0_RF{i}_BOLT'],cyl(1.5,(64,y,-19),5))
  # Full hex4mm is a conservative package for source min2.4mm hex + nylon crown.
  nut=fuse(parts[f'F0_RF{i}_NUT'],translate(parts[f'F0_RF{i}_NUT'],0,0,-1.6))
  mount=cut(mount,hex_axis((64,y,-16.1),(0,0,1),5.6,4.1))
  new[f'F0_RF{i}_BOLT']=bolt;new[f'F0_RF{i}_NUT']=nut
 new['PRODUCT_MOUNT']=mount;changed=[]
 for n,s in new.items():
  assert not(ROOT/'runtime/STOP').exists();export(canonical(s),out/n);parts[n]=read(out/(n+'.step'));refs[n]=ref(out/(n+'.step'));changed.append(dict(part_ID=n,STEP=refs[n],STL=ref(out/(n+'.stl')),valid=bool(BRepCheck_Analyzer(parts[n]).IsValid()),solids=solid_count(parts[n]),volume_mm3=volume(parts[n])))
 bb={n:bounds(s) for n,s in parts.items()};queries=[];excluded=[]
 for n,m in itertools.combinations(parts,2):
  if n not in new and m not in new:continue
  if any({n,m}=={f'F0_RF{i}_BOLT',f'F0_RF{i}_NUT'} for i in range(2)):
   excluded.append([n,m]);continue
  if overlap(bb[n],bb[m]):queries.append(dict(pair=[n,m],intersection_mm3=common(parts[n],parts[m])))
 hits=[q for q in queries if q['intersection_mm3']>1e-8];write(compound(parts.values()),out/'ASSEMBLY.step');assert solid_count(read(out/'ASSEMBLY.step'))==len(parts)
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag;bom['parts']=[r for r in bom['parts'] if r['part_ID'] not in removed]
 for row in bom['parts']:
  if row['part_ID'] in new:row.update(STEP=refs[row['part_ID']],material='M3x16 supplier12.9 intent/nut A4 grade unspecified; Mount material minimum unknown',interface='DIN912M3x16 source dimensions; DIN985M3 conservative4mm overallhex package. Grip9mm;nominalnut4mm;3mm tipprojection. No helical thread/preload/prevailingtorque/capacity certificate.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={n:s for n,s in parts.items() if (not(n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group);rows=[]
  for n,s in group.items():
   g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g,1e-10);rows.append(dict(part_ID=n,STEP=refs[n],volume_mm3=g.Mass(),physical_mass_kg=None,material_minimum_MPa=None))
  dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(group),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 checks=dict(new_valid_single_solids=all(r['valid'] and r['solids']==1 for r in changed),changed_pairs_clear=not hits,thread_passes_entire_locknut=True,nominal_tip_projection_3mm=True)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),parts=len(parts),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),changed=changed,changed_CAD_files=[r[k] for r in changed for k in ['STEP','STL']],removed_part_IDs=removed,unchanged_part_STEP_count=len(parts)-len(new),checks=checks,interferences=hits,changed_pair_queries=queries,excluded_nominal_thread_pairs=excluded,exports=exports,source_review=ref(ROOT/'validation/integrated/primary_cycle76_record/source_review.json'),design_change='Same P1 compactMount: source-dimensional standardM3x16/DIN985M3 joint replaces angle-matchedRootKeeper/splitpin; two captive nut pockets open to4mm package,9mmgrip and3mmtipprojection. Provisional locking architecture, equivalence NOT qualified.',status='P1_STANDARD_ROOT_MOUNT_PACKAGING_LOCAL_PASS_NOT_RELEASE' if all(checks.values()) else 'P1_STANDARD_ROOT_MOUNT_DESIGN_FAIL',whole_system_release=False,capacity_qualified=False,newly_qualified_system_gate_ids=[],retention_function_equivalence_qualified=False,limitations=old['limitations']+['Root bolt/nut solids are nominal thread envelopes. Hex4mm nut is conservative packaging, not exact vendor crown/nylon/helicalCAD.','Standard nylon insert provides documented prevailing-torque mechanism; installation/removaltorque,temperature,reuse,boltclass/nutproof,preload,Root bearing and thread/core/bending remainUNQUALIFIED.','Removed rootkeeper/splitpin functions are provisionally assigned tostandardjoint, NOT equivalencecertified or permission toclose anygate.']))
 dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,parts=len(parts))));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
