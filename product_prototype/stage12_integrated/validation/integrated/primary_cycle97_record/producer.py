"""Cycle97 exact actual product record; no Git writes or trusted policy changes."""
import json,shutil,subprocess,copy
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_crossbar96d_constructive_toolcompatible_ear_blend_and_objective_contact_coupling97'
NEXT='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98'
HEAD='a23ee273b3c1baced394aaccd54387a291ece3e6'
rt=ROOT/'runtime/goal_authorized_20261127_7';checkpoint=json.loads((rt/'checkpoint_before97.json').read_text());assert checkpoint['HEAD']==HEAD;assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
pins=json.loads((rt/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items())
out=ROOT/'validation/integrated/primary_cycle97_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
mutable=[ROOT/x for x in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','NEXT_TASK.json','INTEGRATED_TASKS.json','CANDIDATE_RELEASE_STATUS.json','CHECKPOINT.md']]+[ROOT.parent/'reports/CHECKPOINT.md',ROOT.parent/'reports/AUTONOMOUS_RESUME.md',REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md']
for p in mutable:
 dest=out/('prior_'+str(p.relative_to(REPO)).replace('/','__'));shutil.copyfile(p,dest);assert sha(p)==sha(dest);prior[str(p.relative_to(REPO))]=ref(dest)
dump(out/'prior_state_receipt.json',dict(source='Actual workspace before cycle97 state updates',HEAD=HEAD,manager_checkpoint=ref(rt/'checkpoint_before97.json'),prior_files=prior))
cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());candidate=ref(cp);assert all(ref(REPO/q['path'])==q for q in D['part_references'].values())
b=ROOT/'validation/integrated'
def read(tag):return json.loads((b/tag/'summary.json').read_text())
def result(tag):return ref(b/tag/'summary.json')
tags=['primaryP1_reliefcadaudit97','primaryP1_relieftool97','primaryP1_reliefindexed97','primaryP1_reliefindexed97b','primaryP1_reliefrunouttool97','primaryP1_reliefrod97_40','primaryP1_reliefrodaudit97','primaryP1_reliefframe97_h1c25','primaryP1_reliefframe97_h05c25','primaryP1_reliefframeaudit97','primaryP1_reliefslip97','primaryP1_reliefowner97b','primaryP1_reliefowner97c','primaryP1_reliefobjective97','primaryP1_reliefgeometry97','primaryP1_reliefwire97','primaryP1_release97']
execs=[]
for p in sorted(b.glob('primary97_exec*/execution.json')):
 e=json.loads(p.read_text());assert e['reaped'];execs.append(dict(record=ref(p),**e))
assert len(execs)==19;rod=read('primaryP1_reliefrod97_40');audit=read('primaryP1_reliefframeaudit97');owner=read('primaryP1_reliefowner97c');objective=read('primaryP1_reliefobjective97');slip=read('primaryP1_reliefslip97');oldstate=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=oldstate['remaining_gates'];assert len(gates)==22
failures=[dict(kind='ACTUAL_EXECUTION_NONZERO',execution=e['record'],exit_code=e['exit_code'],log=e['log'],timeout=e['timeout']) for e in execs if e['exit_code']]
failures.extend([dict(kind='EXCLUDED_OWNER97B_CURVED_WEIGHT_INDEX',result=result('primaryP1_reliefowner97b'),reason='Used len(features)+i instead of len(features)+2+i, omitting two actual bolt rows from curve reaction indexing. Geometric primitives remain diagnostic, but this result is NOT accepted physical reaction-weight evidence. Corrected97c is separate immutable execution.'),dict(kind='FINITE_DEFORMED_WRENCH_FAIL',results=[result('primaryP1_reliefframe97_h1c25'),result('primaryP1_reliefframe97_h05c25')],values_Nmm=[read('primaryP1_reliefframe97_h1c25')['max_finite_deformed_wrench_N_Nmm'],read('primaryP1_reliefframe97_h05c25')['max_finite_deformed_wrench_N_Nmm']]),dict(kind='BODY_MESH_FAIL_1PERCENT',result=result('primaryP1_reliefframeaudit97'),pairs=audit['mesh_pairs']),dict(kind='NO_VALID_FROZEN_ACTIVE_NORMAL_STATIC_BRANCH',result=result('primaryP1_reliefslip97'),branches=slip['evaluated_branches'],passing=slip['conditional_static_branches_passing'],scope='Only source active-normal/contact set and zero initialoffset; not proof no physical equilibrium exists. Active set must be allowed to change; do not recycle failed allstick/source branch as PASS.')])
dump(out/'failures.json',failures)
mechanism='Continue ONE primaryP1_relief97a102parts84product18fixture Motor-to-Ground. Retain constructive R.35 toroidal ear runouts and full R.5 PET bar,10capturefaces/8mm2split/bore/head/nut/cartridge/PETslide/3Finger/jamming. Source-tool25bar+18actualrunout samples now have clear indexed poses, but continuous CAM/holder/tolerance/Stage1 remain. Reuse actual937 current rigid-owner signedgap/torque derivatives in primary_relief_owner97c plus existing objectiveBiot/deformedsplit law. Before objective Frame/rod re-equilibrium, implement matching moving finite hexnut/conicalhead/bore/PET-width footprints and ownership/rotation pullbacks; keep active normal set free to release/reactivate. Current h.5 allstick fails complementarity/stick and all27 tested frozen-normal friction branches FAIL; do not delete original normal equations or add corrective force/moment. New field finitewrench .001739593Nmm FAIL, body1to.5 energy25.226percent/motion22.847percent FAIL1percent. No finercontact-only masking. Source typical drive .0263622192Nm/.337194A remains conditional; advance actual protectedpeak sensing recirculation/powerfail/ARM/windingL/shutdown-delay/energy bounds independently, no installedcap claim. Retainedclamp/source-minima/physicalmass/selfgravity/RootMotorhost/fullstroke/changedStage1/finalsame-revision3Finger/time.1percent/globalenergy/all22 remain. NoStage3.'
summary=dict(status='ACTUAL_P1_CONSTRUCTIVE_EAR_RUNOUT_AND_CURRENT_OWNER_LOAD_PATH_PRIMITIVES_ALL22_UNQUALIFIED',task_id=TASK,next_task_id=NEXT,starting_HEAD=HEAD,candidate_reference=candidate,producer=ref(out/'producer.py'),manager_checkpoint=ref(rt/'checkpoint_before97.json'),prior_state_receipt=ref(out/'prior_state_receipt.json'),part_count=102,product_parts=84,test_fixture_parts=18,actual_changed_CAD=D['changed_CAD_files'],unchanged_part_STEP_count=101,removed_Front_volume_mm3=D['removed_volume_mm3'],continuous_bar_preserved=D['checks']['entire_actual_continuous_bar_present'],assembly_checks=D['checks'],actual_evidence=[ref(ROOT/'cad/exports/primaryP1_relief97a/summary.json')]+[result(t) for t in tags],excluded_evidence=[result('primaryP1_reliefowner97b')],tool_scope=dict(radial25_failed=7,radial_ball_gouges=0,indexed_bar25_failed=0,actual_runout18_failed=0,continuous_CAM_qualified=False),conditional_operating_load=dict(command_deg=40,normal_N=rod['normal_N'],tendon_N=rod['tendon_N'],rod_force_N=rod['force_N'],hypothetical_mass_kg=.1,gravity_share=3,mu_ASSUMED=.4,physical_selfgravity_included=False),fresh_frame=dict(meshes_mm=[1,.5],contact_size_mm=.25,body_mesh_pairs=audit['mesh_pairs'],finite_wrench_Nmm=[read('primaryP1_reliefframe97_h1c25')['max_finite_deformed_wrench_N_Nmm'],read('primaryP1_reliefframe97_h05c25')['max_finite_deformed_wrench_N_Nmm']],complete_product_equilibrium=False),objective_scope=dict(rigid_owner_rows=owner['rows'],rigid_owner_max_virtualwork_error=max(q['virtual_work_error'] for q in owner['classes']),existing_Biot_split_max_virtualwork_error_N=max(q['error_N'] for q in objective['virtual_work']),objective_force_change_N=objective['objective_force_change_N'],new_equilibrium_solved=False,hardware_unit_probes_are_not_physical_reactions=True,moving_footprint_boundaries_implemented=False),static_friction=dict(evaluated_frozen_normal_branches=slip['evaluated_branches'],passing=slip['conditional_static_branches_passing'],committed_plastic_loss_J=None),failures=ref(out/'failures.json'),executions=execs,execution_count=len(execs),recorded_child_seconds=sum(e['elapsed_s'] for e in execs),timeouts=sum(e['timeout'] for e in execs),STOP_events=sum(e['STOP'] for e in execs),owned_analysis_children_reaped=all(e['reaped'] for e in execs),source_pins_unchanged=True,solved_local_mechanisms=['Constructive real ear-root removal preserves entire actual integralbar and eliminates four source-ball gouges.','Actual102solid nominalassembly/10capturefaces/full8mm2split/bore/head/nut/slide and40sampledassemblyapproaches retained.','25originalbar and18actualrunout exposedsource-tool sample poses each have a valid clear indexed orientation.','Fresh conditional40 nonlinearrod/independentloadedPET-Rail-rigid-objectBRep and actualcable/rotor checks; newwholeFrontBackFEM, not oldoperator.','937currentowner analytic gaps/torques plus existing objectiveBiot/deformedsplit primitive virtualwork/rigidinvariance validated, not assembledequilibrium.'],newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,whole_system_release=False,stage3_authorized=False,next_mechanism=mechanism,hardware_status='HARDWARE_NOT_MEASURED')
dump(out/'summary.json',summary);sref=ref(out/'summary.json')
# Preserve original gate definitions/criteria and append current bounded evidence.
gateold=json.loads((ROOT/'models/primary_system_gate_state96_crossbar.json').read_text());gate=copy.deepcopy(gateold);gate.update(status='ACTUAL_P1_RELIEF97A_ALL22_UNQUALIFIED',candidate=candidate,predecessor=ref(ROOT/'models/primary_system_gate_state96_crossbar.json'),criteria_unchanged=True,newly_qualified_system_gates=[],whole_system_release=False)
reasons={
'cad_model_match':'Fresh102validsingle/newassembly/10capturefaces/8mm2split/40approach/loaded40BRep/wire local checks. DeformedFrame/finitewidth/RootMotorhost/fullstroke/final3Finger match remains unqualified.',
'changed_stage1_revalidation':'Constructive actualR.35toroidal ear runouts;25bar+18runout clear indexed sourceball/neck/shank sample poses. Radial7FAIL and firstindexed2FAIL preserved. ContinuousCAM/holder/runout/tolerances/shop/materialminima/changedStage1 unqualified.',
'continuous_load_path':'Actual Motor-Drum-Tendon-Finger-Root-productMount-fixture-externalplate preserved102parts. Fullobjectivecontact/retainedclamp/RootMotorhost/freebody/physicalselfgravity/capacity not qualified.',
'numerical_convergence':'New body1to.5 energy25.226percent/motion22.847percent FAIL1percent; finecomplementarity/stickFAIL. Priorcontact/rodpartition/time/globalenergyFAIL not cleared. No finercontact masking.',
'static_dynamic_consistency':'Currentfinitewrench.00125333/.00173959NmmFAIL.937currentowner andobjectiveBiot/splitprimitives verified; savedlinearfieldNOTobjectiveequilibrium.27frozennormalfrictionbranches0pass; nohistory/dynamics/globalenergy.',
'finger_structure':'ActualR.5integralbar retainedwith.438672mm3earrelief, newwholeFrontBackFEM. Body/finitewrench/activecontact/allowables/retainedclamp fail or unresolved; no strengthPASS.',
'root_palm_strength':'ProductMount/fixture andsource-backedpositivecartridge unchanged. Actualretainedclamp/RootMotorhostcompliance/physicalmass/selfgravity/protectedpeak/certifiedmaterial remain missing.',
'overload_protection':'UninstalledINA300+latch/DRV8833 staticwindow remains conditional; recirculationblindness/powerfail/ARM/windingL/delay/faultenergy not qualified. No actualprotectedpeak or dutycap.',
'motor_running_torque_speed':'Fresh40T2.343308N andactualcable/rotor localchecks. Archivedtypical .0263622192Nm/.337194A is conditional, not protectedpeak/duty/fullstroke motorqualification.',
'physical_mass_inertia':'Actual84product/18fixture separatedSTEP/BOM/volumes retained. Certifieddensity/fastener-material/rotor inertia/physicalmass andselfgravity remain null/unqualified.',
'qualified_worst_case':'Actualsource-tool/load/newmesh/staticbranch failures preserved. Fullstroke/contact/friction/material/protectedpeak/load-envelope and finalsame-revision3Finger unresolved.',
'stage3_handoff':'All22UNQUALIFIED and unchangedofficialgateINTEGRATED_NOT_QUALIFIED. No integrated release,Stage3 blocked.',
'terminal_retention':'10Railcapturefaces/full8mm2split/head/nut/bore actualneighbourhoods unchanged. Changedears,newFEM/movingfootprint/currentnormalactivechange/retainedclamp/sourceallowables/strength remain unqualified.',
 'tendon_force_stroke':'Freshactual40wire STEP/STL/rotor androd localchecks; fullstroke/freeobject/final3Finger/historyloss/protectedpeak still unqualified.'}
for g in gate['gates']:
 assert g['status']=='UNQUALIFIED';g['reason']=reasons.get(g['id'],'Originalcriterion retained. Unchangedsourcebackedstandardparts andfreshconditional40loads do not qualify ratings/materialminima/retainedpreload/bearing/shaft/pin/coupling/capacity under fullstroke/protectedpeak/coupledRootMotorhost.');g['evidence']=[sref]
gpath=ROOT/'models/primary_system_gate_state97_relief.json';assert not gpath.exists();dump(gpath,gate)
state=dict(status='ACTUAL_P1_CONSTRUCTIVE_RELIEF97A_ALL22_UNQUALIFIED',primary_id='P1',primary_product=True,revision=D['revision'],candidate=candidate,candidate_reference=candidate,definition=candidate,parts=102,product_parts=84,test_fixture_parts=18,actual_part_references=D['part_references'],exports=D['exports'],separate_exports=D['exports'],assembly=D['assembly'],BOM=D['BOM'],actual_changed_CAD=D['changed_CAD_files'],current_cycle_actual_CAD_changed_files=D['changed_CAD_files'],CAD_this_cycle=D['changed_CAD_files'],historical_previous_state=prior[str((ROOT/'PRIMARY_PRODUCT.json').relative_to(REPO))],previous_AO_preserved=True,adopted_reference=candidate,official_baseline_unchanged=True,working_design_selected=True,integrated_release_adopted=False,physical_model='ONE102partP1 actualconstructiveR.35toroidalearrunouts/fullR.5PETbar; standarddrive,cartridge/distalsliding/3Finger/jamming retained. Separate84product18fixture. Actualgeometricworkingrevision,notrelease.',load_BC='Freshconditional100g/3/mu.4/idealRoot/rigidcapturedRail/zero retainedpreload/typicalmaterial nonlinearrod andnewwholeFrontBacksmallstrainFEM. Allstick/frozennormalfriction andfinitewrenchFAIL; objectiveowner937 andBiot/splitprimitive tests are NOT equilibrium. Physicalselfgravity/movingfootprint/history/globalenergy not solved.',material_contract=oldstate['material_contract'],extension=oldstate['extension'],remaining_gates=gates,newly_qualified_system_gate_ids=[],hardware_status='HARDWARE_NOT_MEASURED',powered_status='NOT_POWERED',whole_system_release=False,release=False,current_evidence=[sref]+[result(t) for t in tags if t!='primaryP1_reliefowner97b'],current_geometry_contract=ref(ROOT/'models/primary_relief97_current_geometry.json'),system_gate_state=ref(gpath),latest_cycle97=sref,selected_task_id=TASK,next_task_id=NEXT,current_physics_status=summary['fresh_frame'],next_mechanism=mechanism,historical_fields_not_current_evidence='All earlier field/operator/scalar/proof records preserved in prior state; no inherited scalar reused as current geometry/load certification.')
for p in [ROOT/'PRIMARY_PRODUCT.json',ROOT/'CURRENT_CANDIDATE.json']:dump(p,state)
oldnext=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];newtask=copy.deepcopy(oldnext);newtask.update(id=NEXT,status='READY',priority=-2900,hypothesis=mechanism,concrete_first_step=mechanism,parent_candidate=candidate,target_candidate=candidate,target_revision=D['revision'],parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),last_run_utc=None,consecutive_runs=0,result=None,reason=None,next=None,known_blockers=['Movingfinitefootprint/widthboundary/currentnormalactivechange notintegrated; fineallstick/frozen27branchesFAIL; finitewrenchFAIL.','Body1to.5energy/motionFAIL1percent; time/history/globalenergy/physicalmass/selfgravity/RootMotorhost/Stage1/3Finger/all22unqualified.','Source-tool43finiteexposedposes are notcontinuousCAM/holder/tolerance; protectedpeakrecirculation/powerfail/windingL/delay/energy still unknown.'])
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[t for t in queue['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='DESIGN_CHANGE_COMPLETED_UNQUALIFIED',result=sref,reason='ActualconstructivetoroidalearrunoutCAD andfreshactualproductload/assembly/tool/objectiveprimitiveresults. Allfailurespreserved; no22gatePASS.',next=NEXT,consecutive_runs=1);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(newtask);queue.update(current_primary=candidate,current_candidate=candidate,latest_cycle=97,latest_cycle97=sref,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in queue['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',queue)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=newtask,running_task_records=[],resume_command=mechanism,warning='ONEactualP1; noStage3; all failures immutable.'))
dump(ROOT/'CANDIDATE_RELEASE_STATUS.json',dict(status='ACTUAL_P1_ALL22_UNQUALIFIED',revision=D['revision'],candidate=candidate,parts=102,product_parts=84,test_fixture_parts=18,system_gate_state=ref(gpath),qualified_stage2_gate_count=0,required_stage2_gate_count=22,gates=gate['gates'],actual_cycle97=sref,official_unchanged_gate=result('primaryP1_release97'),whole_system_release=False,stage3_authorized=False,hardware_status='HARDWARE_NOT_MEASURED'))
text=f'''# Actual P1 constructive ear runout and current owner load paths — cycle97, 2026-11-29 KST

Actual starting HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary **primaryP1_relief97a**,102parts:84product/18fixture, separate from failed AO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate retained.
Proven standard drive/fasteners, cartridge, distal PET sliding and3Finger/jamming extensions retained.
Actual changed CAD: new `cad/exports/primaryP1_relief97a/F0_TERMINAL_FRONT.step` and STL,
102part assembly/BOM plus separated product/fixture exports;101other STEP references unchanged.
Definition SHA256 `{candidate['SHA256']}`.
Constructive two toroidal ear runouts, majorR.85/minorR.35mm at X48.5/Z-84.5/Y±5.55,
remove {D['removed_volume_mm3']:.12g}mm3 of actual Front. Whole R.5mm/Y-7.3..7.3 integral PET bar remains.
This is explicit sourceball-sized Boolean geometry, no repeated blind automaticfillet.
Fresh102validsingle solids/allpair clear, STEPvolume roundtrip and fullbar preservation checks pass.
Independent10capturefaces/full8mm2split/bore/head/nut/PETslide identity and40sampledapproaches pass.
Fresh current geometry contract excludes inherited oldproof/scalars; actual Guard flats25mm2 each.

SourceMRB230R.35 radial25poses still7FAIL but spheregouges now0, versus old4.
First indexed orientation alternatives cleared23/25,2undersideroot poses stillfailed.
Combined X/Y indexed tilts then cleared all25actualbar samples. A separate two-sidedclassifier
found18actual exposed toroidalrunout samples; all18 have clear sourceball/neck/shank envelopes.
Everyfailedorientation preserved. No fullcontinuousCAM/holder/runout/tolerance/shop/Stage1 PASS.

Fresh40 nonlinearrod reference N={rod['normal_N']:.12g}N,T={rod['tendon_N']:.12g}N,
forceerror{rod['force_N']:.6g}N; independentprimitiveJacobian/force/energy and actualloaded
PET/Rail/rigid/objectBRep plusactualnewwire/rotor checks pass in their statedscope.
Same conditional100g/3,mu.4,typicalmaterials/idealRoot/rigidTerminal; nofullstroke/freeobject claim.
Actual entire newFront/Back meshes retain all original capture/split/bore/head/nut loadpaths.
Body1→.5mm energy25.22645percent/maxmotion22.84719percent FAIL original1percent.
Fineallstick complementarity/stick FAIL despite force/coneQP checks; physicalfriction enumeration
of27branches on sourcefrozenactivenormals yields0PASS. This is NOT proof no equilibrium exists;
normal release/reactivation andfinitegeometry must be integrated. Nohistoryreturn/committedloss.
Actualplasticloss remains null. Finite-deformedwrench .00125332697/.00173959317NmmFAIL.
No force/moment compensation or deletion of original normal equations.

Reused existing objectiveBiot tetra law and deformedBacktriangle/split owner-shapetorque;
freshcombinedvirtualwork error≤{max(q['error_N'] for q in objective['virtual_work']):.6g}N.
Implemented937actualcurrent capturedRail/PET-objectplane/borecylinder/conicalhead/hexnutplane
signedgap and rigidowner force/torque pullbacks. Material+owner virtualwork maxerror
{max(q['virtual_work_error'] for q in owner['classes']):.6g}; pairedcurrentwrench/finiterigidinvariance pass.
Hardware unitweights are diagnostic derivative probes, not solved bearing/head/nut reactions.
Movingfinitehexnut/seat/PETwidth boundaries andcontacttopology/history are not implemented.
Savedfield is NOT newobjectiveequilibrium; objectiveforce differs {objective['objective_force_change_N']:.12g}N.
Firstownerwrite FAILED numpybool JSONserialization; immutable log/traces preserved.
Owner97b omitted two boltrow offsets when weighting curve diagnostics; excluded from accepted
physicalreaction evidence. Separate corrected97c uses actual len(features)+2+i and is current.
No localidentity/primitive/linearwork is globalenergy or strength certification.

New summary `validation/integrated/primary_cycle97_record/summary.json`.
Newlyqualifiedsystemgates0; all22UNQUALIFIED: {', '.join(gates)}.
Unchanged officialgolden audit remains INTEGRATED_NOT_QUALIFIED. No Stage3/SOFA/hardware claim.
Source typical operatingdrive .0263622192Nm/.337194A remains conditional; installedprotectedpeak,
recirculation/powerfail/ARM/windingL/delay/faultenergy/duty notqualified. Materialminima,
retainedclamp/physicalmass/selfgravity/RootMotorhost/fullstroke/changedStage1/final3Finger remain.

All19bounded4GiB/420s ownedanalysischildren reaped, total{summary['recorded_child_seconds']:.6f}s,
timeouts{summary['timeouts']}/STOPevents{summary['STOP_events']}; RUNNINGqueue0.
Sourcepins unchanged; noSDK/C++/manager/security/gate edits,subagents/recursiveworkers,
purchase/credentials/paidprovider/hardware/push/historyrewrite/deletion/gitadd/commit.
Supervisor alone saves exact verified bytes via `runtime/goal_authorized_20261127_7/save_request97.json`.

Concrete NEXT `{NEXT}`:
{mechanism}
'''
for p in [ROOT/'CHECKPOINT.md',ROOT.parent/'reports/CHECKPOINT.md',ROOT.parent/'reports/AUTONOMOUS_RESUME.md',REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md']:
 p.write_text(text+'\n---\n\n'+p.read_text())
print(json.dumps(dict(summary=sref,candidate=candidate,child_seconds=summary['recorded_child_seconds'],executions=len(execs),newly_qualified=0,next=NEXT)),flush=True)
