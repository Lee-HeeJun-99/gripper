"""One P1 continuation: real endfloat in custom sleeve/spacers; standard fasteners unmachined."""
import sys,json,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import tr
from primary_standard_root76h import write
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer
TASK='goal_primary_relief97a_finite_wire_exit_and_vector_carrier_feedback103'
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(ref(REPO/r['path'])==r for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};changes=[]
 cuts={'F0_SWIVEL_SPACER_L':[(-3.5,-3.45)],'F0_SWIVEL_SPACER_R':[(3.45,3.5)],'F0_SWIVEL_SLEEVE':[(-3.5,-3.45),(3.45,3.5)],'F0_SWIVEL_SPACER_OUT':[(5.,5.05),(5.45,5.5)]}
 for k,spans in cuts.items():
  s=S[k];before=volume(s)
  for lo,hi in spans:s=cut(s,box(35,lo,-100,16,hi-lo,16))
  export(canonical(s),out/k);S[k]=read(out/(k+'.step'));refs[k]=ref(out/(k+'.step'));changes.append(dict(part_ID=k,kind='CUSTOM_SPACER_END_FACE_MACHINING',removed_volume_mm3=before-volume(S[k]),axial_removed_Y_mm=spans,STEP=refs[k],STL=ref(out/(k+'.stl'))))
 for k,dy in [('F0_SWIVEL_AXLE',-.05),('F0_SWIVEL_AXLE_NUT',.05)]:
  s=tr(S[k],np.eye(3),np.array([0,dy,0]));export(s,out/k);S[k]=read(out/(k+'.step'));refs[k]=ref(out/(k+'.step'));changes.append(dict(part_ID=k,kind='UNMACHINED_STANDARD_PART_LOCATION',assembly_Y_shift_mm=dy,STEP=refs[k],STL=ref(out/(k+'.stl'))))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  k=row['part_ID'];row['STEP']=refs[k]
  if k in cuts:row['interface']='Custom original spacer/sleeve endface ground for .05mm nominal shoulder clearance. Original radial diameters retained; no material/strength/preload certification.'
  elif k in ['F0_SWIVEL_AXLE','F0_SWIVEL_AXLE_NUT']:row['interface']='Unmachined original standard envelope relocated +/- .05mm for nominal axial endfloat. Thread engagement and retention require actual source/compliance proof; not fixed or pretensioned.'
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,unchanged96=sum(refs[k]==r for k,r in old['part_references'].items())==96,Front_bearing_lands_unchanged=refs['F0_TERMINAL_FRONT']==old['part_references']['F0_TERMINAL_FRONT'],four_custom_positive_removals=all(c['removed_volume_mm3']>0 for c in changes if 'removed_volume_mm3' in c))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[c[e] for c in changes for e in ['STEP','STL']],changed=changes,unchanged_part_STEP_count=96,checks={k:bool(v) for k,v in checks.items()},interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_CUSTOM_SPACER_END_FLOAT_DESIGN_NOT_RELEASE',design_change='Same102part Motor-to-Ground P1. Four real custom spacer/sleeve endface changes, original standard axle/nut relocated unmachined. Full Front radial lands and all radialclearances retained. Positive head/nut radial capture retained with axialfloat; no fabricated clamp/preload.',inherited_fields_are_historical=True,axial_design=dict(nominal_gap_mm=.05,sleeve_Y_mm=[-3.45,3.45],Front_lands_Y_mm=[[-5.5,-3.5],[3.5,5]],head_face_Y_mm=-5.55,nut_face_Y_mm=5.55,OUT_Y_mm=[5.05,5.45],head_nut_max_nominal_endfloat_mm=.1,OUT_independent_total_nominal_axial_gap_mm=.15),limitations=['New source-owned tolerances/retention/compliance and tilted loaded checks required; .05mm nominal is design clearance, not delivered tolerance guarantee.','Original motor/hub/drive/root/ground and cartridge/3Finger/jamming extension retained. All historical certification scalars excluded.','Sleeve inner bearing span now6.9mm; swivel6mm support and Front2/1.5mm lands retained. Recompute mass and normal first moments.','All22systemgates remain unqualified. No Stage3.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,changes=changes)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
