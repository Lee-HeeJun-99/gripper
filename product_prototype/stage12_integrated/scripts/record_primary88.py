"""Exact cycle88 design/evidence record; no Git writes."""
import json,hashlib,subprocess,shutil
from pathlib import Path
import numpy as np
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle88_record'
HEAD='551cbd257e827c1ed82ea57bbd436d61ca2d999f';TASK='goal_primary_threadreserve84a_ground_seat_architecture_and_real_connector88';NEXT='goal_primary_groundlands88c_real_clamp_interval_and_load_envelope89'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=Path(p);return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
def names(*args):return set(subprocess.check_output(['git',*args,'-z']).decode().split('\0'))-{''}
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
ledger=rd(R/'ledger.json');assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
checkpoint=rd(R/'checkpoint_before88.json');assert checkpoint['HEAD']==HEAD
cr=ref(B/'cad/exports/primaryP1_groundlands88c/definition.json');D=rd(cr['path']);assert all(ref(q['path'])==q for q in D['part_references'].values())
executions=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary88_*_execution/execution.json'))]
assert len(executions)==len(list(V.glob('primary88_*_execution/plan.json'))) and all(q['reaped'] for q in executions)
queue=rd(B/'INTEGRATED_TASKS.json');assert not any(q.get('status')=='RUNNING' for q in queue['tasks']);selected=next(q for q in queue['tasks'] if q['id']==TASK)
O.mkdir();statepaths=[B/x for x in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','CANDIDATE_RELEASE_STATUS.json','NEXT_TASK.json','INTEGRATED_TASKS.json','CHECKPOINT.md']]+[Path(p) for p in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']]
for p in statepaths:shutil.copyfile(p,O/('prior_'+str(p).replace('/','__')))
results=[ref(B/'cad/exports/primaryP1_groundlands88c/summary.json')]+[ref(p) for p in sorted(V.glob('primaryP1_*88*/summary.json'))]
assert rd(V/'primaryP1_groundfiniteaudit88/summary.json')['accepted_references']==4
assert rd(V/'primaryP1_groundwork88/summary.json')['accepted_references']==4
finite=rd(V/'primaryP1_groundfinite88_h6n2/rows.json');geo=rd(V/'primaryP1_groundgeometry88b/summary.json');audits=rd(V/'primaryP1_groundfiniteaudit88/audits.json')
comparisons=[]
for tag in ['primaryP1_groundfinite88_h4n2']:
 p=V/tag/'rows.json'
 if p.exists():
  fine={q['case']:q for q in rd(p)}
  for a in finite:
   b=fine[a['case']];metrics=dict(total_energy=abs(a['total_strain_energy_Nmm']-b['total_strain_energy_Nmm'])/abs(b['total_strain_energy_Nmm']),bolt_force=float(np.linalg.norm(np.array(a['bolt_tension_N'])-b['bolt_tension_N'])/np.linalg.norm(b['bolt_tension_N'])))
   comparisons.append(dict(case=a['case'],coarse=ref(V/'primaryP1_groundfinite88_h6n2/summary.json'),fine=ref(V/tag/'summary.json'),relative_differences=metrics,both_producer_finite_admissible=a['accepted_conditional_reference'] and b['accepted_conditional_reference'],one_percent_scalar_check=all(x<=.01 for x in metrics.values()),mesh_qualified=False,reason='Single adjacent spatial pair is not full separated contact/pressure/bulk or base-to-finest certification.'))
put(O/'spatial_comparison.json',dict(mesh_relative_limit=.01,time_relative_limit=.001,comparisons=comparisons,mesh_qualified=False,time_qualified=False))
failures=dict(executions=[q for q in executions if q['exit_code'] or q['timeout'] or q['STOP']],initial_path_failures='88/88b producer path indexing errors before solids; original source/log/output folders retained. Corrected88c makes actual solids.',incorrect_ideal_land_formula='Independent geometry88 rejected fullannulus area357.356164mm2. Originalproduct edge clips one land to67.228387mm2. Separate88b audit intersects each originalsharedface with radius6disk and independently matches335.245510mm2. Originalfailedaudit retained; no solid/result overwritten.',base_averaged_contact='New h6/n2 average-gap cases do not certify finitefaces; independent original8case finitegap FAIL retained.',history=ref(V/'primary_cycle87_record/failures.json'),new_failed_finite_rows=[q for q in finite if not q['accepted_conditional_reference']])
failures['all_base_rows']={p.parent.name:rd(p) for p in sorted(V.glob('primaryP1_groundcompliant88*/rows.json'))}
failures['all_new_finite_rejections']={p.parent.name:[q for q in rd(p) if not q['accepted_conditional_reference']] for p in sorted(V.glob('primaryP1_groundfinite88*/rows.json'))}
put(O/'failures.json',failures)
nextmechanism=('Continue SAME primaryP1_groundlands88c90parts,72product18fixture. Four integral ground lands are now realSTEP; product89STEPs unchanged. Preserve clipped67.228mm2land, actual14.9796/20mm2keyfaces and .5mmrelief; do not call fourfullannuli or reuse broadseatoperators. Next close a source-backed REAL M5 clamp interval on this exact14mmgrip: choose a standard property-class/length/locking installation with verified head/nut/core and effective incomplete-thread engagement; compare minimumclamp to measured-model lift/slip demand and maximumclamp to finitearea bearing/key/fixture strength. No nominalA2=propertyclass or100Nreference=installedpreload. If currentstandard length cannot furnish certifiable engagement, implement ONE actual same-P1 standardstack CAD change and recheck tools/insertion/loads. Use h6finite saved fields and h4contrast without granting meshPASS; avoid another unchanged point-exchange retag. Carry local6/20 torque/current to source-backed fullstroke speed/duty/protectedpeak as independent mandatory gate evidence. Root/Motor/host signedcuts must become justified jointlaws before continuous_load_path. Material/process/flatness, complete90bodyoperation, physicalmass/selfgravity, separatedmesh1percent/time.1percent/globalenergy and final3Finger remain open. NoStage3.')
put(O/'mechanism_review.json',dict(status='ONE_PRIMARY_DESIGN_EVOLUTION_NOT_RELEASE',externally_blocked=False,selected='B',A=dict(mechanism='Retain broad originalseat',decision='NOT_SELECTED',reason='Cycle87 finitepoint/pressure sensitivity and h4n4 memoryfailure do not establish bulkconvergence or realclamp law.',evidence=ref(V/'primary_cycle87_record/summary.json')),B=dict(mechanism='Four actual integral bolt-adjacent lands, .5mm open seat relief',decision='IMPLEMENTED_SAME_PRIMARY',candidate=cr,geometry_audit=ref(V/'primaryP1_groundgeometry88b/summary.json'),finite_audit=ref(V/'primaryP1_groundfiniteaudit88/summary.json'),tradeoff='Seat335.2455vs5566.1338mm2; shorter2.5mm keys; less distributed contact but higher local pressure and realprocess/flatness sensitivity. No capacitycredit.'),C=dict(mechanism='Standard washer/rigidspacer stack',decision='NOT_SELECTED',reason='Additional stack consumes nominal1.3mm M5tipreserve; no source-dimensional stack/incomplete-thread/process bounds yet. Integral lands preserve existing14mmgrip and all standardpartidentities.'),source_reuse=ref(V/'primaryP1_connector87/sources.json'),next_task_id=NEXT,next_mechanism=nextmechanism))
parent=rd(B/'models/primary_system_gate_state87_seat_connector.json');ids=[q['id'] for q in parent['gates']];assert len(ids)==22
affected=['continuous_load_path','root_palm_strength','numerical_convergence','housing_shoulder_retention','qualified_worst_case','cad_model_match','changed_stage1_revalidation','static_dynamic_consistency','motor_alignment_reactions']
gates=[]
for old in parent['gates']:
 g=dict(old);g['status']='UNQUALIFIED'
 if g['id'] in affected:g.update(reason=g['reason']+' Cycle88 new integral fourland fixture invalidates broadseat fixture applicability. Actual90part assembly and fulltwo-body finiteconditional checks only; no sourceclamp/capacity/process/mesh/time/wholeproductPASS.',evidence=g.get('evidence',[])+[ref(V/'primaryP1_groundgeometry88b/summary.json'),ref(V/'primaryP1_groundfiniteaudit88/summary.json'),ref(O/'spatial_comparison.json')])
 gates.append(g)
G=B/'models/primary_system_gate_state88_groundlands.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_FOUR_LAND_DESIGN',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state87_seat_connector.json'),criteria=parent['criteria'],criteria_unchanged=True,newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json';put(summary,dict(status='ACTUAL_P1_FOUR_INTEGRAL_GROUND_LANDS_CAD_AND_FULL_BODY_LOAD_VALIDATION_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,parts=90,product_parts=72,test_fixture_parts=18,actual_changed_CAD=D['changed_CAD_files'],unchanged_actual_part_STEPs=89,actual_product_results=results,geometry_checks=D['checks'],independent_geometry_checks=geo['checks'],seat_area_mm2=geo['new_seat_area_mm2'],key_faces=D['key_faces'],finite_conditional_references=finite,independent_audit=ref(V/'primaryP1_groundfiniteaudit88/summary.json'),static_work=ref(V/'primaryP1_groundwork88/summary.json'),actual_mechanism_sixwrench_and_stress_requirements=ref(V/'primaryP1_landrequirements88/summary.json'),spatial_comparison=ref(O/'spatial_comparison.json'),failures=ref(O/'failures.json'),mechanism_review=ref(O/'mechanism_review.json'),system_gate_state=ref(G),actual_complete90body_equilibria=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,installed_preload_N=None,source_minimum_bolt_strength_MPa=None,physical_fixed_DOF=0,mesh_qualified=False,time_qualified=False,global_energy_qualified=False,whole_system_release=False,SOFA_runs=0,hardware_status='NOT_MEASURED',executions=executions,execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),timeouts=sum(q['timeout'] for q in executions),STOP_events=sum(q['STOP'] for q in executions),all_owned_children_reaped=True,RUNNING_tasks=0,source_pins_verified=True,producer=ref(Path(__file__)),next_task_id=NEXT,next_mechanism=nextmechanism))
for filename in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 state=rd(B/filename);state.update(status='PRIMARY_P1_FOUR_GROUND_LANDS_IMPLEMENTED_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],product_fixture_exports=D['exports'],latest_cycle=88,selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle_summary=ref(summary),latest_evidence=results,current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism,historical_previous_state=ref(O/('prior_'+str(B/filename).replace('/','__'))),physical_model='ONE90partP1groundlands88c72product18fixture. Actualintegral4landfixture/.5mmrelief,89unchangedSTEPs. FullMount/fixturefloatingelasticity; conditionalconnector/material/sourcecuts, no22gatePASS.',historical_evidence_applicability='Old broadseat fixture elasticity/contact/mesh/strength outputs do not qualify newrelievedfixture. Product89STEPs retain identity only; all previousFAILs immutable.',load_BC='Actual6/20n32Fingerlocalcuts;Root/Motor/host signedNeumannresultants, nofixedphysicalDOF. All12bodyworldbalance with .1mmkeytakeup; M5As14.2E200GPaL14/28and0/100Nfreeshorteningreferences only. Installedclamp/jointstrength/full90bodyoperation unknown.')
 if filename=='CURRENT_CANDIDATE.json':state['primary_state']=ref(B/'PRIMARY_PRODUCT.json')
 put(B/filename,state)
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_FOUR_GROUND_LANDS_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,system_gate_state=ref(G),gates=gates,qualified_stage2_gate_count=0,latest_actual_product_validation=ref(summary),official_gate_audit=ref(V/'primaryP1_release88/summary.json'));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='DESIGN_IMPLEMENTED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='OneactualfixtureCADmechanism implemented and actualfullbodyloads independentlychecked; noqualifiedsystemgate.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2540,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;actualcomplete90bodyequilibria0','M5realpropertyclass/engagement/head/nut/preload/locking/process unbounded','Newlandprocess/flatness,smallerkeyarea,spatial/time/globalenergy notqualified','Root/Motor/hostrealjoints/fullstroke/duty/protectedpeak/mass/final3Finger open'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=cr,latest_cycle=ref(summary),latest_cycle88_summary=ref(summary),whole_system_release=False);put(B/'INTEGRATED_TASKS.json',queue)
put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEactualP1;allfailurespreserved;NoStage3.'))
brief=[dict(case=q['case'],bolt_tension_N=q['bolt_tension_N'],gap_mm=q['minimum_finite_gap_mm'],accepted=q['accepted_conditional_reference']) for q in finite]
text=f'''# P1 four integral ground lands — cycle88, 2026-11-28

Actual starting HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary evolves to **{D['revision']}**,90parts:72product/18fixture,
separate from failed AO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Definition `{cr['path']}` SHA256 `{cr['SHA256']}`.
Actual changed CAD: BENCH_SUPPORT.step and.stl plus actual90part assembly,
separate product/fixture exports and BOMs.89partSTEPs unchanged.
Fixture open face relief .5mm leaves four integral radius6 bolt-adjacent lands.
Retained cartridge,distal PET sliding,3Finger/jamming interfaces unchanged.
Root/Motor datums,14mm M5grip and all standardpartidentities preserved.
Two positive keys retain2.5mm versus3mm engagement; actual +X takeup faces
14.979619/20mm2. No equivalence/strength credit for reduced keyareas.

A/B/C actual mechanism review selects B: broadseat did not resolve spatial
qualification; washer/spacer adds engagement risk against1.3mm nominaltipreserve.
Independent STEP audit matches actual landarea335.245510mm2 from old5566.133756.
One land is clipped to67.228387mm2 by original productgeometry; three89.339041.
First idealfullannulus audit FAIL retained, corrected independent oldsharedface
intersection proves actualgeometry. Two initial pathTypeErrors retained before
solids. All finalCAD valid/single,90assembly count,changedpair interference and
7sampled insertionposes pass locally; continuous sweep/tools/process NOTcertified.

Actual fresh fullMount/fixture h6n2 uses3281/6190nodes and9561/21100tetra.
Eight averagegap material/axialspring references retainFAILs; independentfinite
surfaceaudit rejects all8. New exactfinitepairedpoint exchange retains28original
ports, reaches240ports in6exchanges. Independent force/elementenergy/worldwrench,
finiteBRep overlay and rest-shorteningstaticwork verify4/4 conditionalreferences:
`{json.dumps(brief,separators=(',',':'))}`.
This is actualtwofullbody loadvalidation, not idealcoupon orcomplete90bodyPASS.
Typical69/200GPa;M5As14.2E200GPaL14/28and0/100Nfreeshortening remainconditional.
Root/Motor/host signedNeumanncuts remainopenjointlaws. Finitepointforces can be
locallysingular; no supportedstrength,realpreload,globalenergy ormesh/timePASS.
Independent land/key/bolt sixwrench reconstruction and actualmeanpressure/nominal
M5stress requirements saved in primaryP1_landrequirements88; noallowables inferred.
Centered335.245510mm2 area differs from .1mm takeup333.045631mm2; both explicit.
Fresh h4n2 exchange282ports/7exchanges: producer2/4accepted; two100Nreferences
failoriginalaveragegap/complementarity,20deg alsofinitegap-1.040979e-9mm.
Independenth4audit3/4finitegeometryreferences doesNOToverride producerfailures.
Fresh bulkcontrast evidence: `{O/'spatial_comparison.json'}`; all failures saved.

Newlyqualifiedsystemgates0. All22UNQUALIFIED: {', '.join(ids)}.
Complete90bodyoperatingequilibria0. NoStage3; hardwareNOT_MEASURED.
Result `{summary}`; failures `{O/'failures.json'}`.
Executed{len(executions)} bounded4GiB/420s children, total{sum(q['elapsed_s'] for q in executions):.6f}s;
timeouts{sum(q['timeout'] for q in executions)}, STOPevents{sum(q['STOP'] for q in executions)}.
Allownedchildrenreaped;RUNNINGtasks0. Sourcepinsverifiedunchanged.
No gitadd/commit/push/historyrewrite/deletion/SDK/criteria/manager/security
changes/subagents/recursivelaunches/hardware/purchase/credentials/providerselection.
Originaluserfiles and historicalfailures preserved. Supervisor saves exactbytes.
Managercheckpoint88 is originalbaseline. Save request `runtime/goal_authorized_20261127_7/save_request88.json`.

Concrete NEXT `{NEXT}`: {nextmechanism}

---

'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+p.read_text())
assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']));files=[ref(p) for p in sorted(actual)];assert all(Path(q['path']).stat().st_size<=50*1024**2 for q in files)
res=[ref(summary),ref(B/'cad/exports/primaryP1_groundlands88c/summary.json'),ref(V/'primaryP1_groundfiniteaudit88/summary.json')];assert all(q in files for q in res)
put(R/'save_request88.json',dict(expected_HEAD=HEAD,message='Stage2 P1: implement four integral ground lands; verify actual assembly and full-body load references; all22 unqualified',files=files,results=res,engineering_progress=dict(category='DESIGN_CHANGE',task_id=TASK,mechanism='Actual same-P1 integral four bolt-adjacent bearing lands with .5mm relieved fixture seat, preserved product/datums/M5grip and two positive keys; independently verified actual90partCAD and fullbodyfinite load references',system_gate_ids=affected,actual_change_files=[q['path'] for q in D['changed_CAD_files']]+[str(B/'cad/exports/primaryP1_groundlands88c/ASSEMBLY.step')],candidate_reference=cr,next_task_id=NEXT,strategy_change=True)))
print(json.dumps(dict(files=len(files),results=len(res),executions=len(executions),all22_unqualified=True,next_task_id=NEXT)))
