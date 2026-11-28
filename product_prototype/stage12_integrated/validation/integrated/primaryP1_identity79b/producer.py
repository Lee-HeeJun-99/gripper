"""Read-only identities for the actual cycle79 Python/CAD sources and native entries."""
import sys,json,shutil,importlib,importlib.metadata
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 for name in ['primary_contact_guard79','primary_contact_guard79b','primary_contact_guard79c','primary_object_prism79','primary_object_prism79b','primary_object_prism79c','verify_object_prism79','verify_object_prism79b','verify_contact_guard79','verify_contact_guard79b','primary_product76c','verify_object_prism79c','verify_window_object79','verify_contact_guard79b','primary_fixture_window79','primary_fixture_window79b','primary_window_install79']:importlib.import_module(name)
 sources={}
 for mod in list(sys.modules.values()):
  p=getattr(mod,'__file__',None)
  if p:
   p=Path(p).resolve()
   if p.is_file() and p.is_relative_to(REPO):sources[str(p)]=ref(p)
 pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins'];checks={p:sha(REPO/p)==h for p,h in pins.items()};entries=[]
 for name in ['OCP','numpy','scipy']:
  mod=importlib.import_module(name);p=Path(mod.__file__).resolve();entries.append(dict(module=name,path=str(p),SHA256=sha(p)))
 cp=ROOT/'cad/exports/primaryP1_window79e/definition.json';d=json.loads(cp.read_text());refs_match=all(sha(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values())
 dump(out/'summary.json',dict(status='CYCLE79_REUSED_PYTHON_CAD_SOURCE_IDENTITY_COMPLETE' if all(checks.values()) and refs_match else 'IDENTITY_FAIL',candidate_reference=ref(cp),producer=ref(out/'producer.py'),trusted_source_checks=checks,actual90STEP_hashes_match=refs_match,imported_repository_sources=list(sources.values()),native_module_entries=entries,Python=sys.version,PYTHONPATH=sys.path,compiled_new_research_binary=False,SDK_changed=False,newly_qualified_system_gate_ids=[],whole_system_release=False,scope='Reused/tmp OCP/scipy environment entrydigests and importedrepository sources,notfullnativebinaryattestation. Existingmanager/gate/guard/save/criteria sources read-only.'))
 return 0 if all(checks.values()) and refs_match else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
