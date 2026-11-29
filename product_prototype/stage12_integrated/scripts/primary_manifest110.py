"""Complete exact-byte save request against original Supervisor baseline; no Git writes."""
import json,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=json.loads((rt/'checkpoint_before110.json').read_text());HEAD='f0250e3943150acfad2af7eaa67a682a6a957d83'
assert cp['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=REPO,text=True).strip()
assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
changed=set(subprocess.check_output(['git','diff','HEAD','--name-only','--no-renames','-z'],cwd=REPO).decode().split('\0'))-{''};untracked=set(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=REPO).decode().split('\0'))-{''};names=sorted(changed|(untracked-set(cp['preexisting_untracked'])))
common=['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md','product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md']
assert all(p.startswith('product_prototype/stage12_integrated/') or p.startswith('product_prototype/stage1_manufacturing/') or p.startswith('product_prototype/stage2_load_transfer/') or p in common for p in names)
assert all((REPO/p).is_file() and (REPO/p).stat().st_size<50_000_000 for p in names)
assert not(set(names)&set(cp['preexisting_untracked']))
files=[dict(path=p,SHA256=sha(REPO/p)) for p in names];results=[r for r in files if r['path'].endswith('/summary.json')]
s=json.loads((ROOT/'validation/integrated/primary_cycle110_record/summary.json').read_text());assert s['owned_children_reaped'] and s['owned_children_remaining']==0 and s['running_tasks']==0 and not s['whole_system_release']
execs=list((ROOT/'validation/integrated').glob('primary110_exec*/execution.json'));assert len(execs)==len(list((ROOT/'validation/integrated').glob('primary110_exec*/plan.json')))==25 and all(json.loads(p.read_text())['reaped'] for p in execs)
assert not any(q['status']=='RUNNING' for q in json.loads((ROOT/'INTEGRATED_TASKS.json').read_text())['tasks'])
actual=[r['path'] for r in s['actual_changed_CAD']]+[p for p in names if p.startswith('product_prototype/stage12_integrated/scripts/') and p.rsplit('/',1)[1] not in ['record_primary110.py','primary_manifest110.py']]
assert len(actual)==len(set(actual)) and all(p in names for p in actual);assert len(s['actual_changed_CAD'])==4
request=dict(expected_HEAD=HEAD,message='Stage2 P1 DIN985 terminal CAD and changed-mass loads/assembly; preserve 50deg cable and physical release failures',files=files,results=results,engineering_progress=dict(category='DESIGN_CHANGE',task_id=s['task_id'],mechanism=s['mechanism'],system_gate_ids=s['remaining_system_gate_ids'],actual_change_files=actual,candidate_reference=s['candidate_reference'],next_task_id=s['next_task_id'],strategy_change=True))
assert len(request['message'])<=160 and results;dump(rt/'save_request110.json',request)
print(json.dumps(dict(request=ref(rt/'save_request110.json'),files=len(files),results=len(results),actual_changed_solids=2,bytes=sum((REPO/p).stat().st_size for p in names),max_file_bytes=max((REPO/p).stat().st_size for p in names),all_children_reaped=True,running_tasks=0)))
