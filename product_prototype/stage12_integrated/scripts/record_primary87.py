"""Cycle87 exact evidence/state record. Supervisor alone writes Git."""
import json,hashlib,subprocess,shutil
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle87_record'
HEAD='98b3c25ae4c852f1620ce2bb6721ec577177d521'
TASK='goal_primary_threadreserve84a_finite_seat_and_source_connector_closure87'
NEXT='goal_primary_threadreserve84a_ground_seat_architecture_and_real_connector88'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=Path(p);return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
def names(*args):return set(subprocess.check_output(['git',*args,'-z']).decode().split('\0'))-{''}
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
ledger=rd(R/'ledger.json');assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
checkpoint=rd(R/'checkpoint_before87.json');assert checkpoint['HEAD']==HEAD
cr=ref(B/'cad/exports/primaryP1_threadreserve84a/definition.json');D=rd(cr['path']);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values())
executions=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary87_*_execution/execution.json'))]
assert len(executions)==len(list(V.glob('primary87_*_execution/plan.json'))) and all(q['reaped'] for q in executions)
queue=rd(B/'INTEGRATED_TASKS.json');assert not any(q.get('status')=='RUNNING' for q in queue['tasks']);selected=next(q for q in queue['tasks'] if q['id']==TASK)
O.mkdir()
statepaths=[B/x for x in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','CANDIDATE_RELEASE_STATUS.json','NEXT_TASK.json','INTEGRATED_TASKS.json','CHECKPOINT.md']]+[Path(p) for p in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']]
for p in statepaths:shutil.copyfile(p,O/('prior_'+str(p).replace('/','__')))
runs={};results=[]
for tag in ['primaryP1_groundfinite87b_h6b2','primaryP1_groundfinite87_h6b1','primaryP1_groundfinite87_h6n4b2','primaryP1_groundfinite87_h4n4b2']:
 p=V/tag/'summary.json'
 if p.exists():runs[tag]=dict(summary=ref(p),rows=rd(p.with_name('rows.json')));results.append(ref(p))
audits=[]
for p in sorted(V.glob('primaryP1_groundaudit87*/summary.json')):
 results.append(ref(p));audits.append(dict(summary=ref(p),audits=rd(p.with_name('audits.json'))))
for pattern in ['primaryP1_connector87/summary.json','primaryP1_groundwork87*/summary.json','primaryP1_release87/summary.json','primaryP1_groundpartial87_h4/summary.json']:
 results.extend(ref(p) for p in sorted(V.glob(pattern)))
assert runs and audits and (V/'primaryP1_connector87/summary.json').exists()
assert rd(V/'primaryP1_groundaudit87_h6n4/summary.json')['accepted_references']==4
assert rd(V/'primaryP1_groundwork87_h6n4/summary.json')['accepted_references']==4
comparisons=[]
def compare(left,right,kind):
 if left not in runs or right not in runs:return
 a={q['case']:q for q in runs[left]['rows']};b={q['case']:q for q in runs[right]['rows']}
 for key in sorted(a.keys()&b.keys()):
  x,y=a[key],b[key];metrics={}
  for name in ['total_strain_energy_Nmm']:
   metrics[name]=abs(x[name]-y[name])/max(abs(y[name]),1e-30)
  import numpy as np
  metrics['bolt_tension_vector']=float(np.linalg.norm(np.array(x['bolt_tension_N'])-y['bolt_tension_N'])/max(np.linalg.norm(y['bolt_tension_N']),1e-30))
  for body in range(2):
   name=f'body{body}_energy';u=x['body_results'][body]['energy_Nmm'];w=y['body_results'][body]['energy_Nmm'];metrics[name]=abs(u-w)/max(abs(w),1e-30)
  admissible=x['accepted_conditional_reference'] and y['accepted_conditional_reference']
  comparisons.append(dict(kind=kind,case=key,left=runs[left]['summary'],right=runs[right]['summary'],relative_differences=metrics,scalar_within_one_percent=all(v<=.01 for v in metrics.values()),both_finite_contact_admissible=admissible,convergence_qualified=False,reason='One separated pair is not mesh certification; failed finite contact cannot qualify convergence. No time refinement.'))
compare('primaryP1_groundfinite87b_h6b2','primaryP1_groundfinite87_h6b1','contact_bucket_2_to_1_mm_same_h6_n2')
compare('primaryP1_groundfinite87b_h6b2','primaryP1_groundfinite87_h6n4b2','original_pressure_n2_to_n4_same_h6_bucket2')
compare('primaryP1_groundfinite87_h6n4b2','primaryP1_groundfinite87_h4n4b2','bulk_h6_to_h4_same_n4_bucket2')
put(O/'spatial_comparison.json',dict(criteria_relative=.01,time_relative=.001,comparisons=comparisons,mesh_qualified=False,time_qualified=False,base_to_finest_not_hidden=True))
failures=dict(executions=[q for q in executions if q['exit_code'] or q['timeout'] or q['STOP']],finite_contact=[dict(run=k,case=q['case'],minimum_finite_gap_mm=q['minimum_finite_gap_mm'],checks=q['checks']) for k,v in runs.items() for q in v['rows'] if not q['accepted_conditional_reference']],independent_audits=[dict(summary=a['summary'],rejected_cases=[q for q in a['audits'] if not q['accepted_only_reference']]) for a in audits],history_preserved=ref(V/'primary_cycle86_record/failures.json'),bulk_refinement_failure='h4n4 contact-column expansion exhausted4GiB at43572x454 array,151MiB requested, after6saved exchanges. Not timeout. No retry/limitincrease; no final h4field or meshPASS.',code_failure='Initial parameterized bucket variable shadowed by coordinate key; original source/log retained. New finite_ground87b.py uses bucket_mm. No original artifact changed.',limitations_correction='Copied finite producer retains inherited h6-only limitation wording. Actual base/mesh and pressure level are the hashed inputs/base operators and comparisons here; h4n4 run really uses full historical h4n4 meshes. max_exchange remains 10. No failed state credited.')
put(O/'failures.json',failures)
nextmechanism=('Continue ONE90part primaryP1_threadreserve84a,72product18fixture, cartridge/PETsliding/3Finger/jamming retained. Cycle87 independently tested zero and100N rest-shortening: h6/n4 finitecontact fourcase reference accepted; n2 failures andh4/n4 4GiB expansion failure retained. Contact bucket2/1mm andpressure n2/n4 contrasts are not bulkconvergence. Do not spend another cycle retagging bounded point-exchange FAILs or call scalar agreement convergence. Next select a manufacturable ground-seat mechanism on this same product: A retain broadseat only if an existing finite-contact model closes all exact faces and real connector uncertainty; B implement four actual finite bolt-adjacent bearing lands with relieved intervening seat while retaining two positive shear keys and all root/motor datums; C source-dimensional standard bearing washer/rigid spacer stack with actual length/engagement/tool clearance. Compare actual CAD geometry/assembly and all6load return, choose ONE evidence-led mechanism, preserve old candidate/evidence, and implement finite STEP solids if changing design. Use cycle87 actual head/nut areas and nominal1.3mm tip reserve; nominal4.7mm envelope overlap is NOT effective thread engagement. A2bolt strength class, thread/head/nut elastic law, installedpreload/locking/source minima remain open. Replace RootM3/Motor/host signedNeumanncuts with realjointlaws before continuous_load_path. Carry actual6/20degree torque/current into source-backed duty/protectedpeak independently; no stall/idealcap. Fullstroke, physicalmass/selfgravity, mesh1percent/time.1percent/globalenergy/final3Finger and all22 remain open. NoStage3.')
put(O/'mechanism_review.json',dict(status='ACTUAL_PRODUCT_VALIDATION_NOT_RELEASE',externally_blocked=False,strategy_change=True,A=dict(mechanism='Broad seat with bounded finitepoint exchanges on actual full bodies',decision='CONDITIONAL_CONTRAST_ONLY',evidence=[a['summary'] for a in audits],blocker='Finitecontact/mesh failures cannot be repaired by averaged constraints or installedpreload assumption.'),B=dict(mechanism='Four finite compression lands beside real M5 axes; retain two shear keys',decision='NEXT_ACTUAL_CAD_ALTERNATIVE',blocker='Not yet implemented; must preserve actual Root/Motor load return and prove bending/seat/tool/assembly, not ideal coupon.'),C=dict(mechanism='Source-dimensional standard bearing washer/spacer connector stack',decision='NEXT_SOURCE_AND_GEOMETRY_ALTERNATIVE',blocker='New stack may consume1.3mm tip reserve; head/core/engagement/installation bounds not supplied.'),next_task_id=NEXT,next_mechanism=nextmechanism))
parent=rd(B/'models/primary_system_gate_state86_ground_transfer.json');ids=[q['id'] for q in parent['gates']];assert len(ids)==22
affected=['continuous_load_path','root_palm_strength','numerical_convergence','housing_shoulder_retention','qualified_worst_case','cad_model_match','changed_stage1_revalidation','static_dynamic_consistency','coupling_capacity','motor_alignment_reactions']
gates=[]
for old in parent['gates']:
 g=dict(old);g['status']='UNQUALIFIED'
 if g['id'] in affected:g.update(reason=g['reason']+' Cycle87 actual full-body zero/preload and separated contact/pressure/bulk contrasts plus finite M5 seat/envelope audit. No actual preload, thread capacity, mesh/time or wholeproduct qualification.',evidence=g.get('evidence',[])+[ref(O/'spatial_comparison.json'),ref(V/'primaryP1_connector87/summary.json')])
 gates.append(g)
G=B/'models/primary_system_gate_state87_seat_connector.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_FINITE_SEAT_CONNECTOR_CONTRAST',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state86_ground_transfer.json'),criteria=parent['criteria'],criteria_unchanged=True,newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json'
put(summary,dict(status='ACTUAL_SAME_P1_FINITE_SEAT_ZERO_SHORTENING_AND_SEPARATED_SPATIAL_CONTRASTS_ALL22_UNQUALIFIED',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,parts=90,product_parts=72,test_fixture_parts=18,actual_changed_CAD=[],unchanged_actual_part_STEPs=90,actual_product_results=results,independent_audits=audits,actual_full_product_equilibria=0,physical_fixed_DOF=0,spatial_comparison=ref(O/'spatial_comparison.json'),failures=ref(O/'failures.json'),mechanism_review=ref(O/'mechanism_review.json'),system_gate_state=ref(G),accepted_finite_conditional_references_h6_n4=4,independent_static_work=ref(V/'primaryP1_groundwork87_h6n4/summary.json'),partial_h4=ref(V/'primaryP1_groundpartial87_h4/summary.json'),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,installed_preload_N=None,source_minimum_bolt_strength_MPa=None,global_energy_qualified=False,time_convergence_qualified=False,mesh_convergence_qualified=False,whole_system_release=False,SOFA_runs=0,hardware_status='NOT_MEASURED',executions=executions,execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),timeouts=sum(q['timeout'] for q in executions),STOP_events=sum(q['STOP'] for q in executions),all_owned_children_reaped=True,RUNNING_tasks=0,source_pins_verified=True,producer=ref(Path(__file__)),next_task_id=NEXT,next_mechanism=nextmechanism))
for filename in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 state=rd(B/filename);state.update(status='PRIMARY_P1_FINITE_SEAT_CONNECTOR_SPATIAL_CONTRAST_ALL22_UNQUALIFIED',latest_cycle=87,selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle_summary=ref(summary),latest_evidence=results,current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism,historical_previous_state=ref(O/('prior_'+str(B/filename).replace('/','__'))))
 if filename=='CURRENT_CANDIDATE.json':state['primary_state']=ref(B/'PRIMARY_PRODUCT.json')
 put(B/filename,state)
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_P1_FINITE_SEAT_CONNECTOR_CONTRAST_ALL22_UNQUALIFIED',system_gate_state=ref(G),gates=gates,qualified_stage2_gate_count=0,latest_actual_product_validation=ref(summary));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='ACTUAL_PRODUCT_VALIDATION_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='Actual full-body finitecontact contrasts and physical CAD seat/envelope/source audit; all failures retained, no system gate PASS.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2530,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED; actualcomplete90bodyoperatingequilibria0','Finitecontact and separated spatial failures preserved; no time/globalenergy qualification','SourceA2bolt propertyclass/trueengagement/head/nut/locking/installedpreload unbounded','Root/Motor/host actual joint laws and fullstroke/duty/protectedpeak/physicalmass/final3Finger open'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=cr,latest_cycle=ref(summary),latest_cycle87_summary=ref(summary),whole_system_release=False);put(B/'INTEGRATED_TASKS.json',queue)
put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEactualP1; all failures preserved; NoStage3.'))
brief=[dict(run=k,case=q['case'],gap_mm=q['minimum_finite_gap_mm'],accepted=q['accepted_conditional_reference']) for k,v in runs.items() for q in v['rows']]
text=f'''# P1 actual finite seat and source connector contrast — cycle87, 2026-11-28

Start actual HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary remains **primaryP1_threadreserve84a**,90parts:72product/18fixture,
separate from failed AO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Actual definition `{cr['path']}` SHA256 `{cr['SHA256']}`.
Changed CAD: none; all90 actual input STEP hashes verified unchanged.
ACTUAL_PRODUCT_VALIDATION of actual full Mount AND fixture, not coupons.
Replaceable cartridge/distal PET sliding/3Finger/jamming preserved.

Fresh bounded finitecontact exchanges test6/20degree local sourcecuts with0/100N
free-shortening references, separate2/1mm contact buckets, pressure n2/n4 and
bulk h6/h4. All20/64 original pressure ports retained. No fixed physicalmeshDOF.
Independent saved-field force/elementenergy/worldwrench and exact finiteBRep
overlay audits retained, including rejected branches. Independent h6/n4 audit accepts all4 conditionalreferences; maximumelementforce
residual3.284e-9N. Staticbody+spring+rest-shortening workreproduces4/4.
This is NOT globalproductenergy, realjointcapacity or22gatePASS.
Exact gaps/acceptance:
`{json.dumps(brief,separators=(',',':'))}`.
h4/n4 finerbulk attempt exhausted4GiB on151MiB43572x454 array after6saved
exchanges; originalfailure retained, no retry/limitincrease/finalfield.
See `{O/'spatial_comparison.json'}`: scalar agreement is not finitecontact,
bulk mesh1percent or time.1percent qualification. Failed branches gain no credit.
Actual geometry/fullbody elastic references retain typical69/200GPa materials,
Root/Motor/host Neumanncuts and conditionalM5 springs; no installedpreload bounds.

Fresh actual four M5head/Mount and nut/fixture finite seat areas/centroids,
14mm grip, nominal4.7mm smooth envelope overlap and1.3mm tail reserve measured.
Source screw20mm fullthread/A2 and nut4.4–4.7mm/A4-70 identities rechecked.
Envelope overlap/pitch is NOT effective load-bearing thread engagement.
Bolt strengthclass, end incomplete threads, head/core/nut elasticity, installation
friction/preload/locking/process uncertainty remain open. No capacity inferred.
Initial parameterized variable shadowing bug and all physical/numerical FAILs
are preserved with copied source and execution logs; corrected script is87b.
Copied producer h6-only limitation wording is superseded for identification by
hashed base/operator inputs and explicit spatial comparison; criteria unchanged.

Newly qualified system gates0. All22 UNQUALIFIED: {', '.join(ids)}.
Completeactual90bodyequilibria0. Actual6/20local torque/current remain conditional;
fullstroke/duty/protectedpeak/physicalmass/selfgravity/host/source/process,
globalenergy and finalsame-revision3Finger unqualified. HardwareNOT_MEASURED.
NoStage3. No prior evidence changed; sourcepins unchanged.

Result `{summary}`; failures `{O/'failures.json'}`.
Executed{len(executions)} bounded4GiB/420s children, total{sum(q['elapsed_s'] for q in executions):.6f}s;
timeouts{sum(q['timeout'] for q in executions)}, STOPevents{sum(q['STOP'] for q in executions)}.
Allownedchildrenreaped; RUNNINGtasks0. No git add/commit/push/historyrewrite,
deletion/SDK/criteria/security/manager changes/subagents/recursive launches,
hardware/purchase/credentials/providerselection. Original user files preserved.
Managercheckpoint87 is sole original manifest baseline. Supervisor saves bytes.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact save request `runtime/goal_authorized_20261127_7/save_request87.json`.
Read-only preflight and final seal verification mandatory before handoff.

---

'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+p.read_text())
assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']));files=[ref(p) for p in sorted(actual)];assert all(Path(q['path']).stat().st_size<=50*1024**2 for q in files)
res=[ref(summary),ref(V/'primaryP1_connector87/summary.json')]+[a['summary'] for a in audits];assert all(q in files for q in res)
put(R/'save_request87.json',dict(expected_HEAD=HEAD,message='Stage2 P1: finite seat zero/preload and separated spatial contrasts, actual M5 seats; all22 unqualified',files=files,results=res,engineering_progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,mechanism='Actual full P1 Mount/fixture finitecontact zero/preload and separated contact/pressure/bulk contrasts; independently verified saved fields and source-dimensional real M5 seat/engagement-envelope audit',system_gate_ids=affected,actual_change_files=sorted(p for p in actual if '/scripts/' in p),candidate_reference=cr,next_task_id=NEXT,strategy_change=True)))
print(json.dumps(dict(files=len(files),results=len(res),executions=len(executions),all22_unqualified=True,next_task_id=NEXT)))
