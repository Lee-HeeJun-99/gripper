"""Read-only actual 102solid P1 assembly/source ledger, not a release gate."""
import sys,json,shutil,itertools,hashlib
from pathlib import Path
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_terminal_feedback94b import stop
import skfem,osqp
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,volume,bounds,overlap,common,solid_count
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_crossbar96d/definition.json';d=json.loads(cp.read_text());assert len(d['part_references'])==102;assert all(ref(REPO/q['path'])==q for q in d['part_references'].values());parts={k:read(REPO/q['path']) for k,q in d['part_references'].items()};inventory=[];hits=[];bb={k:bounds(s) for k,s in parts.items()};checks=0
 for k,s in parts.items():stop();inventory.append(dict(part_ID=k,STEP=d['part_references'][k],valid=bool(BRepCheck_Analyzer(s).IsValid()),solids=solid_count(s),volume_mm3=volume(s),bounds_mm=bb[k]))
 for a,b in itertools.combinations(parts,2):
  stop()
  if overlap(bb[a],bb[b]):
   checks+=1;v=common(parts[a],parts[b])
   if v>1e-8:hits.append(dict(parts=[a,b],common_mm3=v))
 sources=[];native=[]
 for mod in list(sys.modules.values()):
  p=getattr(mod,'__file__',None)
  if not p:continue
  p=Path(p).resolve()
  if not p.is_file():continue
  if p.is_relative_to(REPO):sources.append(ref(p))
  elif p.suffix in ['.so','.pyd']:
   h=hashlib.sha256()
   with p.open('rb') as f:
    for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
   native.append(dict(path=str(p),SHA256=h.hexdigest()))
 pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins'];pchecks={p:ref(REPO/p)['SHA256']==h for p,h in pins.items()};dump(out/'inventory.json',inventory)
 result=dict(all102_valid_single_positive=all(x['valid'] and x['solids']==1 and x['volume_mm3']>0 for x in inventory),assembly102solids=solid_count(read(REPO/d['assembly']['path']))==102,no_nominal_all_pair_intersections=not hits,source_pins_unchanged=all(pchecks.values()))
 dump(out/'summary.json',dict(status='ACTUAL_P1_102SOLID_NOMINAL_ASSEMBLY_AND_IMPORTED_SOURCE_IDENTITY_NOT_RELEASE',task_id='goal_primary_gusset92a_finite_contact_land_CAD_and_objective_load_path96',candidate_reference=ref(cp),producer=ref(out/'producer.py'),inventory=ref(out/'inventory.json'),part_references=d['part_references'],assembly=d['assembly'],BOM=d['BOM'],separate_exports=d['exports'],checks=result,exact_pair_comparisons=checks,intersection_failures=hits,imported_repository_sources=sources,loaded_native_modules=native,trusted_source_checks=pchecks,actual_CAD_changed=d['changed_CAD_files'],new_compiled_binary=False,physical_mass_inertia=None,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Actual nominal fullassembly solids/volumes/hashes. No physicalmass from volume alone, no continuous assembly operation or deformed loaded-surface CCD.','Source-backed standardparts and product/fixture separation preserved byte-identically; manufacturer rating applicability/current loads still must be qualified.','Imported module/native entry fingerprints are not complete operating-system transitive attestation.']))
 print(json.dumps(dict(checks=result,exact_pair_comparisons=checks,hits=hits)),flush=True);return 0 if all(result.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
