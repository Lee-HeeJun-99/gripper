"""Operator recovery, provenance-based state reconciliation and exact Supervisor save.
No manager/security/gate/criterion changes, no model/billing/account fallback.
"""
import json,sys,copy,subprocess,time
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump
from supervised_save import changed,untracked,save
from save_preflight import inspect,seal,verify
from goal_manager_policy import engineering_record
from goal_session_manager import source_pins,audit
RT=ROOT/'runtime/goal_authorized_20261127_7'
OUT=ROOT/'validation/integrated/capacity_recovery76b'
CP=RT/'checkpoint_before75.json'
REQ=RT/'operator_recovery76_request.json'
SEAL=RT/'operator_recovery76_seal.json'

def load(p):return json.loads(p.read_text())

def prepare():
    OUT.mkdir(exist_ok=False); cp=load(CP);ledger=load(RT/'ledger.json')
    assert ledger['sessions_started']==76 and ledger['completed_cycles']==74
    assert source_pins()==ledger['source_pins'] and not(ROOT/'runtime/STOP').exists()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==cp['HEAD']
    originals=['CURRENT_CANDIDATE.json','PRIMARY_PRODUCT.json','CANDIDATE_RELEASE_STATUS.json',
               'INTEGRATED_TASKS.json','NEXT_TASK.json','CHECKPOINT.md','AUTONOMOUS_RESUME.md','README_CURRENT.md']
    for name in originals:
        # Independent of working tree, exact committed prior state for recovery.
        data=subprocess.check_output(['git','show',cp['HEAD']+':product_prototype/stage12_integrated/'+name],cwd=REPO)
        (OUT/('prior_'+name)).write_bytes(data)
    dump(OUT/'prior_ledger.json',ledger);dump(OUT/'prior_runtime_status.json',load(RT/'status.json'))
    errors=[]
    for line in (RT/'run75.jsonl').read_text().splitlines():
        try:d=json.loads(line)
        except ValueError:continue
        if d.get('type') in ('error','turn.failed'):errors.append(d)
    assert any('Selected model is at capacity' in json.dumps(d) for d in errors)
    dump(OUT/'actual_service_error.json',dict(errors=errors,log=ref(RT/'run75.jsonl'),stderr=ref(RT/'run75.stderr'),
         classification='MODEL_CAPACITY_SERVICE_ERROR',quota_limit_observed=False,context_limit_observed=False,
         inference='Capacity was reported; transient recovery must be established by a real resumed worker, not inferred from login.',
         unavailable_execution_records=['primary75_boltcontact_execution','primary75_threadaudit_execution'],
         missing_record_policy='Interrupted or unrecorded completion; no fabricated exit code, timeout or PASS. Preserve partial producers/logs.'))
    candidate=load(ROOT/'CURRENT_CANDIDATE.json')['candidate'];cad=load(REPO/candidate['path'])
    assert sha(REPO/candidate['path'])==candidate['SHA256'] and len(cad['part_references'])==83
    assert all(sha(REPO/r['path'])==r['SHA256'] for r in [*cad['part_references'].values(),cad['assembly'],cad['BOM']])
    gatefile=load(ROOT/'CURRENT_CANDIDATE.json')['system_gate_state'];gates=load(REPO/gatefile['path'])
    assert sha(REPO/gatefile['path'])==gatefile['SHA256'] and len(gates['gates'])==22
    assert all(g['status']=='UNQUALIFIED' for g in gates['gates'])
    real_audit=audit();assert real_audit['status']=='INTEGRATED_NOT_QUALIFIED'
    dump(OUT/'official_release_audit.json',real_audit)
    partition=ROOT/'validation/integrated/product_fixture_inventory76b/summary.json';part=load(partition)
    assert part['candidate']==candidate and sum(v['parts'] for v in part['exports'].values())==83
    completed=[]
    for n in ['primary75_thread_execution','primary75_product_execution']:
        p=ROOT/'validation/integrated'/n/'execution.json';d=load(p)
        assert d['exit_code']==0 and d['reaped'] and sha(REPO/d['log']['path'])==d['log']['SHA256']
        completed.append(ref(p))
    stage=dict(status='INTEGRATED_NOT_QUALIFIED',revision=cad['revision'],candidate=candidate,parts=83,
               system_gate_state=gatefile,qualified_stage2_gate_count=0,required_stage2_gate_count=22,
               gates=gates['gates'],official_baseline_audit=ref(OUT/'official_release_audit.json'),
               official_baseline_preserved=True,same_revision_stage1_release=None,
               evidence_scope='Current candidate status only. No historical PASS copied to this revision.',
               old_status=ref(OUT/'prior_CANDIDATE_RELEASE_STATUS.json'),
               hardware_status='HARDWARE_NOT_MEASURED',manufacturing_status='MANUFACTURING_PROCESS_NOT_QUALIFIED',
               powered_status='POWERED_OPERATION_NOT_AUTHORIZED',whole_system_release=False)
    dump(OUT/'candidate_status.json',stage);dump(ROOT/'CANDIDATE_RELEASE_STATUS.json',stage)
    q=load(ROOT/'INTEGRATED_TASKS.json');next_old=load(ROOT/'NEXT_TASK.json')['next'];templates=[]
    instructions=[
      ('goal_product_standard_root_and_mount76','C',-2500,
       'Use actual83 CAD and product_fixture_inventory76b. Remove angle-matched Keeper manufacturing if standard M3 bolt plus qualified prevailing-torque locknut/captive nut or root shoulder can meet actual axial/shear/bending/retention loads. Obtain actual maker material/proof/prevailing-torque/installation data. Justified bolt connector and conservative engineering bounds, not smooth-envelope Boolean overlap as thread failure. Implement real simplified Root+Mount CAD, insertion/tools/BOM. Split mixed BENCH_SUPPORT into real compact product Mount and separate fixture; no fictitious fixed nodes. Preserve distal PET slide. Do not continue thread-flank/splitpin microcontact unless no justified standard alternative.'),
      ('goal_product_actual_operating_drive76','A',-2499,
       'Actual whole-stroke Finger/contact/Tendon demand and stroke/speed, current/duty/torque window. Reuse finite Finger models. mu.3/equalshare100g/20mm/T2.584N is conditional; mu.2 failure and45of183 current failures retained. Source-backed alternative motor/hub if necessary. Do not assume holding torque is demand or validateonly one pose. Implement chosen actual product drive/interfaces, not generic solver.'),
      ('goal_product_protected_peak76','A',-2498,
       'Resolve physical maximum protection jointly with actual normal operating range, source-rated motor/gearbox/limiter, radius, load-side inertia/speed, Tendon stiffness, jam/inputdelay/residualenergy and overshoot. Normal upper < protection lower < capacity lower with uncertainty. No current cutoff/stall conversion masquerading as certified peak. Choose simpler real architecture and actual CAD/fixture where evidence supports it.')]
    for tid,track,priority,hypothesis in instructions:
        assert not any(t['id']==tid for t in q['tasks'])
        t=copy.deepcopy(next_old);t.update(id=tid,track=track,priority=priority,status='READY',hypothesis=hypothesis,
           selection_policy='goal_product_continuation',execution_class='PRODUCT_IMPLEMENTATION',
           prerequisites=[],parent_candidate=candidate,target_candidate=candidate,target_revision=cad['revision'],
           concrete_first_step=hypothesis,result=None,reason=None,last_run_utc=None,consecutive_runs=0,
           system_gate_ids=[g['id'] for g in gates['gates']],product_brief=ref(ROOT/'reports/GOAL_ENGINEERING_BRIEF.md'),
           user_priority_reset='2026-11-28 product engineering, not microscopic thread/keeper solver development')
        q['tasks'].append(t);templates.append(t)
    for t in q['tasks']:
        if t['id']==next_old['id']:
            t['priority']=1000;t['selection_deferral']='Preserved READY history; source-backed standard simplification and operating/peak tasks supersede microscopic joint refinement.'
    assert not any(t['status']=='RUNNING' for t in q['tasks'])
    dump(ROOT/'INTEGRATED_TASKS.json',q)
    nd=load(ROOT/'NEXT_TASK.json');nd.update(revision=cad['revision'],next=templates[0],running_task_records=[],
         warning='Product-focused operator reset. No gate PASS. Partial thread75 not adopted. Read PRODUCT_ENGINEERING_RESET76.md.',
         resume_command=instructions[0][3]);dump(ROOT/'NEXT_TASK.json',nd)
    for n in ['CURRENT_CANDIDATE.json','PRIMARY_PRODUCT.json']:
        d=load(ROOT/n);d.update(current_candidate_status=ref(OUT/'candidate_status.json'),
            product_fixture_inventory=ref(partition),next_task_id=templates[0]['id'],
            engineering_priority='Standard root/mount design; actual fullstroke operating drive and protected peak. Stop unnecessary keeper microcontact.',
            interrupted_thread75_adopted=False);dump(ROOT/n,d)
    report='''# Product engineering reset and capacity recovery — 2026-11-28

Official baseline remains RevAA; current primary is primaryP1_shoulder73a,
83 actual parts, NOT approved. All22 Stage2 gates remain UNQUALIFIED.
The prior CANDIDATE_RELEASE_STATUS pointing to open9 is archived exactly and
replaced by candidate-hash/gate-hash matched NOT QUALIFIED status, not a PASS.

run75 reported Selected model is at capacity (not a quota or context error).
Partial thread75 CAD and completed nominal product screen are preserved, NOT
adopted. Bolt-contact and thread-audit outputs have no execution/final summary;
their exact termination codes are unknown, never relabelled PASS or timeout.
No old results, criteria, manager/source pins or SDK changed.

Actual disjoint CAD/BOM/geometric inventory is in product_fixture_inventory76b.
Product, fixture and the mixed BENCH_SUPPORT are explicitly separated as three
sets. Physical masses stay unknown without valid materials; no triple bench
as Palm. Extracted views alone do not create a working product Mount.
Initial inventory76a failed its unchanged1e-5mm3 volume comparison using OCC
default integration. Same source part/compound recomputation with adaptive
integration identified quadrature discrepancy; inventory76b uses1e-10 adaptive
integration on BOTH sides, keeps the original threshold and reimports all
three STEP assemblies. Failed76a source/partial STEP remain preserved.

NEXT: source-backed standard Root fastener/locknut/positive shoulder and
compact product Mount, actual finite CAD/assembly. Do not machine angle-matched
Keepers unless standard justified alternatives genuinely fail. Use standard
bolt axial/shear/bending/proof/engagement/locking methods within their scope;
no invented fixity, material minima or equivalence. In independent tracks
resolve fullstroke normal demand/motor current/speed/duty and actual protected
peak including jam inertia/stiffness/delay/overshoot. Existing45/183 current
FAILs, mu.2 failures and all mesh1%/time.1% criteria remain unchanged.

System safety/gates/Supervisor unchanged. Same runtime --resume, Worker3600s,
analysis420s/4GiB, service8GiB/CPU200%, STOP respected. No total session/time
limit, no billing/model/account fallback, no infinite capacity retries. Actual
service/Worker status is runtime status.json, NOT this document. No Stage3.
'''
    (ROOT/'reports/PRODUCT_ENGINEERING_RESET76.md').write_text(report)
    for n in ['CHECKPOINT.md','AUTONOMOUS_RESUME.md','README_CURRENT.md']:
        (ROOT/n).write_text(report+'\n## Historical record (preserved)\n\n'+(OUT/('prior_'+n)).read_text())
    # Current-state consistency checks and negative hash/revision controls.
    def status_valid(s):
        return s['revision']==cad['revision'] and s['candidate']==candidate and s['system_gate_state']==gatefile and s['qualified_stage2_gate_count']==0 and all(g['status']=='UNQUALIFIED' for g in s['gates'])
    assert status_valid(stage)
    wrong=copy.deepcopy(stage);wrong['revision']='primaryP1_open9';assert not status_valid(wrong)
    wrong=copy.deepcopy(stage);wrong['candidate']['SHA256']='0'*64;assert not status_valid(wrong)
    summary=dict(status='ACTUAL83_PRODUCT_FIXTURE_INVENTORY_AND_CAPACITY_RECOVERY_VALIDATED_ALL22_UNQUALIFIED',
         candidate=candidate,parts=83,inventory=ref(partition),stage_status=ref(OUT/'candidate_status.json'),
         actual_error=ref(OUT/'actual_service_error.json'),completed_interrupted_cycle_executions=completed,
         unrecorded_partial_analyses=2,partial_candidate_adopted=False,whole_system_release=False,
         qualified_stage2_gate_count=0,required_stage2_gate_count=22,original_session_count=76,
         prior_saved_cycles=74,old_revision_negative_control=True,altered_hash_negative_control=True,
         preserved_official_audit=ref(OUT/'official_release_audit.json'),source=ref(Path(__file__)))
    dump(OUT/'summary.json',summary)
    paths=sorted(changed(REPO)|(untracked(REPO)-set(cp['preexisting_untracked'])))
    req=dict(expected_HEAD=cp['HEAD'],message='Recover interrupted capacity cycle; separate actual83 product fixture inventory and prioritize standard system engineering',
             files=[ref(REPO/p) for p in paths],results=[ref(OUT/'summary.json'),ref(partition)],
             engineering_progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=next_old['id'],
                mechanism='Actual83 disjoint product-fixture/shared-mount STEP BOM geometric validation; interrupted capacity outputs preserved, current revision status reconciled; standard root and operating protection priorities.',
                system_gate_ids=[g['id'] for g in gates['gates']],actual_change_files=[],
                candidate_reference=candidate,next_task_id=templates[0]['id'],strategy_change=True))
    assert inspect(REPO,req,cp,ledger['source_pins'])['status']=='SAVE_PREFLIGHT_PASS'
    dump(REQ,req);dump(SEAL,seal(REPO,REQ,CP,ledger['source_pins']))
    print(json.dumps(dict(status='OPERATOR_RECOVERY_READY',files=len(paths),inventory_counts={k:v['parts'] for k,v in part['exports'].items()})))

def commit():
    ledger=load(RT/'ledger.json');cp=load(CP);req=load(REQ)
    assert ledger['sessions_started']==76 and ledger['completed_cycles']==74
    assert source_pins()==ledger['source_pins'] and not(ROOT/'runtime/STOP').exists()
    verify(REPO,REQ,CP,ledger['source_pins'],load(SEAL));record=engineering_record(req,REPO)
    guard=ROOT.parent/'stage2_load_transfer/scripts/commit_guard.py'
    result=save(REPO,req,cp['HEAD'],set(cp['preexisting_untracked']),guard,ledger['source_pins'][str(guard.relative_to(REPO))])
    dump(RT/'save_result75_operator_recovery.json',result)
    ledger['completed_cycles']+=1;ledger['last_engineering']=record
    ledger['seen_engineering_signatures'].append(record['signature'])
    ledger.update(last_HEAD=result['after_HEAD'],last_state='PAUSED',last_reason='CAPACITY_RECOVERY_SAVED_READY_TO_RESUME')
    ledger['capacity_recovery75']=dict(audit=ref(OUT/'summary.json'),session_count_not_reset=True,
                                     recorded_child_seconds_not_reset=ledger['recorded_child_seconds'])
    dump(RT/'ledger.json',ledger)
    print(json.dumps(dict(status='SUPERVISOR_SAVED_READY_TO_RESUME',HEAD=result['after_HEAD'],sessions_started=76,saved_cycles=75)))

if __name__=='__main__':commit() if '--save' in sys.argv else prepare()
