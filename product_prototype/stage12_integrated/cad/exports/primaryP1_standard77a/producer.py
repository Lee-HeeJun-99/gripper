"""Same P1 supplier-classed standard Root nut packaging; no capacity release."""
import json,sys,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,cut,canonical,export,bounds,overlap,common,solid_count,volume
from mechanisms_stage1 import hex_axis
from build_stage1 import compound
from primary_standard_root76h import write
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

def main(tag):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_standard76h/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values())
 deps=[__file__,ROOT/'scripts/primary_standard_root76h.py',S1/'scripts/incremental_stage1.py',S1/'scripts/mechanisms_stage1.py',ROOT/'validation/integrated/primary_cycle77_record/source_review.json']
 dump(out/'inputs.json',dict(parent=ref(cp),dependencies=[ref(__import__('pathlib').Path(p)) for p in deps],source_refs=refs,geometry_contract=dict(nut_AF_mm=6,nut_overall_mm=4,pocket_AF_mm=6.1,thread_pitch_mm=.5,grip_mm=9,bolt_length_mm=16,tip_projection_mm=3),not_exact_vendor_thread_or_crown=True))
 parts={n:read(REPO/r['path']) for n,r in refs.items()};mount=parts['PRODUCT_MOUNT'];new={}
 for i,y in enumerate([-16,16]):
  nut=cut(hex_axis((64,y,-16),(0,0,1),6,4),cyl(1.5,(64,y,-16.1),4.2))
  mount=cut(mount,hex_axis((64,y,-16.1),(0,0,1),6.1,4.1));new[f'F0_RF{i}_NUT']=nut
 new['PRODUCT_MOUNT']=mount;changed=[]
 for n,s in new.items():
  assert not(ROOT/'runtime/STOP').exists();export(canonical(s),out/n);parts[n]=read(out/(n+'.step'));refs[n]=ref(out/(n+'.step'));changed.append(dict(part_ID=n,STEP=refs[n],STL=ref(out/(n+'.stl')),valid=bool(BRepCheck_Analyzer(parts[n]).IsValid()),solids=solid_count(parts[n]),volume_mm3=volume(parts[n])))
 bb={n:bounds(s) for n,s in parts.items()};queries=[]
 for n,m in itertools.combinations(parts,2):
  if n not in new and m not in new:continue
  if any({n,m}=={f'F0_RF{i}_BOLT',f'F0_RF{i}_NUT'} for i in range(2)):continue
  if overlap(bb[n],bb[m]):queries.append(dict(pair=[n,m],intersection_mm3=common(parts[n],parts[m])))
 hits=[q for q in queries if q['intersection_mm3']>1e-8];write(compound(parts.values()),out/'ASSEMBLY.step');assert solid_count(read(out/'ASSEMBLY.step'))==len(parts)
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  n=row['part_ID']
  if n in new:row['STEP']=refs[n]
  if n.startswith('F0_RF') and n.endswith('NUT'):row.update(supplier_candidate='Maedler65220308',material='supplier steel propertyclass8 zincplated/polyamide; incoming certificate NOT obtained',interface='6AF x4mm overall conservative hex envelope;2mm catalog metalhex height, nylon/thread not explicit; no inherited Accu/A4 proof or reuse assumptions')
  if n=='PRODUCT_MOUNT':row['interface']='Actual6.1AF pockets for6AF supplierclass8nut package; mounting androot/motor datums retained; minimum alloy/process/tolerance unknown'
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={n:s for n,s in parts.items() if (not(n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group);rows=[]
  for n,s in group.items():
   g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g,1e-10);rows.append(dict(part_ID=n,STEP=refs[n],volume_mm3=g.Mass(),physical_mass_kg=None,material_minimum_MPa=None))
  dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(group),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 checks=dict(new_valid_single_solids=all(r['valid'] and r['solids']==1 for r in changed),changed_pairs_clear=not hits,all90_retained=len(parts)==90)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),changed=changed,changed_CAD_files=[r[k] for r in changed for k in ['STEP','STL']],checks=checks,interferences=hits,changed_pair_queries=queries,exports=exports,source_review=ref(ROOT/'validation/integrated/primary_cycle77_record/source_review.json'),design_change='Same90part P1: documentedclass8 Maedler65220308 standardM3nut6AF/4mm envelope; actual6.1AF pockets in productMount. 9mmgrip/3mmprojection unchanged; existingRootshoulders/cartridge/distalPET/3Fingerjamming extension preserved.',status='SUPPLIER_CLASSED_ROOT_PACKAGE_COMPLETE_NOT_RELEASE' if all(checks.values()) else 'SUPPLIER_CLASSED_ROOT_PACKAGE_FAIL',capacity_qualified=False,whole_system_release=False,newly_qualified_system_gate_ids=[],retention_function_equivalence_qualified=False,limitations=['Supplier dimensional class is not an incomingcertificate or actualstrength proof.','6AF fullhex is conservative vendorpackage, not exactcrown/nylon/thread model. No crossbrandreuse/temperature/prevailingtorque guarantee.','Existing1percentmesh/.1percenttime/globalenergy/actual100g/protection/host/material gates remain.'])
 dump(out/'summary.json',d);definition=dict(d);definition.update(status='PRIMARY_P1_STANDARD77_WORKING_NOT_QUALIFIED',parts=90,product_parts=72,test_fixture_parts=18);dump(out/'definition.json',definition);print(json.dumps(dict(checks=checks,hits=hits)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
