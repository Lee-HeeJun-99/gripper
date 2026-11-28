"""Freeze actual P1 cycle90 engineering evidence and complete Supervisor manifest.
No Git write, policy/source-pin modification or physical approval.
"""
import json,hashlib,subprocess,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle90_record'
HEAD='db3e3af43ff8be65b889194bad91470321e8064e';TASK='goal_primary_standardclamp89b_direct_clamp_indicator_and_fullstroke90';NEXT='goal_primary_indicator90a_coupled_stack_compliance_and_terminal_contact91'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):return dict(path=str(p),SHA256=hashlib.sha256(Path(p).read_bytes()).hexdigest())
def names(*args):return set(subprocess.check_output(['git',*args,'-z']).decode().split('\0'))-{''}
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
ledger=rd(R/'ledger.json');assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items());checkpoint=rd(R/'checkpoint_before90.json');assert checkpoint['HEAD']==HEAD
cp=B/'cad/exports/primaryP1_indicator90a/definition.json';cr=ref(cp);D=rd(cp);assert len(D['part_references'])==102 and all(ref(q['path'])==q for q in D['part_references'].values())
plans=sorted(V.glob('primary90_*_execution/plan.json'));executions=[dict(reference=ref(p.parent/'execution.json'),**rd(p.parent/'execution.json')) for p in plans];assert all(q['reaped'] for q in executions)
assert not any(q.get('status')=='RUNNING' for q in rd(B/'INTEGRATED_TASKS.json')['tasks'])
for p in map(Path,['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']):shutil.copyfile(p,O/('prior_'+str(p).replace('/','__')))
# Preserve and explicitly reject both the setup failure and superseded scalar.
failedsource=V/'primary90_motion10_execution/failed_source.py';assert ref(failedsource)['SHA256']==rd(V/'primary90_motion10_execution/plan.json')['source']['SHA256']
put(O/'failures.json',dict(status='ACTUAL_FAILURES_AND_SUPERSEDED_VALUE_PRESERVED',syntax_setup_failure=dict(execution=ref(V/'primary90_motion10_execution/execution.json'),exact_source=ref(failedsource),cause='Invalid starred subscript in np.r_ seed construction. Corrected to np.concatenate; new unique10btrial, original log/source retained.'),superseded_scalar=dict(original=ref(V/'primaryP1_stackaudit90/summary.json'),corrected=ref(V/'primaryP1_stackaudit90b/summary.json'),cause='Unverified tangent constant672.1978 corrected to explicit derivative of normalized DINshape,658.727309N/mm. Neither scalar is a calibrated installed joint law; original retained and never used for capacity.'),rejected_26degree_producer=ref(V/'primaryP1_motion90_26n32/summary.json'),rejected_26degree_independent_audit=ref(V/'primaryP1_motionaudit90_26n32/summary.json'),rejected_protection=ref(V/'primaryP1_driveprotection90/protection.json'),release_rejection=ref(V/'primaryP1_release90/summary.json'),all_nonzero_executions=[q for q in executions if q['exit_code']!=0],historical_failures=ref(V/'primary_cycle89_record/failures.json'),interpretation='Equation convergence is not physical feasibility. No failed pose/candidate performance or capacity credit. Earlier positiveclamp force/nonnegative/sixwrench FAILs remain immutable and inapplicable to new nonlinear spring operators.'))
put(O/'mechanism_review.json',dict(status='SAME_PRIMARY_ACTUAL_INDICATOR_STACK_IMPLEMENTED_NOT_RELEASE',externally_blocked=False,selected='B',A=dict(mechanism='Existing torque-onlyM5x25/DIN982stack',decision='NOT_SELECTED',blockers=['Unknown thread/seat friction and nylon runon/settling do not define installedclamp.']),B=dict(mechanism='StandardDSC10x5.2x0.4BR spring plus two hardenedgroundseatdesigns perport and standardM5x30',decision='IMPLEMENTED_SAME_P1',candidate_reference=cr,tradeoff='12net additionalproductparts; actual16changed/newsolids. Nonlinearseriescompliance replaces old bolt-onlylaw. Finite reference force193.325..261.25N is not calibrated installed interval; seatmaterial/process and realgeometry/rimcontact capacity open.'),C=dict(mechanism='Positive mechanical shoulder/keys and separation retention with lowpreload',decision='RETAIN_EXISTING_KEYS_BUT_NOT_SUBSTITUTE_FOR_CLAMP',blockers=['Existing2.5mmkeys and fourgroundlands remain. Positive keys alone do not bound lift, lostseat/freeplay or all6reactioncomponents; hardtie would remove real compliance.']),source_review=ref(O/'source_review.json'),installed_clamp_qualified_interval_N=None,protection_choice='DRV8833unmodified carrier is not installedprotection; even modifiedresistoralternative fails conditionalcurrentwindow before blanking/thermal qualification.',next_task_id=NEXT))
resultnames=['primaryP1_stackaudit90b','primaryP1_stackpath90','primaryP1_rigidpath90','primaryP1_motion90_10bn32','primaryP1_motion90_14n32','primaryP1_motion90_26n32','primaryP1_motionaudit90_10n32','primaryP1_motionaudit90_14n32','primaryP1_motionaudit90_26n32','primaryP1_driveprotection90','primaryP1_installation90','primaryP1_release90'];results=[ref(cp.parent/'summary.json')]+[ref(V/n/'summary.json') for n in resultnames]
a10=rd(V/'primaryP1_motionaudit90_10n32/audits.json')[0];a14=rd(V/'primaryP1_motionaudit90_14n32/audits.json')[0];a26=rd(V/'primaryP1_motionaudit90_26n32/audits.json')[0];assert a10['accepted_local_branch'] and a14['accepted_local_branch'] and not a26['accepted_local_branch'];assert all(D['checks'].values());stack=rd(V/'primaryP1_stackaudit90b/rows.json');drive=rd(V/'primaryP1_driveprotection90/rows.json');protection=rd(V/'primaryP1_driveprotection90/protection.json');r26=rd(V/'primaryP1_motion90_26n32/cases.json')[0]
parentgate=B/'models/primary_system_gate_state89_standardclamp.json';parent=rd(parentgate);ids=[g['id'] for g in parent['gates']];assert len(ids)==22
affected=['cad_model_match','changed_stage1_revalidation','continuous_load_path','root_palm_strength','housing_shoulder_retention','qualified_worst_case','numerical_convergence','motor_alignment_reactions','motor_running_torque_speed','overload_protection','static_dynamic_consistency','tendon_force_stroke','tendon_stiffness_strength','terminal_retention']
gates=[]
for old in parent['gates']:
 g=dict(old);g['status']='UNQUALIFIED';g['reason']+=' Cycle90 sameP1 now102parts84product18fixture,86STEPsunchanged. Four realstandard conicalspringstacks andM5x30 CAD; nominalgeometry passes, calibratedretainedclamp/seatprocess/capacity unqualified. New10/14localbranches independentlyaccepted,26failsoriginalgap/BRep; notfull102bodyoperation. SourceDRV8833conditionaltripwindowincompatible. ActualRoot/Motor/hostlaws,mesh1percent/time.1percent/globalenergy/selfgravity/mass/final3Finger remainopen.'
 if g['id'] in affected:g['evidence']=g.get('evidence',[])+[ref(V/'primaryP1_stackaudit90b/summary.json'),ref(V/'primaryP1_motionaudit90_26n32/summary.json'),ref(V/'primaryP1_driveprotection90/summary.json')]
 gates.append(g)
G=B/'models/primary_system_gate_state90_indicator.json';put(G,dict(status='ALL22_UNQUALIFIED_REAL_INDICATOR_STACK_DESIGN_AND_PATH_VALIDATION',candidate=cr,predecessor=ref(parentgate),criteria=parent['criteria'],criteria_unchanged=True,newly_qualified_system_gates=[],gates=gates))
nextmechanism=('Continue ONE primaryP1_indicator90a102parts84product18fixture. Preserve currentM5x30/DIN982nuts,fourDSC10x5.2x0.4BR and eightseatdesigns,7.0mmfree/7.225mmnominalcompressedtipreserve,86unchangedSTEPs,existingcartridge/distalsliding/3Finger/jamming. First replace oldgroundbolt-onlyoperator with justifiedseriesbolt/nonlineardiscseatlaw on the actualMount/fixture using existingmodels and unchangedforce/nonnegative/sixwrenchchecks; source75percent193.325..261.25N is only a reference, never installedclamp. Boundrealground/hardenedseatbearing,bending,guidance/flatness/locking/effectiveendthread and define individualwhole-stack calibration/error/settling acceptance without inventinghardwaredata. Oldpositiveclampfields are rejected andnotreusable. Independently continue loadedfullstroke from newaccepted10/14 and historical6/20:26nowfailsdensegap-1.573843694e-6m atmaterial.085338m and independentBRep. Use existingmaterial-owned contact features to add the actuallyneeded interfacecontactactive mechanism or change realTerminalsupportgeometry; retainalloriginalinequalities,virtualwork and independentforce/BRepchecks. No newgeneralsolver or simplyanotheranglescan. DRV8833source.160..240Vtrip cannot simultaneously clear current.367019A and respect general.4A evenzerotolerance:Rs<=.435945 versus>=.6ohm; do notinstall/claimcap. Evaluate tightercalibrated sensing or source-backedmechanicalcap with realblanking/inductance/thermal/transientenergybounds; fullrunningcurve/duty remainsopen. ActualRoot/Motor/hostjointlaws and all22originalgates/mesh1percent/time.1percent/globalenergy/mass/selfgravity/final3Finger required;NoStage3.')
summary=O/'summary.json';put(summary,dict(status='ACTUAL_P1_INDICATOR_STACK_CAD_AND_NEW_LOADED_PATH_VALIDATION_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,parts=102,product_parts=84,test_fixture_parts=18,actual_changed_CAD=D['changed_CAD_files'],unchanged_actual_part_STEPs=86,actual_product_results=results,actual_geometry_checks=D['checks'],independent_stack=ref(V/'primaryP1_stackaudit90b/summary.json'),sampled_free_loaded_stack=ref(V/'primaryP1_stackpath90/summary.json'),actual_rigid_fullstroke_samples=ref(V/'primaryP1_rigidpath90/summary.json'),new_independent_local_load_acceptance=[dict(command_deg=a['command_deg'],accepted=a['accepted_local_branch'],force_N=a['independent_force_N'],Jacobian_error_m=a['primitive_Jacobian_error_m'],minimum_gap_m=a['minimum_dense_gap_m'],BRep_intersections=len(a['BRep_intersections'])) for a in [a10,a14,a26]],source_review=ref(O/'source_review.json'),installation_design=ref(V/'primaryP1_installation90/summary.json'),protection=ref(V/'primaryP1_driveprotection90/protection.json'),failures=ref(O/'failures.json'),mechanism_review=ref(O/'mechanism_review.json'),system_gate_state=ref(G),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,qualified_system_gates=0,required_system_gates=22,accepted_complete_product_equilibria=0,whole_system_release=False,stage3_authorized=False,hardware_status='NOT_MEASURED',executions=executions,analysis_child_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),timeouts=sum(q['timeout'] for q in executions),STOP_events=sum(q['STOP'] for q in executions),all_owned_children_reaped=True,running_tasks=0,actual_next_task_id=NEXT,next_mechanism=nextmechanism,solved_local=['Actual102partnominalCAD/allpairintersections0,86originalSTEPidentities; separate84product/18fixtureCAD/BOM.','M5x30nominalprojection7.225mm andfourstandardconicalspring/twoseatstacks perport; independentpressurefootprint/feelerprobes verified; fourfree-to-loadheights clear.','13rigidcable/rotor0..60samples clear with constantcablevolume, notloadedcontinuouspath.','Fresh10/14n32local loadstates independentlyaccepted underoriginalchecks;26failurepreserved.','SourceDRV8833conditionalcurrentwindow incompatibility numerically established; nofakeprotection.'],remaining=['All22systemgatesunqualified; installedretainedclamp and physicalseatmaterial/process/guide/edgepressure/strength unknown.','Noacceptedcomplete102bodyequilibrium or continuousloaded0..60path;26contacttransition failure.','Actualsourceguaranteedrunning/duty/protectedpeak andRoot/Motor/hostjointlaws open.','Fullmesh1percent/time.1percent/globalenergy/physicalmass/selfgravity/final3Finger absent.']))
primary=dict(status='PRIMARY_P1_ACTUAL_INDICATOR_STACK_IMPLEMENTED_ALL22_UNQUALIFIED',primary_id='P1',primary_product=True,revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,parts=102,product_parts=84,test_fixture_parts=18,actual_part_references=D['part_references'],exports=D['exports'],BOM=D['BOM'],actual_changed_CAD=D['changed_CAD_files'],latest_cycle90_summary=ref(summary),current_evidence=results,historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),previous_AO_preserved=True,adopted_reference='revAA_heel_relief2 unchanged',official_baseline_unchanged=True,working_design_selected=True,integrated_release_adopted=False,physical_model='SameP1 Motor->Drum->Tendon->Finger->Root->Mount->fixture->externalplate. Actualspringstacks alterinstalledjoint compliance; no tie/fixedobject substitute. No fullproduct equilibrium.',load_BC='New10/14degrees locallyadmissible loadedFinger/PETidealRoot/rigidTerminal/cornerstate only. Hypothetical100g/3gravityshare andmu.4 retained. ActualMount/fixture/spring/Root/Motor/hostcoupling unqualified. Oldpreloadfieldsfailed; no springforceinstalled.',material_contract='SourceC67Sdisc spring andclass8.8M5x30/class8DIN982intent, not deliveredcertificates. Eightnewhardenedgroundpressureseatdesigns have no certifiedgrade/hardness/process/flatness/allowable. Actualmass/inertia null.',extension=rd(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json')['extension'],remaining_gates=ids,newly_qualified_system_gate_ids=[],hardware_status='NOT_MEASURED',powered_status='NOT_AUTHORIZED',whole_system_release=False,release='INTEGRATED_NOT_QUALIFIED',current_physics_status='NOT_QUALIFIED',next_mechanism=nextmechanism)
put(B/'PRIMARY_PRODUCT.json',primary);put(B/'CURRENT_CANDIDATE.json',primary);put(B/'CANDIDATE_RELEASE_STATUS.json',dict(status='ACTUAL_INDICATOR_STACK_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,parts=102,system_gate_state=ref(G),qualified_stage2_gate_count=0,required_stage2_gate_count=22,gates=gates,whole_system_release=False,release='INTEGRATED_NOT_QUALIFIED',stage3_authorized=False,latest_cycle90_summary=ref(summary),next_task_id=NEXT))
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);selected.update(status='DESIGN_IMPLEMENTED_UNQUALIFIED',result=ref(summary),reason='Actual102partindicatorstack implemented, local10/14validated,26contact/protectionFAIL preserved; all22unqualified.',last_run_utc=datetime.fromtimestamp(max((p.parent/'execution.json').stat().st_mtime for p in plans),timezone.utc).isoformat(),consecutive_runs=selected.get('consecutive_runs',0)+1,next=NEXT)
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2560,hypothesis=nextmechanism,concrete_first_step=nextmechanism,parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],target_parts=102,primary_state=ref(B/'PRIMARY_PRODUCT.json'),parent_result=ref(summary),last_run_utc=None,consecutive_runs=0,result=None,reason=None,next=None,criteria='Alloriginal22systemphysicalcriteria unchanged;actual102partCAD/BOM/load/BC/source/strength. Originalmesh1percent/time.1percent/force/gap/globalenergy checks unchanged.',known_blockers=['Installedretainedclamp/seatmaterial/process/bearing/guidance unqualified; priorpositivepreloadfieldsrejected.','26degree actualinterfacecontacttransition failsoriginaldensegap/BRep.','DRV8833tolerancedtripwindow incompatible; guaranteedrunning/duty/transientprotectedpeak missing.','ActualRoot/Motor/hostlaw,full102body/mass/selfgravity/mesh/time/globalenergy/final3Fingeropen.'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=cr,latest_cycle=ref(summary),latest_cycle90_summary=ref(summary),whole_system_release=False);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEactualP1; allfailurespreserved;NoStage3.'))
text=f'''# P1 actual indicator clamp stack and loaded path — cycle90, 2026-11-29 KST

Starting HEAD `{HEAD}`. Exact selected task `{TASK}`.
ONE primary is **primaryP1_indicator90a**,102parts:84product/18fixture, separate
from failed AO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Definition `{cr['path']}` SHA256 `{cr['SHA256']}`.
Actual changed CAD: four M5x30 class8.8 bolts, four DSC10x5.2x0.4BR conical spring
solids and eight hardened ground pressure-seat designs;16new/changedSTEP+STL,
full102assembly and separateproduct/fixtureCAD/BOM.86earlierSTEPs unchanged.
Existingnut/land/key/fixture/cartridge/distalsliding/3Finger/jamming preserved.
Source-dimensional M5x30 raises nominaltipreserve to7.225mm installed/7.0mm free.
Standard springCAD is an ideal nominal loaded conical envelope, not vendor original.
Pressureseats are actual customfiniteCAD; grade/hardness/process/flatness remainopen.

Actual fullallpair intersections0; all102valid singlesolids.120discrete stack
insertionposes and8requiredtoolenvelopes clear. IndependentactualSTEPdimensions,
volumes and bearingfootprints pass; accessible radialfeeler probes eachport.
Fourfree-to-installed springheight samples.475/.55/.625/.7mm clear on actualparts.
Actual13rigidcable/rotor0..60deg samples clear, constantcablevolume; flexibleloaded
path, source/tolerances and continuouscommercialtool sweeps NOT certified.

Nominaldisc75percent height.475mm/rimgap.075mm. Source reference209N with
-7.5/+25percent gives193.325..261.25N at that manufacturer testpoint only.
Actualinstalled/retainedclamp interval isnull. Individualmeasuredl0/t and whole-stack
loading/unloadingcalibration/error/settling are mandatory before installationcredit.
Referenceboltcore stress13.6144..18.3979MPa; actual seatfootprint meanpressures
are conditionaldemand only, no bearing/seatbending/material safetyPASS.
Correctednominal disc tangent658.727309N/mm versus172382.397572N/mm boltreference
shows prior bolt-onlyoperators are physically inapplicable. Originalwrong scalar
672.1978 report retained, explicitly superseded; no capacityused either value.
Earlierpositiveclamp force/nonnegative/sixwrench FAILs preserved, notreused.

Fresh n32loadedpath10/14degrees independentlyaccept localforce/Jacobian/BRep:
force residuals{a10['independent_force_N']:.9g}/{a14['independent_force_N']:.9g}N,
Jacobianerrors{a10['primitive_Jacobian_error_m']:.9g}/{a14['primitive_Jacobian_error_m']:.9g}m.
26degree solver converges but originaldensegap {r26['minimum_dense100_gap_m']:.12g}m
atmaterial.085338m FAILS; independentBRepintersections{len(a26['BRep_intersections'])},
localacceptancefalse. This identifies an additionalinterfacecontact mechanism,
not permissiontoignorepenetration ortransfer0..60rigidscreen tofullstrokephysics.
Allthese states retainidealRoot/rigidTerminal/typicalmaterials/mu.4 and hypothetical
100g/3gravityshare. Complete102bodyacceptedoperatingequilibria0.

Freshdeformedporttorque/current/speed requirements recorded. Worstacceptedlocal
conditionalcurrent{protection['current_demand_A']:.9f}A. SourceDRV8833 trip.160..240V
requiresRs<={protection['Rs_max_for_no_early_trip_ohm']:.9f}ohm toavoidprematuretrip,
butRs>=.6ohm tokeepsteadytrip belowgeneral.4Aguidance. Noresistorworks evenwith
zerotolerance. Rejectthisuninstalledalternative;3.75ustypicalblanking/windingL,
transientenergy/duty/thermal/actualdriveconstants stillunbounded. No realprotectedpeak.
Source review `{O/'source_review.json'}`; nohardware/purchase/power actions.

SolvedlocalCAD/assembly/designverification only. Newlyqualifiedsystemgates0;
all22UNQUALIFIED: {', '.join(ids)}.
Mesh1percent/time.1percent/globalenergy/mass/selfgravity/strength/sourceprocess,
Root/Motor/hostrealjointlaws and finalsame-revision3Finger remainrequired. NoStage3.
Actualsummary `{summary}`; fullfailures `{O/'failures.json'}`; nextmechanism below.
{len(executions)} bounded4GiB/420schildren,total{sum(q['elapsed_s'] for q in executions):.6f}s;
timeouts{sum(q['timeout'] for q in executions)},STOPevents{sum(q['STOP'] for q in executions)}.
OneinitialsyntaxsetupFAIL preserved exactsource/log, correctedunique10btrial.
Allownedchildrenreaped,RUNNINGtasks0. Trustedsourcepins unchanged; no gitadd/commit/
push/historyrewrite/deletion/SDK/subagents/recursiveworkerlaunch. Supervisor saves
exactbytes via runtime/goal_authorized_20261127_7/save_request90.json.

Concrete NEXT `{NEXT}`: {nextmechanism}

---

'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+p.read_text())
assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items());assert not any(q.get('status')=='RUNNING' for q in queue['tasks']);assert all((p.parent/'execution.json').exists() for p in plans)
actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']));files=[ref(p) for p in sorted(actual)];assert all(Path(q['path']).stat().st_size<=50*1024**2 for q in files)
res=[ref(summary),ref(cp.parent/'summary.json'),ref(V/'primaryP1_stackaudit90b/summary.json'),ref(V/'primaryP1_motionaudit90_10n32/summary.json'),ref(V/'primaryP1_motionaudit90_26n32/summary.json'),ref(V/'primaryP1_driveprotection90/summary.json')];assert all(q in files for q in res)
put(R/'save_request90.json',dict(expected_HEAD=HEAD,message='Stage2 P1: add real indicator clamp stacks and M5x30; validate new loaded poses and preserve contact/protection failures',files=files,results=res,engineering_progress=dict(category='DESIGN_CHANGE',task_id=TASK,mechanism='Same P1 actual four conical standard disc springs, eight hardened seat designs and M5x30 bolts; 102part assembly, independently new10/14loaded poses and26contact/DRV8833protection failures preserved',system_gate_ids=affected,actual_change_files=[q['path'] for q in D['changed_CAD_files']]+[str(cp.parent/'ASSEMBLY.step')],candidate_reference=cr,next_task_id=NEXT,strategy_change=True)))
print(json.dumps(dict(files=len(files),results=len(res),executions=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),all22_unqualified=True,next_task_id=NEXT)))
