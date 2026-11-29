"""Explicit operator recovery of interrupted106; unchanged Supervisor saves bytes.
Preserve failed surface/Frame/mesh results, original user files and source pins.
"""
import json,sys,subprocess,copy
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump
from supervised_save import changed,untracked,save
from save_preflight import inspect,seal,verify
from goal_session_manager import source_pins,audit
from goal_manager_policy import engineering_record,finite
RT=ROOT/'runtime/goal_authorized_20261127_7'
OUT=ROOT/'validation/integrated/operator_recovery106a'
CP=RT/'checkpoint_before106.json'
REQ=RT/'operator_recovery106_request.json'
SEAL=RT/'operator_recovery106_seal.json'
TASK='goal_primary_endfloat103a_objective_bolt_rail_counterbody_and_unilateral_frame_feedback106'
V=ROOT/'validation/integrated'
def load(p):return json.loads(p.read_text())

def prepare():
    OUT.mkdir(exist_ok=False);c=load(CP);ledger=load(RT/'ledger.json')
    assert source_pins()==ledger['source_pins'] and not(ROOT/'runtime/STOP').exists()
    assert ledger['sessions_started']==107 and ledger['completed_cycles']==105
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==c['HEAD']
    names=['CHECKPOINT.md','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','NEXT_TASK.json','INTEGRATED_TASKS.json','CANDIDATE_RELEASE_STATUS.json','AUTONOMOUS_RESUME.md','README_CURRENT.md']
    for n in names:(OUT/('prior_'+n)).write_bytes((ROOT/n).read_bytes())
    dump(OUT/'prior_ledger.json',ledger)
    cand=load(ROOT/'CURRENT_CANDIDATE.json')['candidate'];definition=load(REPO/cand['path'])
    assert sha(REPO/cand['path'])==cand['SHA256'] and len(definition['part_references'])==102
    assert all(sha(REPO/r['path'])==r['SHA256'] for r in definition['part_references'].values())
    for key in ['assembly','BOM']:
        r=definition[key];assert sha(REPO/r['path'])==r['SHA256']
    records=[]
    for p in sorted(V.glob('primary106_exec*/execution.json')):
        d=load(p);plan=load(p.parent/'plan.json')
        assert d['reaped'] and not d['timeout'] and not d['STOP']
        assert plan['memory_limit_bytes']==4*1024**3 and plan['timeout_s']==420
        assert sha(REPO/d['log']['path'])==d['log']['SHA256']
        src=plan['source'];matches=[REPO/src['path']]+list(V.glob('primaryP1_*106*/producer.py'))+list(V.glob('primaryP1_*106*/verifier.py'))
        assert any(p.is_file() and sha(p)==src['SHA256'] for p in matches)
        records.append(dict(execution=ref(p),exit_code=d['exit_code'],elapsed_s=d['elapsed_s']))
    assert len(records)==10
    results=[]
    for p in sorted(V.glob('primaryP1_*106*/summary.json')):
        d=load(p);assert d['candidate_reference']==cand and not d['whole_system_release']
        assert finite(d) and not d.get('newly_qualified_system_gate_ids')
        results.append(ref(p))
    verified=load(V/'recovery106_saved_bolt_audit1/summary.json');assert all(verified['checks'].values())
    surface=load(V/'primaryP1_surfaceaudit106a/summary.json');assert not surface['actual_surface_nonpenetration']
    frame=[load(V/n/'summary.json') for n in ['primaryP1_framebolt106a_h1c25','primaryP1_framebolt106b_h1c25']]
    assert all(not d['conditional_frame_bolt_equilibrium'] for d in frame)
    gaps=[dict(y_mm=b['y_mm'],cone_gap_mm=b['minimum_actual_smooth_cone_vertex_gap_mm'],nut_gap_mm=b['minimum_actual_hexnut_corner_gap_mm']) for s in surface['results'] for b in s['bolts']]
    gateold=load(ROOT/'CURRENT_CANDIDATE.json')['system_gate_state'];gates=load(REPO/gateold['path']);assert sha(REPO/gateold['path'])==gateold['SHA256']
    assert len(gates['gates'])==22 and all(g['status']=='UNQUALIFIED' for g in gates['gates'])
    updated=copy.deepcopy(gates);updated.update(predecessor=gateold,recovery106_evidence=results,newly_qualified_system_gates=[])
    dump(OUT/'system_gate_state.json',updated)
    official=audit();assert official['status']=='INTEGRATED_NOT_QUALIFIED';dump(OUT/'official_audit.json',official)
    summary=dict(status='INTERRUPTED106_ACTUAL_PRODUCT_RESULTS_AUDITED_SURFACE_AND_COUPLED_FAIL_PRESERVED_NOT_RELEASE',
        candidate_reference=cand,started_HEAD=c['HEAD'],task_id=TASK,parts=102,product_parts=84,test_fixture_parts=18,
        original_executions=records,completed_analysis_children=10,analysis_child_seconds=sum(r['elapsed_s'] for r in records),
        result_references=results,independent_saved_state_audit=ref(V/'recovery106_saved_bolt_audit1/summary.json'),
        recovery_audit_execution=ref(V/'recovery106_verification_exec1/execution.json'),
        actual_surface_gap_failures=gaps,frame_force_residuals_N_Nmm=[d['maximum_force_residual_N_Nmm'] for d in frame],
        original_1percent_mesh_contrasts=verified['mesh_contrasts'],
        accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,
        error='Selected model is at capacity',observed_quota_error=False,observed_context_error=False,
        actual_service_log=ref(RT/'run106.jsonl'),source=ref(Path(__file__)),
        physical_scope='Saved local discrete sevenDOF/contact derivatives only; actual finite surface and full coupled equilibrium FAILED, not promoted.')
    dump(OUT/'summary.json',summary)
    mechanism='''Resume SAME106 on actual102part endfloat103a (84product/18fixture). Interrupted106 already implemented objective finite cone/hexnut/Rail ports, frozenFrame7DOF unilateral bolt and framefeedback. Reuse saved results, NOT rerun. Local7DOF KKT/complex spatialJacobian passes but independentactual smoothcone/wholehexpolygon gaps FAIL (cone approx-3.4e-5 to-5e-5mm); centroidonly constraints are insufficient. WholeFrame feedback45/20iterations leaves force~1.1e-6 vsoriginal1e-8; do NOT increase iterations. Correct actualsurface/contactactive-set/counterbodywork and Railpose feedback with actualphysical rows and unchanged thresholds, not residualforce/couple/pointtie. Frozenbolt meshforce32percent/energy54percentFAIL, originalFrameenergy25.3percent/motion22.9percentFAIL remain. Diagnose physical load/patch/BC differences before mesh. Each cycle MUST connect actual product load/assembly/drive/strength/manufacturability to22gates; no generic solver framework. Manufacture84productparts, source ratings/finishedcable/peak/duty/material/final3Finger remain independent tasks. NoStage3 until actual same-revision independent release.'''
    queue=load(ROOT/'INTEGRATED_TASKS.json');task=next(t for t in queue['tasks'] if t['id']==TASK);assert task['status']=='READY'
    task.update(resume_evidence=ref(OUT/'summary.json'),hypothesis=mechanism,concrete_first_step=mechanism,
                interrupted106_saved_not_task_complete=True,product_result_required=True)
    dump(ROOT/'INTEGRATED_TASKS.json',queue)
    nxt=load(ROOT/'NEXT_TASK.json');assert nxt['next']['id']==TASK;nxt.update(next=task,running_task_records=[],resume_command=mechanism);dump(ROOT/'NEXT_TASK.json',nxt)
    for n in ['CURRENT_CANDIDATE.json','PRIMARY_PRODUCT.json']:
        d=load(ROOT/n);d.update(recovery106_summary=ref(OUT/'summary.json'),system_gate_state=ref(OUT/'system_gate_state.json'),
              current_evidence=results,next_task_id=TASK,next_mechanism=mechanism,accepted_physical_product_equilibria=0)
        dump(ROOT/n,d)
    state=load(ROOT/'CANDIDATE_RELEASE_STATUS.json');state.update(status='INTEGRATED_NOT_QUALIFIED',revision=definition['revision'],candidate=cand,
              system_gate_state=ref(OUT/'system_gate_state.json'),recovery106_summary=ref(OUT/'summary.json'),qualified_stage2_gate_count=0,required_stage2_gate_count=22)
    dump(ROOT/'CANDIDATE_RELEASE_STATUS.json',state)
    report=f'''# Cycle106 service recovery — actual interrupted evidence retained

HEAD at recovery: {c['HEAD']}. Live remote branch was independently confirmed
equal to this commit; no fetch/reset/branch replacement/push. Primary remains
primaryP1_endfloat103a,102parts/84product18fixture, all102STEP and assembly/BOM
hashes checked. Security sources and criteria unchanged. All22UNQUALIFIED.
10bounded existing children actually executed; statuses/fields/logs, both
successful local checks and FAILs preserved. No old experiment regenerated.
Saved7DOF verification rerun read-only in unique recovery tag: localPASS only.
Actual smoothcone/fullnut corners FAIL; fullFrame residual remains~1.1e-6,
localforce/energy mesh32%/54%FAIL and original25.3%/22.9%FAIL retained.
Source model-capacity error is not an observed quota/context-limit error.
No completeproduct equilibrium, globalenergy, protectedpeak or hardwarePASS.

NEXT exact task: {TASK}
{mechanism}

User authorizes Stage3/4/5 only AFTER independent actual Stage1/2 release.
Current worker remains Stage1/2; no recursive managers/worker Git writes.
Existing until-release manager is unchanged and stops on its audited target;
future-stage authorization does not bypass its release or security boundary.
Resume same runtime with --execute --until-release --resume --per-run-seconds3600.
All previous sessions/time preserved, no total count/time cap, no model/account/
billing switch. STOP and actual external service failures remain authoritative.
Actual execution authority is runtime/status.json, never this prose.
'''
    (ROOT/'reports/CYCLE106_RECOVERY.md').write_text(report)
    for n in ['CHECKPOINT.md','AUTONOMOUS_RESUME.md','README_CURRENT.md']:
        (ROOT/n).write_text(report+'\n## Historical (preserved)\n\n'+(OUT/('prior_'+n)).read_text())
    for n in ['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']:
        p=REPO/n; prior=OUT/('prior_'+p.name);prior.write_bytes(p.read_bytes());p.write_text(report+'\n## Historical (preserved)\n\n'+prior.read_text())
    paths=sorted(changed(REPO)|(untracked(REPO)-set(c['preexisting_untracked'])))
    req=dict(expected_HEAD=c['HEAD'],message='Recover interrupted106 actual bolt counterbody evidence; preserve surface mesh coupled failures and resume exact product task',
         files=[ref(REPO/p) for p in paths],results=[ref(OUT/'summary.json')],
         engineering_progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,
              mechanism='Audit actual102part objective bolt/Rail ports, saved7DOF solutions, finite-surface gap rejection and framefeedback failure; exact product continuation106, no system gate promotion.',
              system_gate_ids=[g['id'] for g in gates['gates']],candidate_reference=cand,actual_change_files=[],next_task_id=TASK,strategy_change=True))
    assert inspect(REPO,req,c,ledger['source_pins'])['status']=='SAVE_PREFLIGHT_PASS'
    dump(REQ,req);dump(SEAL,seal(REPO,REQ,CP,ledger['source_pins']))
    print(json.dumps(dict(status='RECOVERY106_READY',files=len(paths),actual_executions=10,system_gates_passed=0)))

def commit():
    ledger=load(RT/'ledger.json');c=load(CP);req=load(REQ)
    assert ledger['sessions_started']==107 and ledger['completed_cycles']==105
    assert source_pins()==ledger['source_pins'] and not(ROOT/'runtime/STOP').exists()
    verify(REPO,REQ,CP,ledger['source_pins'],load(SEAL));record=engineering_record(req,REPO)
    guard=ROOT.parent/'stage2_load_transfer/scripts/commit_guard.py'
    result=save(REPO,req,c['HEAD'],set(c['preexisting_untracked']),guard,ledger['source_pins'][str(guard.relative_to(REPO))])
    dump(RT/'save_result106_operator_recovery.json',result)
    ledger['completed_cycles']+=1;ledger['last_engineering']=record;ledger['seen_engineering_signatures'].append(record['signature'])
    ledger.update(last_HEAD=result['after_HEAD'],last_state='PAUSED',last_reason='INTERRUPTED106_SAVED_READY_TO_RESUME')
    ledger['operator_recovery106']=dict(evidence=ref(OUT/'summary.json'),sessions_preserved=107,task106_still_READY=True)
    dump(RT/'ledger.json',ledger)
    print(json.dumps(dict(status='RECOVERY106_SUPERVISOR_SAVED',HEAD=result['after_HEAD'],sessions_started=107,saved_cycles=106)))

if __name__=='__main__':commit() if '--save' in sys.argv else prepare()
