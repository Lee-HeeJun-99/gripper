"""Record actual guide engineering, unchanged failures/gates, and coherent restart."""
import json,sys,time,shutil
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
NEXT='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'
O=ROOT/'validation/integrated/primary_cycle113_record';CP=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(CP.read_text());receipt=json.loads((O/'start_receipt.json').read_text());HEAD=receipt['HEAD'];assert HEAD=='5ca8f2e8df9ebb3e01fd85ff283689494890e567'
assert all(sha(REPO/k)==v for k,v in receipt['source_pins'].items());assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());shutil.copyfile(__file__,O/'recorder.py')
ids=json.loads((O/'prior_product_prototype__stage12_integrated__NEXT_TASK.json').read_text())['next']['system_gate_ids']
results={}
for name,path in [('refined_direct_wire','cad/exports/primaryP1_spatialwire113a/summary.json'),('direct_route_query_union','validation/integrated/primaryP1_assemblyunion113a/summary.json'),('spatial_old_loadchain','validation/integrated/primaryP1_spatialloadchain113a/summary.json'),('spatial_Frame','validation/integrated/primaryP1_spatialframe113b/summary.json'),('objective_Frame','validation/integrated/primaryP1_objectiveframe113a/summary.json'),('guide_nominal','cad/exports/primaryP1_guide113e/summary.json'),('guide_rejected_A','validation/integrated/primaryP1_guiderod113a/summary.json'),('guide_rejected_B','validation/integrated/primaryP1_guiderod113b/summary.json'),('guide_one_island_C','validation/integrated/primaryP1_guiderod113c/summary.json'),('guide_two_island_D_failed','validation/integrated/primaryP1_guiderod113d/summary.json'),('guide_loaded_A','validation/integrated/primaryP1_guideloaded113a/summary.json'),('guide_loaded_C','validation/integrated/primaryP1_guideloaded113c/summary.json'),('guide_radial_takeup','validation/integrated/primaryP1_guidetakeup113a/summary.json'),('guide_mass','validation/integrated/primaryP1_guidemass113a/summary.json'),('official_release','validation/integrated/primaryP1_readonlyrelease113a/summary.json')]:
 p=ROOT/path;assert p.exists(),p;results[name]=ref(p)
get=lambda k:json.loads((REPO/results[k]['path']).read_text())
wire=get('refined_direct_wire');union=get('direct_route_query_union');fr=get('spatial_Frame');objfr=get('objective_Frame');guide=get('guide_nominal');a=get('guide_rejected_A');c=get('guide_one_island_C');d=get('guide_two_island_D_failed');loaded=get('guide_loaded_C');take=get('guide_radial_takeup');mass=get('guide_mass');official=get('official_release')
executions=[]
for p in sorted((ROOT/'validation/integrated').glob('primary113_exec*/plan.json')):
 e=p.parent/'execution.json';assert e.exists(),e;q=json.loads(e.read_text());assert q['reaped'];executions.append(dict(execution=ref(e),**{k:q[k] for k in ['exit_code','elapsed_s','timeout','STOP','reaped']}))
assert len(executions)==32 and not any(e['STOP'] for e in executions)
nextmech=('Continue ONE actual107part primaryP1_guide113e (89product/18fixture), separate from failedAO and archived102part directroute. Keep its actual source hashes, integral double-cheek dogleg fork in productMount, UM000047 guide, M4x35 axle/washer/locknut, unchanged cartridge/Root/distalPETslide/3Finger/futurejamming interfaces, and declared126.93068885024937mm finished cable. Do not transfer old124.046mm or old112finitecable equilibrium. The current fixed-guide idealstring branch C has T2.40297004615N/N1.27697519489N and force1.447945e-11N but physical densePET/Rail gap-4.5914789e-5m near material .07747225m: FAIL. Its active freeRail island is .082641719975m; two-island D maxfev900/force5.97866N/nonpositive reactions FAIL. Reuse existing material-owned arc/contact equations and continuation to solve those actual two freeRail contact islands with all original domain/gap/positive-force checks, not rigidTerminal extrapolation or hidden exclusions. Couple nominal0.4mm guide bore/shaft radial takeup (and real axial/race/preload support) with fixed original50-command payout and the same finished length: held-pose takeup requires extra rotor-0.01512264827rad and produces same-command length error-0.1701297930mm, so centre-fixed loads are not actual operating demand. Reintroduce current spatial finitebending cable mechanics at the REAL nipple outlet with6mm embedded straight wire, both actual cylinder contacts (drum11.25 and guide11.5 centre radii), full endpoint forces/all3moments, gravity, and source-backed finiteEA/EI/finishedswage/profile/retention; no new general solver or artificial departure couple. UM000047 Bmin22.2 passes the42*.52 diameter screen only; grooveR.6 versus construction-specific profile advice, bearing150N dynamic rating, delivered bore/shaft/race and drag remain unqualified. Then run exact same-pose107part/wholewire/PET/Rail/object/rotor/tools and true3DFrame/Root/Mount/fixture reactions/strength. Keep all original1percent mesh/.1percent time/globalenergy/Stage1/final3Finger/all22 gates and protection requirements. NoStage3.')
notes={
'bearing_ratings_reactions':'UM000047 catalogue150N dynamic fact is not installed static/axial/race/preload/life capacity. Nominal4.8/4 bore takeup0.4mm must enter the actual force solution.',
'cad_model_match':'107 source STEP identities and nominal changed pairs/insertion samples pass. Same-source loaded C still has actual PET/Rail intersections. Idealstring/sector geometry is not finitebending/full3D model match.',
'changed_stage1_revalidation':'Actual new integral Mount fork,5 standard guide components, new finished wire and nominal swivel reorientation require machining, tolerances, tools, assembly and full Stage1 revalidation.',
'continuous_load_path':'Real fork is fused into actual productMount as one solid, not a coupon/fictitious support. Operating Rail contact and guide/race/axial load compatibility remain FAIL/unknown.',
'coupling_capacity':'Parent Pololu1996 hub/set screw/threads remain unrated at installed loads; guide axle/nut also lack delivered engagement/preload/proof.',
'finger_structure':'New ideal-route branch C algebraic force closes but dense gap-45.9148um fails; two-island D does not converge. No new actual operating strength bound.',
'housing_shoulder_retention':'M4x35 nominal smooth15mm journal and nut envelope exist, but bearing inner-race clamp, axial float, locking and delivered fit are not solved.',
'idler_load_drag':'UM000047 actual envelope/fork/axle added. Conditional failed-branch guide load is about1.05N; no installed drag, race or running clearance qualification.',
'motor_alignment_reactions':'New guide changes real load directions and support path; fixed-centre and failed-contact samples are not actual motor/housing/radial reaction bounds.',
'motor_running_torque_speed':'No installed continuous torque/current/speed/duty or measured stroke. Theoretical stall/catalogue guidance is not transferred to an operating PASS.',
'numerical_convergence':'Old direct-wire interpolation original length/volume tests now pass. This does not cure new contact domain/gap FAIL, absent1percent Beam/contact/history and .1percent time/globalenergy.',
'overload_protection':'Actual protected peak, current cutoff, delay, jam energy and installed limiting hardware remain unavailable.',
'physical_mass_inertia':'Actual107part ledger separates conditional product0.6062087428kg and fixture5.7580019476kg; delivered mass/COM/inertia remain null, not fitted.',
'pin_drum_strength':'New geometric wire keeps6mm embedded straight tail and avoids nibble bending penetration; no source swage/moment/pocket/drum capacity or actual protected demand.',
'qualified_worst_case':'No accepted complete physical product equilibrium or qualified worst case; all failed/unconverged branches receive no performance credit.',
'root_palm_strength':'Existing cartridge/Root/mount interface retained and real fork added; full3DRoot/Mount/fixture reaction/strength and material minima remain absent.',
'shaft_strength':'New M4 axle has nominal source geometry, but fit, bearing load distribution, minimum material strength, notch/fatigue and parent motor shaft rating remain unqualified.',
'stage3_handoff':'Official unchanged release remains INTEGRATED_NOT_QUALIFIED; all22 current primary gates unqualified. NoStage3.',
'static_dynamic_consistency':'New idealstring static references fail actual contact and omit finiteEA/bending/drag/dynamics. No motion-only or exit0 success.',
' tendon_force_stroke':'',
 'tendon_force_stroke':'Current idealstring T about2.403N is a rejected branch, not actual demand. Radial takeup changes held-pose length by-0.170129793mm at fixed command.',
 'tendon_stiffness_strength':'Actual7x7 EA/EI/metalfill/source0.5mm supply/newfinishedlength/after-swage/profile/minbend/fatigue remain unqualified.42*d diameter screen is not full compatibility.',
 'terminal_retention':'Straight embedded nominal wire avoids previous solid overlap, but actual outlet boundary force/moment, bore deformation, pullout and finished terminal evidence remain unknown.'}
updates=[dict(gate_id=g,status='UNQUALIFIED',newly_qualified=False,update=notes[g],evidence=list(results.values())) for g in ids];dump(O/'system_gate_updates.json',dict(candidate_reference=ref(CP),system_gates=updates,newly_qualified_system_gate_ids=[],remaining_gate_ids=ids,criteria_unchanged=True,whole_system_release=False))
cad=[]
for base in [ROOT/'cad/exports/primaryP1_spatialwire113a']+list((ROOT/'cad/exports').glob('primaryP1_guide113*'))+list((ROOT/'validation/integrated').glob('primaryP1_*113*')):
 for p in sorted(base.glob('*')):
  if p.suffix in ['.step','.stl']:cad.append(ref(p))
# Exact deduplication only, never omit a failed export from this research record.
cad=list({r['path']:r for r in cad}.values())
failures=[dict(kind='analysis_exit_or_timeout',**e) for e in executions if e['exit_code']!=0 or e['timeout']]
failures.append(dict(kind='prelaunch_source_generation_and_missing_source',evidence=ref(ROOT/'validation/integrated/primary113_exec24/prelaunch_failure.json')))
mechanism=('Replace physically rejected direct route with one actual standard-guide107part P1: integral productMount dogleg fork, UM000047 pulley, source M4x35 axle/washer/locknut and explicit126.93068885mm finished cable; validate actual nominal assembly and new loaded/contact/radial-clearance failures without promoting idealstring loads or partial results to22system gates.')
summary=dict(status='ACTUAL_P1_STANDARD_GUIDE_INTEGRATED_DESIGN_IMPLEMENTED_ALL22_UNQUALIFIED',task_id=TASK,engineering_category='DESIGN_CHANGE',mechanism=mechanism,source_HEAD=HEAD,candidate_reference=ref(CP),archived_direct_parent=ref(ROOT/'cad/exports/primaryP1_locknut110a/definition.json'),parts=107,product_parts=89,fixture_parts=18,actual_new_CAD=cad,actual_results=results,source_receipt=ref(O/'state_source_receipt.json'),source_catalogue=ref(O/'idler_source_review.json'),gate_updates=ref(O/'system_gate_updates.json'),newly_qualified_system_gate_ids=[],remaining_gate_ids=ids,whole_system_release=False,accepted_complete_product_equilibria=0,stage3_authorized=False,nominal_candidate_geometry_checks=guide['checks'],current_loaded_checks=loaded['checks'],current_loaded_intersections=loaded['intersections'],finished_wire_length_mm=D['finished_cable_length_mm'],refined_old_direct_wire_length_error_mm=wire['length_error_mm'],refined_old_direct_wire_relative_volume_error=abs(wire['volume_mm3']/wire['expected_volume_mm3']-1),completed_direct_route_queries=union['complete_queries'],direct_route_intersections=union['intersections'],current_ideal_branch_C_tension_N=c['tendon_N'],current_ideal_branch_C_normal_N=c['normal_N'],current_ideal_branch_C_force_N=c['force_N'],current_ideal_branch_C_minimum_gap_m=c['dense_Rail_gap_m'],two_island_D_force_N=d['force_N'],same_command_takeup_length_error_mm=take['same_command_length_error_mm'],held_pose_extra_rotor_angle_rad=take['extra_rotor_angle_for_held_pose_fixed_length_rad'],conditional_product_mass_kg=mass['conditional_product_mass_kg'],conditional_fixture_mass_kg=mass['conditional_fixture_mass_kg'],physical_mass_inertia=None,old_spatial_Frame_stick_error_mm=fr['tangent_stick_error_mm'],old_spatial_Frame_finite_wrench_error_N_Nmm=fr['max_finite_deformed_wrench_N_Nmm'],official_release=official['status'],official_release_error_count=len(official['errors']),analysis_children=len(executions),analysis_child_seconds=sum(e['elapsed_s'] for e in executions),timeouts=sum(e['timeout'] for e in executions),prelaunch_failures=1,execution_records=executions,failures_preserved=failures,owned_children_remaining=0,running_tasks=0,all_owned_children_reaped=True,maximum_concurrent_analysis_children=4,analysis_limits=dict(bytes=4*1024**3,seconds=420),source_pins_unchanged=True,criteria_unchanged=True,original_user_files_preserved=True,no_git_add_commit=True,next_task_id=NEXT,next_mechanism=nextmech,strategy_change=True,worker_wall_seconds=time.time()-receipt['start_unix'],unexecuted_prototypes=['primary_assembly113b.py','primary_spatial_wire113b.py','primary_spatial_specimen113.py'],alternatives=[dict(id='A',mechanism='Keep one directroute102part P1',selected=False,blocker='493 completed exact queries prove real nipple and object interference; no numerical length/volume pass can certify it.'),dict(id='B',mechanism='ONE standard-guide107part P1 with actual integral fork, explicit finishedlength and same original finger/Root/fixture interfaces',selected=True,blocker='Nominal geometry/insertion passes; operating freeRail contact, nominal bore takeup, fullfinitecable/EA, bearing/strength and all22 remain unqualified.'),dict(id='C',mechanism='Move full drive/motor or use smaller16mm guide/another cable',selected=False,blocker='Moving drive invalidates actual cradle/Mount/command evidence;16mm violates source42*d for currentrope, differentconstruction/EA/finishedends not qualified. No purchase or blind diameter/criterion change.' )])
dump(O/'summary.json',summary);SREF=ref(O/'summary.json')
oldprimary=json.loads((O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json').read_text());primary=dict(oldprimary);primary.update(status='PRIMARY_GUIDE_DESIGN_IMPLEMENTED_UNQUALIFIED',primary_id='P1',primary_product='ONE P1 Motor->Drum->Tendon->Guide->Finger->Root->productMount->fixture->Ground',revision='primaryP1_guide113e',candidate=ref(CP),candidate_reference=ref(CP),definition=ref(CP),parts=107,product_parts=89,test_fixture_parts=18,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],exports=guide['actual_new_CAD'],selected_task_id=TASK,next_task_id=NEXT,current_evidence=SREF,system_gate_state={g:'UNQUALIFIED' for g in ids},current_cycle_gate_updates=ref(O/'system_gate_updates.json'),current_cycle_actual_CAD_changed_files=guide['actual_new_CAD'],current_cycle_loaded_CAD=loaded['actual_loaded_CAD'],physical_mass_kg=None,conditional_product_mass_kg=mass['conditional_product_mass_kg'],conditional_fixture_mass_kg=mass['conditional_fixture_mass_kg'],current_physics_status='No accepted physical product equilibrium. Idealguide branch C force closes but actual Rail gap FAIL; D maxfev FAIL; held-pose nominal radialtakeup fails same-command finishedlength. All scoped failures preserved.',next_mechanism=nextmech,newly_qualified_system_gate_ids=[],remaining_gates=ids,accepted_physical_product_equilibria=0,whole_system_release=False,stage3_authorized=False,extension_preserved=['replaceable keyedRoot/Finger cartridge interface','distal PET axial slide','3Finger mounting extension, not final3Finger qualification','future layer jamming interface'],original_AO_preserved=True,prior_state_receipt=ref(O/'state_source_receipt.json'),latest_cycle113=SREF,nominal_candidate_unchanged=False,archived_direct_parent=summary['archived_direct_parent'],whole_loaded_product_and_fixture=results['guide_loaded_C'],whole_loaded_product_CAD=ref(ROOT/'validation/integrated/primaryP1_guideloaded113c/ACTUAL_PRODUCT.step'),whole_loaded_fixture_CAD=ref(ROOT/'validation/integrated/primaryP1_guideloaded113c/TEST_FIXTURE.step'),latest_spatial_model_case=results['guide_one_island_C'],latest_spatial_model_scope='Ideal massless guide contrast, NOT112whole spatial finitecable; old fields retained only as historical references',new_finished_wire_length_mm=D['finished_cable_length_mm'])
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,primary)
qold=json.loads((O/'prior_product_prototype__stage12_integrated__NEXT_TASK.json').read_text())['next'];q=dict(qold);q.update(id=NEXT,status='READY',priority=-3050,hypothesis=nextmech,concrete_first_step=nextmech,parent_candidate=ref(CP),target_candidate=ref(CP),target_revision='primaryP1_guide113e',target_parts=107,parent_result=SREF,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),known_blockers=[notes['tendon_force_stroke'],notes['finger_structure'],notes['tendon_stiffness_strength'],notes['root_palm_strength']],last_run_utc=None,consecutive_runs=0,result=None,reason=None,next=None)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision='primaryP1_guide113e',next=q,running_task_records=[],resume_command=nextmech,warning='NoStage3; no recursive launches, subagents or Gitwrites; unchanged Supervisor saves exact bytes.'))
tasks=json.loads((O/'prior_product_prototype__stage12_integrated__INTEGRATED_TASKS.json').read_text())
for row in tasks['tasks']:
 if row['id']==TASK:row.update(status='DESIGN_IMPLEMENTED_ACTUAL_PRODUCT_CHECKED_UNQUALIFIED_PARTIAL_MECHANISM',result=SREF,next=NEXT,reason='Real standard-guide/fork CAD implemented and checked; directroute rejected; operating contact and bore-takeup failures preserved, all22 unqualified.')
assert all(row['id']!=NEXT for row in tasks['tasks']);tasks['tasks'].append(q);tasks.update(current_primary=ref(ROOT/'PRIMARY_PRODUCT.json'),current_candidate=ref(CP),latest_cycle=113,latest_cycle113=SREF,whole_system_release=False);dump(ROOT/'INTEGRATED_TASKS.json',tasks)
text=f'''# Current ONE P1 standard-guide integrated specimen — cycle113

Starting actual Git `{HEAD}`. Selected queue task `{TASK}`.
ONE primary is now `primaryP1_guide113e`: **107 actual parts,89 product/18 fixture**,
separate from failed AO. Reviewable nominal product/fixture STEP and BOM are in
`cad/exports/primaryP1_guide113e/`; exact candidate SHA256 `{ref(CP)['SHA256']}`.
Current same-source loaded product/fixture: `primaryP1_guideloaded113c`.
All107 source STEP identities verified. Preserve original102part direct parent,
all old golden/physics/reports and all failed alternatives. Cartridge/Root,
distal PET slide,3Finger and futurejamming interfaces retained; final3Finger is
not qualified. **No Stage3; official release {official['status']}** ({len(official['errors'])} unchanged errors).

Actual implemented CAD: an integral double-cheek dogleg guide fork in the REAL
productMount, source UM000047 standard ball-bearing pulley, DIN912 M4x35 axle,
DIN125 M4 washers and DIN985 M4 locknut. Nominal swivel orientation and cable
route updated. Fork is one solid with Mount, not a coupon or unsupported pin.
All new solids valid; changed-part nominal exact pairs and9 finite wheel/axle
assembly samples clear. PriorB/C/D layout and source/implementation failures
are immutable. The new finished cable is explicitly **{D['finished_cable_length_mm']:.12f}mm**;
old124.046174842747mm and old zero-command calibration are not transferred.
Source nominal B22.5 (minimum22.2) meets42*.52=21.84mm diameter screen only.
R.6 groove/profile, bore/races, delivered fit,150N catalogue dynamic rating,
inner-race/axial clamp, drag, fatigue and real installed capacity remain open.

Directroute closure first: refined actual spatial wire passed ORIGINAL1e-9mm
length ({wire['length_error_mm']:.12g}mm) and1e-6 default-volume tests. No shortened
wire/fittedlength/enlargedgroove/tolerance change. Cached bounds plus8 owned
blocks completed **{union['complete_queries']} exact required queries**, including wholewire/object.
Real intersections: nipple0.0626644182mm3 and object1.4487796513mm3. REJECTED.
Three uncached113 blocks TIMEOUT420s preserved, as are prior112 timeouts.
Original6mm-free-bending-inside-nipple representation is not source-valid;
new geometric wire keeps6mm embedded straight and real outlet. Finitebending
outlet/retention and sourceEA/EI remain unqualified, not replaced by idealstring.

New route was actually recoupled to the existing64element rod/14carrier as an
EXPLICIT frictionless MASSLESS STRING contrast. BranchA algebra closes but
contact/domain fails; B maxfev900 fails. Correct freeRail branchC gives
T={c['tendon_N']:.12g}N, normal={c['normal_N']:.12g}N, force={c['force_N']:.12g}N,
carrier residual={c['carrier_residual_Nmm']:.12g}Nmm, but dense actualPET/Rail gap
**{c['dense_Rail_gap_m']:.12g}m FAIL** near material .07747225m. Active island is
.082641719975m. Two-island D maxfev900, force{d['force_N']:.12g}N/negative
multiplier FAIL. No force/gap/domain criterion relaxed; no failure reward.
Current actual loaded CAD intersections: {loaded['intersections']}.
Old object/nipple interference is cleared in new held-pose route, but these
new PET/Rail failures prevent operating-demand or complete assembly PASS.
No idealstring zero moment or null energy certifies real finite cable/global energy.

Real nominal4.8bore/4shaft radialtakeup was tested, not hidden by fixing centre.
Under held failed reference pose plus catalogue nominal pulley gravity, centre
settles to {take['settled_pulley_center_mm']}; nominal contact/alignment and required
local CAD clear. SAME-command finishedlength error **{take['same_command_length_error_mm']:.12g}mm**;
holding that pose/length instead needs rotor delta
{take['extra_rotor_angle_for_held_pose_fixed_length_rad']:.12g}rad. That changes command,
so it is REJECTED as a same-command equilibrium, not a calibrated load or stroke.
Actual new107part material-owned mass ledger: conditional product
{mass['conditional_product_mass_kg']:.12g}kg, fixture {mass['conditional_fixture_mass_kg']:.12g}kg;
delivered mass/COM/inertia remain null. No fitted density or certified rope interpolation.

Before guide redesign, actual whole spatial cable/all3 endmoments and all102
conditional masses were transferred through Root/Drive/Mount/Ground resultant
cuts with maximum error {get('spatial_old_loadchain')['maximum_cut_error_N_Nmm']:.12g}Nmm.
This is necessary bookkeeping, not elastic support strength. Actual Front/Back
FEM force closes but stick error {fr['tangent_stick_error_mm']:.12g}mm and finite wrench
{fr['max_finite_deformed_wrench_N_Nmm']:.12g}Nmm FAIL. Objective continuation still fails
contact/cone/internal-pair torque; no partial local energy identity is global PASS.
These102part results are not transferred to new107part operating loads.

**Newly qualified0; ALL22 UNQUALIFIED:** {', '.join(ids)}.
Per-gate actual updates: `primary_cycle113_record/system_gate_updates.json`.
Full new results/CAD hashes/executions/failures: `primary_cycle113_record/summary.json`.
{len(executions)} bounded analysis children,4GiB/420s each;3 timeouts and1 prelaunch
source-generation failure preserved. All owned children reaped; owned children0,
RUNNING tasks0. Pins/physical criteria unchanged; no SDK/security/manager/gate edits,
subagents, recursive sessions, purchases, hardware, credentials, provider selection,
Gitadd/commit/push/history rewrite/deletion. Supervisor exact save pending.

Concrete next queue task `{NEXT}`:
{nextmech}

---
Historical checkpoint preserved below; cycle113 is the actual current candidate.

'''
(O/'engineering_delta.md').write_text(text)
for name in ['CHECKPOINT.md','AUTONOMOUS_RESUME.md','README_CURRENT.md']:
 p=ROOT/name;old=(O/('prior_'+str(p.relative_to(REPO)).replace('/','__'))).read_text();p.write_text(text+old)
for name in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']:
 p=REPO/name;old=(O/('prior_'+name.replace('/','__'))).read_text();p.write_text(text+old)
print(json.dumps(dict(summary=SREF,candidate=ref(CP),CAD_files=len(cad),analysis_children=len(executions),child_seconds=summary['analysis_child_seconds'],worker_wall_s=summary['worker_wall_seconds'],newly_qualified=0,remaining=len(ids),next=NEXT)))
