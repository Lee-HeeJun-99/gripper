"""Prepare exact-byte Supervisor request; read-only validation, never Git stage/save."""
import json,subprocess
from baseline_registry import ROOT,REPO,ref,dump,sha
from supervised_save import validate,changed,untracked
from goal_manager_policy import engineering_record
O=ROOT/'validation/integrated/primary_cycle115_record';runtime=ROOT/'runtime/goal_authorized_20261127_7';before=json.loads((runtime/'checkpoint_before115.json').read_text());summary=json.loads((O/'summary.json').read_text());preserved=json.loads((O/'preservation_audit.json').read_text());assert preserved['all_original_noncycle_stage_bytes_preserved'];assert not (ROOT/'runtime/STOP').exists() and not(runtime/'STOP').exists();pins=json.loads((runtime/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items())
HEAD='bd796cab4da998d6cc0450ae44b1a538b2f907ad';old=before['preexisting_untracked'];assert before['HEAD']==HEAD
assert summary['task_id']==json.loads((O/'prior_NEXT_TASK.json').read_text())['next']['id']
assert not any(x.get('status')=='RUNNING' for x in json.loads((ROOT/'INTEGRATED_TASKS.json').read_text())['tasks'])
assert len(list((ROOT/'validation/integrated').glob('primary115_exec*/execution.json')))==summary['analysis_children']
for p in (ROOT/'validation/integrated').glob('primary115_exec*/execution.json'):assert json.loads(p.read_text())['reaped']
progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=summary['task_id'],mechanism=summary['mechanism'],system_gate_ids=summary['remaining_gate_ids'],actual_change_files=[x['path'] for x in summary['actual_new_loaded_CAD']]+['product_prototype/stage12_integrated/scripts/primary_guide_interval115g.py','product_prototype/stage12_integrated/scripts/primary_guide_interval115fresh.py','product_prototype/stage12_integrated/scripts/primary_guide_domain115.py','product_prototype/stage12_integrated/scripts/primary_guide_rank115.py'],candidate_reference=summary['candidate_reference'],next_task_id=summary['next_task_id'],strategy_change=True)
def build():
 names=sorted(changed(REPO)|(untracked(REPO)-set(old)));return dict(expected_HEAD=HEAD,message='Validate P1 material-owned contact and actual 107-part CAD; preserve contact and fresh-J failures',files=[ref(REPO/n) for n in names],results=[ref(O/'summary.json')],engineering_progress=progress)
request=build();names=validate(REPO,request,HEAD,old);record=engineering_record(request,REPO);assert record['signature'] not in json.loads((runtime/'ledger.json').read_text())['seen_engineering_signatures']
dump(O/'manifest_preflight.json',dict(status='READ_ONLY_SUPERVISOR_PREFLIGHT_PASSED_BEFORE_FINAL_SELF_INCLUSION',checked_files=len(names),source_pins_unchanged=True,original_bytes_preserved=True,HEAD=HEAD,no_staged_files=True,engineering_record=record,actual_candidate=summary['candidate_reference'],results=request['results'],owned_analysis_children=0,running_tasks=0,git_save_not_invoked=True))
request=build();validate(REPO,request,HEAD,old);record=engineering_record(request,REPO);assert record['signature'] not in json.loads((runtime/'ledger.json').read_text())['seen_engineering_signatures'];dump(runtime/'save_request115.json',request)
print(json.dumps(dict(request=ref(runtime/'save_request115.json'),files=len(request['files']),total_bytes=sum((REPO/r['path']).stat().st_size for r in request['files']),category=record['category'],signature=record['signature'],expected_HEAD=HEAD,read_only_final_validation=True,no_git_add_commit=True)))
