"""Cycle105 actual P1 receipt; preserve original state and failures; no Git writes."""
import json,shutil,subprocess,hashlib,copy
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_objective_frame105 import TASK,CP
rt=ROOT/'runtime/goal_authorized_20261127_7';baseline=json.loads((rt/'checkpoint_before105.json').read_text());HEAD='dda9be00272fd00012d26397a839aae420b33123';assert baseline['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists();pins=json.loads((rt/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items());assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
b=ROOT/'validation/integrated';out=b/'primary_cycle105_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
for path in [ROOT/x for x in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']]+[REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md']:
 dest=out/('prior_'+str(path.relative_to(REPO)).replace('/','__'));shutil.copyfile(path,dest);raw=subprocess.check_output(['git','show',HEAD+':'+str(path.relative_to(REPO))]);assert hashlib.sha256(raw).hexdigest()==sha(dest);prior[str(path.relative_to(REPO))]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=HEAD,manager_original_checkpoint=ref(rt/'checkpoint_before105.json'),prior_files=prior,all_prior_copies_match_starting_Git=True,preexisting_untracked_names_preserved=all((REPO/p).is_file() for p in baseline['preexisting_untracked']),source_pins_verified=pins))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];assert task['id']==TASK;state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];assert len(gates)==22;D=json.loads(CP.read_text());candidate=ref(CP);assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());assert len(D['part_references'])==102
expaths=[b/f'primary105_exec{i:02}/execution.json' for i in range(1,11)];execs=[json.loads(p.read_text()) for p in expaths];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs)
results=sorted(b.glob('primaryP1_*105*/summary.json'));refs=[ref(p) for p in results];r={p.parent.name:json.loads(p.read_text()) for p in results};a=r['primaryP1_objective105d_h1c25'];fine=r['primaryP1_objective105d_h05c25'];overlay=r['primaryP1_overlay105a'];split=r['primaryP1_objectivesplit105b_h1c25'];audit=r['primaryP1_objectiveaudit105b'];assert all(overlay['checks'].values());assert not split['nonlinear_affine_equilibrium'];assert a['checks']['finite_body_wrenches'] and fine['checks']['finite_body_wrenches'];assert all(audit['checks'].values())
NEXT='goal_primary_endfloat103a_objective_bolt_rail_counterbody_and_unilateral_frame_feedback106'
mechanism='Continue ONE102part endfloat103a,84product/18fixture, MotorDrumTendonFingerRootMountGround, cartridge/distalPETslide/3Finger/jamming. Actual105 totalLagrangian FrontBack body finitewrenches close at h1/h.5, but affine bolt row torques .00215468/.00285525Nmm remain and mesh energy/motion FAIL1percent. Implement objective conicalhead/hexnut bolt footprint and actual rigidRail counterbody pose/work pullbacks using original source-backed geometry, not a pointtie or residual couple. Keep original unilateral/contact/cone rows and model all released/active states; actual split84row gradient is verified, but both18/40iteration recouplings FAIL with negative multipliers/gaps and incomplete Frame/rod/port model. Do not use failed split field as product equilibrium. Recouple updated physical ports and all unilateral contacts with actual rod/carrier before loaded assembly/stroke checks; use existing mechanics, no general solver campaign. Preserve source finishedcable/nipple bounds, finite shaft/axialstack, deliveredmass/preload/allowables/protectedpeak/duty, mesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 blockers. NoStage3.'
failures=[
 'exec01 exit1 AFTER saved actual result: numpy bool in final JSON print. Original producer/result/field/log preserved; corrected print in newexec02. exec02 exit2 retains coordinate covariance and energy directional check FAILs.',
 'Original coordinate-reconstructed finite rotation force covariance FAILs1e-8 relative even after stable edge gradients; direct constitutive rotation and independent force/tangent/energy verify separately. No threshold changed or failed check overwritten.',
 'exec03 strict1e-11 private Newton stop encountered1.85e-11 force roundoff floor and line-search FAIL. Newexec04 stops on BOTH original1e-8 force and1e-8 finitewrench; not force-only or criterion relaxation. Original failed result preserved.',
 '105affine objective elasticity closes EACHbody finitewrench, but actual internal bolt pair moments .00215467645/.00285525208Nmm FAIL1e-8. Pair cancellation and wholemodel feedback not certified.',
 'Actual materialtrace overlay84row full normalvariation derivative verified vs complexstep; pairwrench3.11e-15. One-way force replacement leaves.000423457411N residual: no equilibrium promotion.',
 'Objective split contact coupled trial105a18iterations FAIL; actual105b40iteration active pruning also FAIL. Negative reactions/penetration/nonzero residual retained. This is incomplete fixedmaterialtrace/bolt/rail/rod feedback, not physical capacity or a product equilibrium.',
 'Original bodymesh1->.5 with fixedc.25 FAIL remains after objective elastic continuation. Time.1percent/history/globalenergy not tested. Source material/preload/mass/current/protectedpeak/finitecable bounds absent; no Stage1/final3Finger release.',
 'No manufacturing CAD changed.103wire failures and104discreteassembly evidence immutable; newdeformedFrame stress/contact fields do not certify complete deformedassembly/CCD/stroke.'
]
updates={g:dict(status='UNQUALIFIED',newly_satisfied=False,evidence=refs,remaining='Original system criterion unchanged; objectiveFrame and split-port actualproduct validation is partial, not system release. Prior source/material/assembly/physical capacity blockers retained.') for g in gates}
for g in ['continuous_load_path','housing_shoulder_retention','terminal_retention','root_palm_strength','shaft_strength','bearing_ratings_reactions','coupling_capacity']:
 updates[g]['remaining']='Objective wholeFrontBack body closure is not pairwise bolt/rail/counterbody closure. Actual distributed bolt port torqueFAIL and both unilateral split recouplingsFAIL. Actual retainedpreload/thread/friction/allowables/RootMount/finite shaft/axialstack/cable bounds remain.'
for g in ['numerical_convergence','finger_structure','static_dynamic_consistency','qualified_worst_case']:
 updates[g]['remaining']='Independent objective actualtetra force/energy verify; original1percentbodymeshFAIL, coordinateforcecovarianceFAIL and objective split coupled equilibriumFAIL retained. No Frame/rod feedback, fullstroke/time.1percent/history/globalenergy or worstcase qualification.'
for g in ['motor_running_torque_speed','motor_alignment_reactions','overload_protection','pin_drum_strength','physical_mass_inertia','tendon_force_stroke','tendon_stiffness_strength','idler_load_drag']:
 updates[g]['remaining']='Prior40conditionalload/drive/geometry evidence only; no newmotor/duty/protectedpeak/mass/sourceallowable/bearing/cable/bend/friction/stroke capacity qualified by Frame continuation.'
for g in ['cad_model_match','changed_stage1_revalidation','stage3_handoff']:
 updates[g]['remaining']='Same102part actualCAD hashes verified, no manufacturingchange and no new wholedeformedassembly/CCD or Stage1/final3Finger check. All22UNQUALIFIED; no Stage3.'
dump(out/'system_gate_updates.json',updates);gatefile=ROOT/'models/primary_system_gate_state105_objective.json';dump(gatefile,dict(status='ACTUAL_P1_OBJECTIVE_FRAME_AND_FINITE_SPLIT_PORT_ALL22_UNQUALIFIED',candidate=candidate,predecessor=state['system_gate_state'],criteria=ref(ROOT.parent/'stage2_load_transfer/models/analytical/criteria.json'),criteria_unchanged=True,newly_qualified_system_gates=[],gates=[dict(id=g,**updates[g]) for g in gates]))
summary=dict(status='ACTUAL_P1_OBJECTIVE_FRONTBACK_ELASTICITY_AND_FINITE_SPLIT_CONTACT_IMPLEMENTED_WITH_COUPLED_FAILURES_NOT_RELEASE',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,starting_HEAD=HEAD,candidate_reference=candidate,parts=102,product_parts=84,fixture_parts=18,manufacturing_CAD_changed_files=[],actual_numerical_fields=[ref(p) for p in sorted(b.glob('primaryP1_*105*/*.npz'))],actual_results=refs,execution_records=[ref(p) for p in expaths],dependency_sources=[ref(ROOT/'scripts'/n) for n in ['primary_objective_frame105.py','primary_overlay_port105.py','verify_objective_frame105.py','execute_primary104.py']],objective_affine_h1=dict(energy_Nmm=a['energy_Nmm'],maximum_displacement_mm=a['maximum_displacement_mm'],body_wrenches=a['body_wrenches'],all_rows=a['all_contact_rows'],checks=a['checks']),objective_affine_h05=dict(energy_Nmm=fine['energy_Nmm'],maximum_displacement_mm=fine['maximum_displacement_mm'],body_wrenches=fine['body_wrenches'],all_rows=fine['all_contact_rows'],checks=fine['checks']),objective_overlay=dict(rows=overlay['overlay_rows'],active=overlay['active_overlay_rows'],gradient_complex_error=overlay['maximum_gradient_complex_error'],finite_pair_wrench=overlay['maximum_finite_pair_wrench_N_Nmm'],force_field_change_N=overlay['force_field_change_N'],uncoupled_residual_N=overlay['uncoupled_force_residual_N']),mesh_pairs=audit['mesh_pairs'],split_trial_failure=dict(checks=split['checks'],failure=split['failure'],body_wrenches=split['body_wrenches']),failures=failures,owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,owned_children_remaining=0,running_tasks=0,timeouts=0,STOP=False,failed_child_exit_codes=[e['exit_code'] for e in execs if e['exit_code']],newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,gate_updates=ref(out/'system_gate_updates.json'),system_gate_state=ref(gatefile),next_task_id=NEXT,next_mechanism=mechanism,whole_system_release=False,accepted_complete_product_equilibria=0,hardware_status='HARDWARE_NOT_MEASURED',Stage3_authorized=False,local_save='PENDING_SUPERVISOR_EXACT_BYTES_NO_WORKER_GIT_WRITES')
dump(out/'summary.json',summary);sref=ref(out/'summary.json')
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 p=ROOT/name;st=json.loads(p.read_text());st.update(status='ACTUAL_P1_OBJECTIVE_FRAME_SPLIT_PORT_IMPLEMENTED_COUPLED_FAILURE_ALL22_UNQUALIFIED',current_cycle_actual_CAD_changed_files=[],CAD_this_cycle='No manufacturing or loaded CAD changed. New objective actual FrontBack tetra/contact fields and split normalvariation force pullback;102part103a solids unchanged.',current_cycle_loaded_CAD=[],historical_previous_evidence=st['current_evidence'],current_evidence=refs,latest_cycle105=sref,selected_task_id=TASK,next_task_id=NEXT,current_physics_status='Actual nonlinear elasticity h1/h.5 eachbodyfinitewrenchclose; bolt pairsFAIL. Verified84splittraceport normalvariation; bothcoupledtrialsFAIL. No productequilibrium. Mesh/source/time/history/globalenergy/all22 unqualified.',next_mechanism=mechanism,system_gate_state=ref(gatefile),current_cycle_gate_updates=ref(out/'system_gate_updates.json'),accepted_physical_product_equilibria=0,whole_system_release=False);dump(p,st)
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=next(t for t in queue['tasks'] if t['id']==TASK);selected.update(status='ACTUAL_PRODUCT_VALIDATION_COMPLETED_UNQUALIFIED',result=sref,reason='Actual objective product FEM and finite split pullback implemented; coupled equilibrium and system gates remainFAIL.',next=NEXT,consecutive_runs=1);new=copy.deepcopy(task);new.update(id=NEXT,status='READY',priority=-3006,hypothesis=mechanism,concrete_first_step=mechanism,parent_result=sref,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),known_blockers=failures);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(new);queue.update(latest_cycle105=sref,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in queue['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',queue);dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=new,running_task_records=0,resume_command='Read actualGit, AGENTS.md, CHECKPOINT.md, PRIMARY_PRODUCT.json and this exact selected task. Continue sameP1; never launch manager/subagents.',warning='NoStage3. Original103wire/104mesh/105port and coupled failures immutable. No worker gitadd/commit.'))
text=f'''# Actual P1 objective Front/Back and finite split contact — cycle105

Started actualGit `{HEAD}`; selected `{TASK}`.
ONE102part **primaryP1_endfloat103a** (84product/18fixture), separate from failedAO.
Motor→Drum→Tendon→Finger→Root→Mount→fixture→Ground; cartridge/distalPETslide,
3Finger and future jamming extension preserved. Candidate `{candidate['path']}`
SHA256 `{candidate['SHA256']}`; all102originalSTEP references hashverified.
ACTUAL_PRODUCT_VALIDATION, actual changed manufacturing/loaded CAD: **NONE**.
New actualproduct numerical fields/force maps/results in `primary_cycle105_record/summary.json`.

Implemented totalLagrangian objective StVK elasticity on actual FrontBack tetra,
same conditional E69GPa/nu.3, exact analytical tangent, all767/1370contactrows.
No residualforces/fictitiousfixation. At h1/h.5,c.25 eachbodyfinitewrench closes below1e-8;
independent elementforce/energy and direct constitutiverotation verify. This fixes the
previous LINEAR internalmoment defect only. Actual affine bolt pairmoments still
.00215467645/.00285525208Nmm FAIL1e-8. No retainedpreload/sourcecapacity inferred.
Mesh pair: `{audit['mesh_pairs'][0]}`. Original1percent FAIL retained.
Coordinate-reconstructed rotationforce relativecheck stillFAIL; direct materialrotation
PASS is separate and does not erase it. No stress/material qualification.

Implemented full derivative of actual Back-triangle signedgap for ALL84FrontBack
split trace rows, including normalvariation. Complexstepgradient error
{overlay['maximum_gradient_complex_error']:.6g}, finitepairwrench
{overlay['maximum_finite_pair_wrench_N_Nmm']:.6g}N/Nmm. This is fixedmaterialtrace,
not closestpoint sliding/pressureconvergence. Updating these ports alone changes actual
forces {overlay['force_field_change_N']:.9g}N and leaves sameorder residual: NOT equilibrium.
Actual coupled18iteration and40iteration active-pruning trials BOTH FAIL with negative
multipliers/gaps/nonzero forces. Fullfields/iterations/exits preserved; not adopted as
product equilibrium or coupledenergy. Bolthead/hexnut/rigidRail/rod counterbody feedback
remains incomplete. No general solver campaign or criteria change.

Failures: numpybool finalprint exec01(exit1 aftersavedresult), coordinatecovariance/
earlydirectionalcheck FAIL, strictprivateNewton1e-11 roundoff/linesearch exec03FAIL,
all bolt/pair/coupled/mesh/source blockers preserved. Correctednewoutputs use unique tags.
All{len(execs)}analysischildren4GiB/420s reaped, {summary['owned_child_seconds']:.6f}s,
0timeout/STOP; queueRUNNING0. NoSOFA/hardware/purchase/SDK/subagents/recursive launch.
Pins/security/save/gate/criteria unchanged; no gitadd/commit/push.

Newlyqualifiedgates0; all22UNQUALIFIED: {', '.join(gates)}.
Gate-specific updates: `primary_cycle105_record/system_gate_updates.json` and
`models/primary_system_gate_state105_objective.json`. Original103wireFAIL,104discrete
assemblyscope, finitecable/source/physicalmass/preload/protectedpeak/duty/allowables,
mesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger remain. NoStage3.

Concrete NEXT `{NEXT}`: {mechanism}
Supervisor exact-byte save PENDING; no commitclaimed.

---

'''
for p in [ROOT/'CHECKPOINT.md',REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md']:p.write_text(text+p.read_text())
print(json.dumps(dict(summary=sref,results=len(refs),children=len(execs),child_seconds=summary['owned_child_seconds'],all22='UNQUALIFIED',newCAD=0)))
