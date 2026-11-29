"""Exact verified-byte request against the original manager checkpoint; no Git writes."""
import json,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=json.loads((rt/'checkpoint_before109.json').read_text());HEAD='9b53214b7f24fa36417de9ade6517cce78c4843b'
assert cp['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=REPO,text=True).strip()
assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
changed=set(subprocess.check_output(['git','diff','HEAD','--name-only','--no-renames','-z'],cwd=REPO).decode().split('\0'))-{''};untracked=set(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=REPO).decode().split('\0'))-{''};names=sorted(changed|(untracked-set(cp['preexisting_untracked'])))
common=['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md','product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md']
assert all(p.startswith('product_prototype/stage12_integrated/') or p.startswith('product_prototype/stage1_manufacturing/') or p.startswith('product_prototype/stage2_load_transfer/') or p in common for p in names)
assert all((REPO/p).is_file() and (REPO/p).stat().st_size<50_000_000 for p in names)
files=[dict(path=p,SHA256=sha(REPO/p)) for p in names];results=[r for r in files if r['path'].endswith('/summary.json')]
s=json.loads((ROOT/'validation/integrated/primary_cycle109_record/summary.json').read_text());assert s['owned_children_reaped'] and s['owned_children_remaining']==0 and s['running_tasks']==0 and not s['whole_system_release']
assert all(e['reaped'] for e in [json.loads(p.read_text()) for p in (ROOT/'validation/integrated').glob('primary109_exec*/execution.json')]);assert len(list((ROOT/'validation/integrated').glob('primary109_exec*/execution.json')))==len(list((ROOT/'validation/integrated').glob('primary109_exec*/plan.json')))==34
assert not any(q['status']=='RUNNING' for q in json.loads((ROOT/'INTEGRATED_TASKS.json').read_text())['tasks'])
actual=[r['path'] for r in s['actual_changed_CAD']]+[p for p in names if p.startswith('product_prototype/stage12_integrated/scripts/') and p.rsplit('/',1)[1] not in ['record_primary109.py','primary_manifest109.py']]
assert len(actual)==len(set(actual)) and all(p in names for p in actual);assert len(s['actual_changed_CAD'])==4
request=dict(expected_HEAD=HEAD,message='Stage2 P1 finite shear-key CAD and actual selfweight path; preserve cable, fine contact, mesh and finite-equilibrium failures',files=files,results=results,engineering_progress=dict(category='DESIGN_CHANGE',task_id=s['task_id'],mechanism=s['mechanism'],system_gate_ids=s['remaining_system_gate_ids'],actual_change_files=actual,candidate_reference=s['candidate_reference'],next_task_id=s['next_task_id'],strategy_change=True))
assert len(request['message'])<=160;dump(rt/'save_request109.json',request)
print(json.dumps(dict(request=ref(rt/'save_request109.json'),files=len(files),results=len(results),actual_changed_solids=2,bytes=sum((REPO/p).stat().st_size for p in names),max_file_bytes=max((REPO/p).stat().st_size for p in names),all_analysis_children_reaped=True,running_tasks=0)))
