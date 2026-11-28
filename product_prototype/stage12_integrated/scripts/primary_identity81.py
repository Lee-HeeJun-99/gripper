"""Read-only actual P1, model and native entry identities for cycle81."""
import sys,json,importlib,hashlib,shutil
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,dump

def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
 return h.hexdigest()
def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 for name in ['primary_material_projection81','primary_material_projection81b','primary_projection_load81','primary_projection_load81b','primary_projection_load81c','verify_projection_load81b','primary_guard_transfer81b','primary_fixture_transfer81','verify_transfer_mesh81b','OCP','numpy','scipy','gmsh','skfem']:importlib.import_module(name)
 sources=[];native=[]
 for mod in list(sys.modules.values()):
  p=getattr(mod,'__file__',None)
  if not p:continue
  p=Path(p).resolve()
  if not p.is_file():continue
  if p.is_relative_to(REPO):sources.append(ref(p))
  elif p.suffix in ['.so','.pyd']:native.append(dict(path=str(p),SHA256=digest(p)))
 pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins'];checks={p:digest(REPO/p)==h for p,h in pins.items()};cp=ROOT/'cad/exports/primaryP1_shoulders80d/definition.json';d=json.loads(cp.read_text());good=all(digest(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values())
 dump(out/'summary.json',dict(status='ACTUAL_P1_CYCLE81_SOURCE_AND_NATIVE_ENTRY_IDENTITY' if good and all(checks.values()) else 'IDENTITY_FAIL',candidate_reference=ref(cp),actual90STEP_hashes_match=good,trusted_source_checks=checks,imported_repository_sources=sources,loaded_native_modules=native,Python=sys.version,compiled_new_research_binary=False,SDK_changed=False,whole_system_release=False,newly_qualified_system_gate_ids=[],scope='Loaded native module hashes and imported repository sources; not full transitive operating-system/library attestation.'))
 return 0 if good and all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
