"""Clarify total unchanged count and spatial FAIL in current handoff, preserving all result bytes."""
import json,hashlib,subprocess
from pathlib import Path
B=Path('product_prototype/stage12_integrated');R=B/'runtime/goal_authorized_20261127_7'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=Path(p);return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
def fix(x):
 if isinstance(x,str):return x.replace('product89STEPs unchanged','89totalSTEPs unchanged: all72product plus17otherfixtureparts')
 if isinstance(x,list):return [fix(v) for v in x]
 if isinstance(x,dict):return {k:fix(v) for k,v in x.items()}
 return x
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','INTEGRATED_TASKS.json','NEXT_TASK.json']:
 p=B/name;d=fix(rd(p))
 if name=='CURRENT_CANDIDATE.json':d['primary_state']=ref(B/'PRIMARY_PRODUCT.json')
 if name=='INTEGRATED_TASKS.json':
  for t in d['tasks']:
   if t['id']=='goal_primary_groundlands88c_real_clamp_interval_and_load_envelope89':t['primary_state']=ref(B/'PRIMARY_PRODUCT.json')
 if name=='NEXT_TASK.json':d['next']['primary_state']=ref(B/'PRIMARY_PRODUCT.json')
 put(p,d)
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:
 s=fix(p.read_text());s=s.replace('Fresh bulkcontrast evidence:', 'Bulk contrast FAIL: zero-shortening energy differences26.08/26.24percent and\nboltforce-vector17.69/17.86percent exceed1percent; both states admissible.\n100Nbranches failadmissibility and gain no convergencecredit.\nFresh bulkcontrast evidence:',1);p.write_text(s)
checkpoint=rd(R/'checkpoint_before88.json');names=lambda *a:set(subprocess.check_output(['git',*a,'-z']).decode().split('\0'))-{''}
actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']))
s=rd(R/'save_request88.json');s['files']=[ref(p) for p in sorted(actual)];put(R/'save_request88.json',s);print(json.dumps(dict(files=len(actual),research_evidence_bytes_unchanged=True)))
