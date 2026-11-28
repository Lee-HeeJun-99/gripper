"""Postexecution source/environment identity; read-only trusted-source audit."""
import sys,json,shutil,importlib,importlib.metadata
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 for name in ['primary_standard_joint77','primary_root_connector77','primary_mount_compliance77c','primary_fixture_compliance77c','primary_port_spatial77','primary_joint_faces77','primary_product76c','primary_mount_load76c','primary_mount_witness76']:importlib.import_module(name)
 sources=[]
 for mod in list(sys.modules.values()):
  p=getattr(mod,'__file__',None)
  if p:
   p=Path(p).resolve()
   if p.is_file() and p.is_relative_to(REPO):sources.append(ref(p))
 ledger=ROOT/'runtime/goal_authorized_20261127_7/ledger.json';pins=json.loads(ledger.read_text())['source_pins'];checks={n:sha(REPO/n)==h for n,h in pins.items()};env=[]
 for name in ['numpy','scipy','gmsh','scikit-fem','cadquery-ocp','osqp']:
  try:env.append(dict(distribution=name,version=importlib.metadata.version(name)))
  except importlib.metadata.PackageNotFoundError:env.append(dict(distribution=name,version=None))
 binaries=[]
 for name in ['OCP','gmsh','numpy','scipy','skfem']:
  m=importlib.import_module(name);p=Path(m.__file__).resolve();binaries.append(dict(module=name,path=str(p),SHA256=sha(p)))
 dump(out/'summary.json',dict(status='ACTUAL_P1_POSTEXECUTION_SOURCE_PINS_AND_IMPORT_IDENTITY_COMPLETE' if all(checks.values()) else 'SOURCE_PIN_MISMATCH',task_id='goal_primary_standard76h_root_joint_mount_stiffness77',producer=ref(out/'producer.py'),trusted_source_checks=checks,imported_repository_sources=sorted({r['path']:r for r in sources}.values(),key=lambda r:r['path']),distributions=env,entry_module_identity=binaries,Python=sys.version,PYTHONPATH=sys.path,compiled_research_source=False,scope='No compilednewresearchbinary; actualPythonproducers/dependencies andinstalledmoduleentrydigests. Existing /tmp packageenvironment reused read-only, no SDK/header/build changes. Thisisnotfullnativebinaryattestation.',whole_system_release=False,newly_qualified_system_gate_ids=[]))
 print(json.dumps(dict(source_pins_match=all(checks.values()),imported_repository_sources=len(sources))));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
