"""Exact worker request against immutable Supervisor111 baseline. Never stages/saves."""
import json,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=json.loads((rt/'checkpoint_before111.json').read_text());HEAD='5b004b4b24769846f4d24745b80b781c67807c76'
assert cp['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=REPO,text=True).strip()
assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
changed=set(subprocess.check_output(['git','diff','HEAD','--name-only','--no-renames','-z'],cwd=REPO).decode().split('\0'))-{''};untracked=set(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=REPO).decode().split('\0'))-{''};names=sorted(changed|(untracked-set(cp['preexisting_untracked'])))
common=['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md','product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md']
assert all(p.startswith('product_prototype/stage12_integrated/') or p.startswith('product_prototype/stage1_manufacturing/') or p.startswith('product_prototype/stage2_load_transfer/') or p in common for p in names)
assert all((REPO/p).is_file() and (REPO/p).stat().st_size<50_000_000 for p in names)
assert not(set(names)&set(cp['preexisting_untracked']))
files=[dict(path=p,SHA256=sha(REPO/p)) for p in names];results=[]
for r in files:
 if not r['path'].endswith('/summary.json'):continue
 try:d=json.loads((REPO/r['path']).read_text())
 except json.JSONDecodeError:
  assert '/primaryP1_finitecable111a/' in r['path'];continue # Preserved original failedserialization bytes; not a researchresult.
 assert isinstance(d.get('status'),str);results.append(r)
s=json.loads((ROOT/'validation/integrated/primary_cycle111_record/summary.json').read_text());assert s['owned_children_reaped'] and s['owned_children_remaining']==0 and s['running_tasks']==0 and not s['whole_system_release']
execs=list((ROOT/'validation/integrated').glob('primary111_exec*/execution.json'));assert len(execs)==len(list((ROOT/'validation/integrated').glob('primary111_exec*/plan.json')))==26 and all(json.loads(p.read_text())['reaped'] for p in execs)
assert not any(q['status']=='RUNNING' for q in json.loads((ROOT/'INTEGRATED_TASKS.json').read_text())['tasks'])
actual=[r['path'] for r in s['actual_changed_CAD']]+[p for p in names if p.startswith('product_prototype/stage12_integrated/scripts/') and p.rsplit('/',1)[1] not in ['record_primary111.py','primary_manifest111.py']]
assert len(actual)==len(set(actual)) and all(p in names for p in actual)
request=dict(expected_HEAD=HEAD,message='Stage2 P1 finite cable CAD/load recoupling and actual assembly; preserve missing drum contact and all22 release blockers',files=files,results=results,engineering_progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=s['task_id'],mechanism=s['mechanism'],system_gate_ids=s['remaining_system_gate_ids'],actual_change_files=actual,candidate_reference=s['candidate_reference'],next_task_id=s['next_task_id'],strategy_change=True))
assert len(request['message'])<=160 and results;dump(rt/'save_request111.json',request)
print(json.dumps(dict(request=ref(rt/'save_request111.json'),files=len(files),results=len(results),actual_new_loaded_CAD=len(s['actual_changed_CAD']),bytes=sum((REPO/p).stat().st_size for p in names),max_file_bytes=max((REPO/p).stat().st_size for p in names),all_children_reaped=True,running_tasks=0)))
