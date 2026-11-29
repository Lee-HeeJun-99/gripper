"""Record actual P1 finite cable/product validation and every failure; no Git writes."""
import json,subprocess,copy
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_finite_cable111b import CP,TASK
rt=ROOT/'runtime/goal_authorized_20261127_7';out=ROOT/'validation/integrated/primary_cycle111_record';HEAD='5b004b4b24769846f4d24745b80b781c67807c76'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==HEAD
assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
pins=json.loads((rt/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items())
execpaths=sorted((ROOT/'validation/integrated').glob('primary111_exec*/execution.json'));planpaths=sorted((ROOT/'validation/integrated').glob('primary111_exec*/plan.json'));assert len(execpaths)==len(planpaths)
ex=[json.loads(p.read_text()) for p in execpaths];assert all(r['reaped'] for r in ex)
read=lambda p:json.loads(p.read_text())
prior=read(out/'prior_PRIMARY_PRODUCT.json');ids=prior['remaining_gates'];assert len(ids)==22
s=read(ROOT/'validation/integrated/primaryP1_finitecable111b/summary.json');audit=read(ROOT/'validation/integrated/primaryP1_cablepullback111a/summary.json');ind=read(ROOT/'validation/integrated/primaryP1_bendcarrieraudit111a/summary.json')
case_names=['30slip','40slip','50slip','50locked'];poses=[]
for name in case_names:
 path=ROOT/'validation/integrated'/('primaryP1_bendcarrier111_'+name);d=read(path/'summary.json');cadpath=ROOT/'validation/integrated'/('primaryP1_finiteassembly111_'+name);cad=read(cadpath/'summary.json');buildpath=ROOT/'validation/integrated'/('primaryP1_cablebuild111c_'+name);b=read(buildpath/'summary.json');f=read(buildpath/'finite_cable_field.json')
 poses.append(dict(case=name,carrier=ref(path/'summary.json'),carrier_stationarity_Nmm=d['stationarity_Nmm'],swivel_change_rad=d['swivel_change_rad'],terminal_force_N=d['terminal_force_N'],terminal_moment_Nmm=d['terminal_moment_Nmm'],loaded_assembly=ref(cadpath/'summary.json'),exact_queries=cad['exact_queries'],intersections=cad['intersections'],assembly_checks=cad['checks'],wire_build=ref(buildpath/'summary.json'),wire_checks=b['checks'],wire_volume_mm3=b['volume_mm3'],extra_free_length_mm=f['extra_length_mm'],whole_length_error_mm=f['whole_route_length_error_mm'],unprovided_wrap_couple_Nmm=f['unprovided_wrap_couple_Nmm']))
rodpath=ROOT/'validation/integrated/primaryP1_bendrod111_50slip/summary.json';rod=read(rodpath)
rodauditpath=ROOT/'validation/integrated/primaryP1_bendrodaudit111_50slip/summary.json';rodaudit=read(rodauditpath)
finalcadpath=ROOT/'validation/integrated/primaryP1_bendrodassembly111_50slip/summary.json';finalcad=read(finalcadpath)
loadpath=ROOT/'validation/integrated/primaryP1_bendloadchain111_50slip/summary.json';load=read(loadpath)
releasepath=ROOT/'validation/integrated/primaryP1_release111a/summary.json';release=read(releasepath)
cp=read(rt/'checkpoint_before111.json');old=set(cp['preexisting_untracked']);new=set(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=REPO).decode().split('\0'))-{''}-old
actualcad=[ref(REPO/p) for p in sorted(new) if Path(p).suffix in ['.step','.stl']];assert actualcad
NEXT='goal_primary_locknut110a_finite_bending_drum_departure_and_same_specimen_operating_load112'
nextmechanism='Continue ONE102part primaryP1_locknut110a,84product18fixture, preserving keyed Root/cartridge/distalPETslide/3Finger/futurejamming. Use new111 finite massive cable fields, carrier reaction ports and conditional coupledrod result, not old string-force equivalence. Remove the explicitly UNPROVIDED artificial drum tangent clamp by solving actual finite-bending departure/contact on source10.93mm spoolfloor with.25mm cable radius (11.18mm actual centerline vs archived11.25mm convention), using existing massive spatialstring/BVP/contact methods. Preserve both actual nipple receivers, fullfinished length/drumwrap and continuous force/moment/curvature/contact ownership. Reequilibrate same64element rod and14DOFcarrier with actual new cable traction/endmoment/pay-out, then independently audit all18rows, full6wrench cuts and actualloadedhardware/PET/Rail/object/wholewire/tools. Do not insert fictitiouscouples/gaps or change criteria. New111 slip CAD defaultvolume FAIL and every original11050/111 assembly failure remain immutable; C1solid alone is not a finishedrope or physicalmomenttransfer certificate. Source EI/strandfill/after-swagebore/minbend/pullout and motor actual continuousstroke/current/speed/duty/protectedpeak remain unqualified. After operatingload is physically coherent, use justified source-backed standard bolt/thread/core/bending/bore connector to carry actual DIN985nut/boltgravity through finitehead/nut/key/FrontBack without axial-only cancellation; no microscopic general solver. Retain unchanged1percentmesh/.1percenttime/finitewrench1e-8/gap1e-9/history/globalenergy/Stage1/final3Finger/all22gates; noStage3.'
mechanism='Same actual102part P1: replace kinked loaded straight freewire representation with massive inextensible finite-bend3D cable at actual NI000032 outlet, exact two endpoint tangents and totalwirelength preserved by rotor pay-out. Conditional49equalwire and lockedgross EI cases, actual finite solids,14DOF carrier recoupling and18row independent load audit, plus conditional64element rod recoupling. Actual fullassembly and defaultvolume failures preserved. No unprovided drumclamp or localcarrier equilibrium promoted to physical product PASS.'
summary=dict(status='ACTUAL_P1_FINITE_CABLE_SOLIDS_AND_PRODUCT_LOAD_RECOUPLING_DRUM_CONTACT_UNPROVIDED_ALL22_UNQUALIFIED',task_id=TASK,HEAD=HEAD,candidate_reference=ref(CP),primary_revision='primaryP1_locknut110a',parts=102,product_parts=84,fixture_parts=18,mechanism=mechanism,nominal_candidate_STEPs_changed=0,actual_changed_CAD=actualcad,actual_new_loaded_CAD_files=len(actualcad),finite_cable=ref(ROOT/'validation/integrated/primaryP1_finitecable111b/summary.json'),old_carrier_rejected=ref(ROOT/'validation/integrated/primaryP1_cablepullback111a/summary.json'),independent18row_audit=ref(ROOT/'validation/integrated/primaryP1_bendcarrieraudit111a/summary.json'),conditional_coupled_rod=ref(rodpath),conditional_coupled_rod_checks=rod['checks'],poses=poses,EI_Nmm2=s['assumptions']['EI_cases_Nmm2'],EI_is_conditional_not_finished_rope_rating=True,old_carrier_missing_stationarity_Nmm=[r['max_stationarity_Nmm'] for r in audit['rows']],independent_carrier_residuals_Nmm=[r['max_stationarity_Nmm'] for r in ind['rows']],new_rod_pose_load_differences=[r['new_minus_old_held_rod_gradient_N_Nmm'] for r in ind['rows']],official_unchanged_release=ref(releasepath),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,accepted_physical_product_equilibria=0,whole_system_release=False,stage3_authorized=False,next_task_id=NEXT,next_mechanism=nextmechanism,child_executions=[ref(p) for p in execpaths],child_seconds=sum(r['elapsed_s'] for r in ex),exit_codes=[r['exit_code'] for r in ex],timeouts=sum(r['timeout'] for r in ex),STOP_count=sum(r['STOP'] for r in ex),owned_children_reaped=True,owned_children_remaining=0,running_tasks=0,source_pins_unchanged=True,criteria_unchanged=True,failures_preserved=[dict(execution=ref(execpaths[i]),exit_code=r['exit_code'],timeout=r['timeout']) for i,r in enumerate(ex) if r['exit_code']!=0],known_execution_failures=['Exec01 NumPybool JSONserialization TypeError; original partialsummary/curves/log preserved, new111b castsbool explicitly. Invalidpartialsummary is preserved but not submitted as researchresult.','Exec03 OpenCascade default freepipe sweep died SIGSEGV(-11); emptylog/producer/curve preserved. New fixedbinormal PipeShell in separate111b/c sources uses physical endpoint tangents, not a cablegap.','Exec09 and101112 slip finitecable BRep defaultvolume exceed unchanged1e-6 check despite valid onecontinuoussolid/wholelength.101sample contrast did not cure this; no threshold change/adaptive result override.'],remaining_physics=['Actual drum curvature transition needs finitebending contact/free departure. Artificial tangentclamp returns unprovided couple and explicitly cannot certify continuousloadpath.','Conditional EI4.422147938/592.116584124Nmm2 are contrasts, not certified7x7bounds;193GPa engineering assumption,49equal.5/9mm wires vs lockedgross. Actualrope metallfill/EI/extension/swage/bend/pullout/fatigue null.','Full3Drod/Frame/Root/productMount/fixture elastic equilibrium, materialallowables,mesh1percent,time.1percent,history,globalenergy absent or historicalFAIL. No interpolation or energy0 may create PASS.','DIN985nut/bolt selfweight thread/flank/core/bending/bore transfer still unqualified. Axial-onlyconnector cannot silently carry weight. Existing finitefootprint eccentricity/keys unchanged.','Motor protectedpeak/currentcutoff/delay/jamenergy/duty, actualcontinuousstroke, Stage1 and finalsame-revision3Finger remain unqualified.'],alternatives=[dict(id='A',mechanism='Reuse finitebending freecable and existing massive spatialcontact methods with actual free drumdeparture then recouple currentproduct',selected=True,blocker='Needs actual finite distributed contact/curvature/length/force closure and sourcefinished EI/retention;111artificialclamp cannot be released.'),dict(id='B',mechanism='Source-backed articulated finishedcable outlet to reduce stemendmoment',selected=False,blocker='No equivalent rated.5mm finished assembly with actualreceiver/bore/retention/geometry identified; requires realproductCAD and loadpath redesign, not hiddenhinge.'),dict(id='C',mechanism='Different catalogued finishedwire/terminal',selected=False,blocker='Differentrope diameter/termination requires groove/receiver/strength changes; cannot silently violate current.48..52mm criteria or borrow existingP1PASS.')])
packpath=ROOT/'validation/integrated/primaryP1_loaded_specimen111a/summary.json';pack=read(packpath)
summary.update(whole_loaded_product_and_fixture=ref(packpath),whole_loaded_product_CAD=pack['actual_loaded_CAD'][0],whole_loaded_fixture_CAD=pack['actual_loaded_CAD'][1],independent_conditional_rod=ref(rodauditpath),independent_conditional_rod_force_N=rodaudit['independent_force_N'],same_coupled_rod_pose_actual_assembly=ref(finalcadpath),same_coupled_rod_pose_exact_queries=finalcad['exact_queries'],same_coupled_rod_pose_intersections=finalcad['intersections'],same_coupled_rod_pose_assembly_checks=finalcad['checks'],necessary_root_drive_mount_ground_cuts=ref(loadpath),necessary_cut_checks=load['checks'],conditional_operating_drive=load['drive'],conditional_Root_applied_N_Nmm=load['Root_applied_N_Nmm'],volume_integration_contrast=ref(ROOT/'validation/integrated/primaryP1_cablevolume111a/summary.json'))
dump(out/'summary.json',summary)
updates={
 'bearing_ratings_reactions':'New actual carrier contact-port reactions recoupled to finitecable force/endmoment and independent18row check. Pointport feasibility is not finite elastic bearingpressure/source rating.',
 'cad_model_match':'Actual finitecable and wholewire STEP/STL generated on same P1 with exact endpoint tangents/fullroute length. Slip defaultvolumeFAIL and actualassembly results retained; no continuousstroke/3Ddeformed/tolerance certificate.',
 'continuous_load_path':'Finitecable endmoment cannot be silently carried by old string. Actual carrier recoupled; conditionalrod contrast retains explicitly UNPROVIDED drumclamp. Nutthreadgravity and fullFrame/fixture closure remain.',
 'finger_structure':'Conditional existing64element rod recoupling receives finitecable force/moment/extra length. Unprovideddrumboundary and fullspatialFrame/rod/sourceallowables/mesh prevent physicalqualification.',
 'numerical_convergence':'Independent freecable force/moment, tighterBVP and real18row derivatives checked. SlipBRepdefaultvolumeFAIL. No transfer to1percentFrame mesh/.1percenttime/history/globalenergy.',
 'motor_alignment_reactions':'New actual free-span drum wrench contrasts recorded. Unprovidedwrap curvature couple and host elasticreactions remain unqualified.',
 'motor_running_torque_speed':'Finitebending changes actual free-span drumwrench; old stringcurrent/rpm cannot certify new mechanism. Sourceprotectedpeak/duty/continuousstroke remains absent.',
 'pin_drum_strength':'Unprovided finitewrapcouple measured; no ideal tangentclamp device or strength assigned. Sourceactualfloor10.93mm vs archived11.25mm centerline remains next sameproductmechanism.',
 'qualified_worst_case':'Four new actualloadedassembly scopes only; fullstroke/contact/material/bending/protectedpeak uncertainty and sourceallowables remain absent.',
 'tendon_force_stroke':'Same finishedwholewire length preserved with rotor pay-out and actual finiteendforces/moments. New clampedrod contrast is not actual finitecontact operatingstroke certificate.',
 'tendon_stiffness_strength':'193GPa/49equalwire and lockedgross EI are explicitconditional contrasts, NOT source7x7bounds. Actual strandmetal/EI/minbend/swagepullout/fatigue absent.',
 'terminal_retention':'Actual outlet tangent discontinuity removed in finitewire CAD. This is not swage/boltthread/nylon/selfweight retention qualification; originalinterferences and newresults preserved.'}
gates=[]
priorg=read(ROOT/'models/primary_system_gate_state110_locknut.json')
for g in priorg['gates']:
 gg=copy.deepcopy(g);gg.update(status='UNQUALIFIED',newly_satisfied=False,progress=updates.get(g['id'],'No new certificate for thisgate. Preserve prior110 limitations and actual111 conditional loads/CAD scope; all original physicalcriteria/Stage1/final3Finger remain.'),prior_gate_progress=g.get('progress'),evidence=g.get('evidence',[])+[ref(out/'summary.json')]);gates.append(gg)
dump(out/'system_gate_updates.json',dict(candidate_reference=ref(CP),gates=gates,newly_qualified_system_gate_ids=[],whole_system_release=False))
gstate=ROOT/'models/primary_system_gate_state111_finitecable.json';dump(gstate,dict(status=summary['status'],candidate=ref(CP),predecessor=ref(ROOT/'models/primary_system_gate_state110_locknut.json'),criteria=priorg['criteria'],gates=gates,whole_system_release=False,stage3_authorized=False))
state=copy.deepcopy(prior);state.update(whole_loaded_product_and_fixture=ref(packpath),whole_loaded_product_CAD=pack['actual_loaded_CAD'][0],whole_loaded_fixture_CAD=pack['actual_loaded_CAD'][1],status=summary['status'],selected_task_id=TASK,next_task_id=NEXT,current_evidence=ref(out/'summary.json'),system_gate_state=ref(gstate),current_cycle_gate_updates=ref(out/'system_gate_updates.json'),current_cycle_actual_CAD_changed_files=[],current_cycle_loaded_CAD=actualcad,nominal_candidate_unchanged=True,current_physics_status=summary['remaining_physics'],next_mechanism=nextmechanism,newly_qualified_system_gate_ids=[],remaining_gates=ids,accepted_physical_product_equilibria=0,whole_system_release=False,stage3_authorized=False,latest_cycle111=ref(out/'summary.json'),prior_state_receipt=ref(out/'source_receipt.json'))
for p in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/p,state)
prior_next=read(out/'prior_NEXT_TASK.json')['next'];nt=copy.deepcopy(prior_next);nt.update(id=NEXT,status='READY',priority=-3030,hypothesis=nextmechanism,concrete_first_step=nextmechanism,parent_candidate=ref(CP),target_candidate=ref(CP),parent_result=ref(out/'summary.json'),primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),known_blockers=summary['remaining_physics'],result=None,reason=None,next=None,consecutive_runs=0,last_run_utc=None)
queue=read(ROOT/'INTEGRATED_TASKS.json');selected=[t for t in queue['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='ACTUAL_PRODUCT_VALIDATED_UNQUALIFIED_PARTIAL_MECHANISM',result=str((out/'summary.json').relative_to(ROOT)),reason='Actual finitecable solids/forces,14DOFcarrier and conditional64elementrod recoupling with fullassembly failures. Artificialdrumclamp/finitecontact/terminalthreadweight unresolved; taskphysicalobjective not complete.',next=NEXT,consecutive_runs=1);assert not any(t['status']=='RUNNING' for t in queue['tasks']);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=ref(ROOT/'PRIMARY_PRODUCT.json'),current_candidate=ref(CP),latest_cycle=111,latest_cycle111=ref(out/'summary.json'),whole_system_release=False);dump(ROOT/'INTEGRATED_TASKS.json',queue)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=state['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='NoStage3/no recursive launches/Gitwrites; Supervisor alone saves exactbytes; all earlier evidence immutable.'))
text=f'''# P1 actual finite cable CAD and load recoupling — cycle111

Starting Git `{HEAD}`. Exact selected task `{TASK}`.
ONE primary `primaryP1_locknut110a`,102parts/84product18fixture, separate from failedAO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→Ground remains primary.
Replaceablecartridge, distalPETslide,3Finger/futurejamming preserved.
Candidate `{ref(CP)['path']}` SHA256 `{sha(CP)}`; all102sourceSTEP identities
checked. No nominal part substitution. Reviewable wholeloadedproduct84 and
fixture18 are exported separately in `primaryP1_loaded_specimen111a/ACTUAL_PRODUCT.step`
and `TEST_FIXTURE.step`, with102logicalpart derivations/BOMgroups. These retain
explicit sector/rigid/conditionalcable representations; not a manufacturingrelease.
Actual new loaded cable/assembly solids:
{len(actualcad)} STEP/STL files, hashes in `primary_cycle111_record/summary.json`.

ACTUAL_PRODUCT_VALIDATION, not prose-only progress: massive3D inextensible finite
bending freecable at actual NI000032 exit and drum point, with both endpoint
tangents; same.5mm envelope and wholefinishedroute length. Extra arc length is
consumed by explicit rotor pay-out, no cablegap/shortening/boreenlargement.
Conditional EI=4.422147938 and592.116584124Nmm² from assumed193GPa,49equal.5/9mm
wires or lockedgross section. These are contrasts, NOT certified7x7bounds.
ActualEI/metalfill/extension/minbend/finishedswage/bore/pullout/fatigue remain null.

Original30/40/50carrier poses reject new bendingloads: after refitting positive
oldbearing reactions, stationarity residuals {summary['old_carrier_missing_stationarity_Nmm']}Nmm,
criterion unchanged1e-8. Independent free-segment fullforce/moment and tighterBVP
checks are in `primaryP1_cablepullback111a`.
New14DOFcarrier calculations include actual cableendmoment/bodyweights and all
physical inequalities. Independent real5point derivatives cover ALL18rows
(14carrier+4rodpose), residuals {summary['independent_carrier_residuals_Nmm']}Nmm.
The changed4rodpose loadrows are reported, not cancelled with invented supports.
New same64element rod/contact +14DOFcarrier finitecable/extra-length contrast:
`primaryP1_bendrod111_50slip/summary.json`; checks {rod['checks']}.
Independent conditionalrod force residual {rodaudit['independent_force_N']:.8g}N,
originalcriterion1e-8. Rebuilt SAMEnewrodpose finitewire and exactallpart assembly:
{finalcad['exact_queries']}queries, intersections {finalcad['intersections']}.
Necessary Root/drive/productMount/fixture sixwrenchcuts include measured cable
endmoments and independently integrated freecableweight, not fictitious action-
reaction cancellation. Cutchecks {load['checks']}; conditional torque
{load['drive']['torque_Nm']:.9g}Nm/current{load['drive']['archived_typical_current_A']:.9g}A/
{load['drive']['archived_typical_speed_rpm']:.9g}rpm are archivedtypical, not device ratings.
Wrapped/tailcable/rotor/remaininghostgravity and elasticcontact are incomplete in
thosepartialcuts; sourceallowables/preload/protection remain unknown.
It retains an explicitly UNPROVIDED artificial drum tangentclamp and cannot
qualify complete physicalproductequilibrium. Free-to-wrap curvature jump needs
actual finitebending drumcontact/departure. Archived11.25mm centerline remains
different from actual10.93mmfloor+.25mmradius=11.18mm; not hidden as a fit.

Actual finitewire CAD results and fresh fullhardware/PET/Rail/object/wholewire/
rotor/service checks:
'''
for r in poses:text+=f"- {r['case']}: carrier residual {r['carrier_stationarity_Nmm']:.6g}Nmm; swivel change {r['swivel_change_rad']:.6g}rad; full exact queries {r['exact_queries']}, intersections {r['intersections']}; wirechecks {r['wire_checks']}.\n"
text+=f'''
Singlecontinuoussolid/endposition+tangent/wholelength scopes do not establish
wholeproductforce/energy closure. Independent adaptivevolumecontrast is recorded separately (primaryP1_cablevolume111a),
without overriding original producerdefaultresults. Slip defaultvolume FAIL remains at original
1e-6, including101sample contrast; no adaptivevolume/threshold override.
Fresh111discrete assembly scopes do not erase original11050WIRE/nippleFAIL or
prior109failure. No continuousstroke/CCD/full3DFrame/tolerance/3Finger certificate.
Actualnutthread/flank/core/bending/bore selfweight transfer still unresolved;
axial-onlyconnector cannot carry new DIN985nutgravity. Retainedclamp/nylon/proof/
preload/tooltorque/sourceallowables unknown. No oldlocalPASS promoted.

Failures preserved: exec01 NumPybool JSONserialization error and originalpartial
summary; exec03 OpenCascade sweep SIGSEGV(-11), originalemptylog/curve/source;
new fixedbinormal PipeShell uses separate111b/c sources. All nonzero analysis
exits (including physicalFAILs) and rawresults remain in exactmanifest.
{len(ex)} bounded analysis children;4GiB/420s each, actual cumulative childwall
{summary['child_seconds']:.6f}s. Exits {summary['exit_codes']}; timeouts
{summary['timeouts']}, STOP {summary['STOP_count']}; allreaped,ownedchildren0,RUNNINGtasks0.
Unchanged official releaseaudit remains NOTQUALIFIED. Hardware NOTMEASURED.
No purchase/credentials/paidprovider/SDK/subagents/recursive launches/Gitwrites.
Pinned manager/security/save/guard/gate sources and physicalcriteria unchanged.
Supervisor save PENDING; worker does not gitadd/commit.

Newlyqualified0; ALL22 UNQUALIFIED: {', '.join(ids)}.
Gate-specific blockers/evidence: `primary_cycle111_record/system_gate_updates.json`.
NoStage3. Concrete next task `{NEXT}`:
{nextmechanism}
'''
for p in [ROOT/'CHECKPOINT.md',ROOT/'AUTONOMOUS_RESUME.md']+[REPO/x for x in ['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md','product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md']]:
 p.write_text(text+'\n---\n\nHistorical record preserved below; cycle111 above takes precedence.\n\n'+p.read_text())
dump(out/'checkpoint.json',dict(summary=ref(out/'summary.json'),checkpoint=ref(ROOT/'CHECKPOINT.md'),next_task=ref(ROOT/'NEXT_TASK.json'),primary=ref(ROOT/'PRIMARY_PRODUCT.json'),all_children_reaped=True,owned_children_remaining=0,running_tasks=0,source_pins_unchanged=True))
print(dict(summary=ref(out/'summary.json'),executions=len(ex),child_seconds=summary['child_seconds'],remaining_gates=22,actual_loaded_CAD_files=len(actualcad)))
