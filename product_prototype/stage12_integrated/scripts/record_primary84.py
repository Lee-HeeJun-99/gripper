"""Cycle84 coherent P1 actual standard-length CAD and admissible load evidence."""
import json,pathlib,hashlib,subprocess,shutil
B=pathlib.Path('product_prototype/stage12_integrated');V=B/'validation/integrated';O=V/'primary_cycle84_record';R=B/'runtime/goal_authorized_20261127_7'
HEAD='e9850a036a8d61c07c2a448163d356916508e54f';TASK='goal_primary_splitlands83b_admissible_contact_and_joint_bound84';NEXT='goal_primary_threadreserve84a_preloaded_transfer_and_motion_envelope85'
def rd(p):return json.loads(pathlib.Path(p).read_text())
def put(p,d):pathlib.Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=pathlib.Path(p);name=p.relative_to(pathlib.Path.cwd()) if p.is_absolute() else p;return dict(path=str(name),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
pins=rd(R/'ledger.json')['source_pins'];assert all(ref(p)['SHA256']==h for p,h in pins.items())
C=B/'cad/exports/primaryP1_threadreserve84a/definition.json';D=rd(C);cr=ref(C);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values()) and all(D['checks'].values())
execs=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary84_*_execution/execution.json'))];assert len(execs)==len(list(V.glob('primary84_*_execution/plan.json'))) and all(q['reaped'] for q in execs)
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);assert not any(q.get('status')=='RUNNING' for q in queue['tasks'])
for p in [pathlib.Path('product_prototype/reports/CHECKPOINT.md'),pathlib.Path('reports/INTEGRATED_NEXT_TASKS.md')]:
 q=O/('prior_'+str(p).replace('/','__'));assert not q.exists();shutil.copyfile(p,q)
parentg=rd(B/'models/primary_system_gate_state83_splitlands.json');ids=[q['id'] for q in parentg['gates']];assert len(ids)==22
names=['primaryP1_threadinvariants84','primaryP1_threadassembly84','primaryP1_threadinstall84','primaryP1_threadconnector84','primaryP1_threadpreload84','primaryP1_corner84_2deg_n4','primaryP1_corner84_10deg_n4','primaryP1_corner84_10deg_n8','primaryP1_corner84_10deg_n16','primaryP1_corner84_10deg_n32','primaryP1_corneraudit84b_n16','primaryP1_corneraudit84b_n32','primaryP1_admissiblecut84b','primaryP1_drivecut84']
evidence=[ref(V/n/'summary.json') for n in names]
assert all(rd(V/'primaryP1_threadinvariants84/summary.json')['checks'].values()) and all(rd(V/'primaryP1_threadassembly84/summary.json')['checks'].values())
branch={n:rd(V/('primaryP1_corner84_10deg_n'+str(n))/'cases.json')[0] for n in [4,8,16,32]};fine=branch[32];comparisons=[]
for lo,hi in [(4,8),(8,16),(16,32),(4,32),(8,32)]:
 a,b=branch[lo],branch[hi];metrics={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['normal_N','tension_N','stored_energy_J']};comparisons.append(dict(meshes=[lo,hi],relative=metrics,all_metrics_below1percent=all(q<=.01 for q in metrics.values()),scope='Fixed28mm plane and10degree command, same typical material/Root/rigidTerminal/conditionalgravity. Not time/globalenergy/fullproduct convergence.'))
put(O/'spatial_comparison.json',dict(status='ACTUAL_P1_FIXED_COMMAND_LOCAL_REFERENCE_SPATIAL_CONTRASTS_NOT_GLOBAL_CERTIFICATE',sources=[ref(V/('primaryP1_corner84_10deg_n'+str(n))/'summary.json') for n in [4,8,16,32]],comparisons=comparisons,base_to_finest_qualified=False,whole_system_release=False))
cut=rd(V/'primaryP1_admissiblecut84b/summary.json');assert all(q['physical_sums_below1e8'] and q['negative_control_rejected'] for q in cut['cases'])
a16=rd(V/'primaryP1_corneraudit84b_n16/audits.json')[0];a32=rd(V/'primaryP1_corneraudit84b_n32/audits.json')[0];drive=rd(V/'primaryP1_drivecut84/summary.json')['load'];conn=rd(V/'primaryP1_threadconnector84/summary.json');pre=rd(V/'primaryP1_threadpreload84/summary.json');inv=rd(V/'primaryP1_threadinvariants84/summary.json');assembly=rd(V/'primaryP1_threadassembly84/summary.json')
nextmechanism=('Continue ONE primaryP1_threadreserve84a, same90parts72product18fixture, actual source-dimensional DIN7991 M3x12 tails and all88otherSTEPs. Retain1mm outboard tab backing/upper split compression lands, replaceablecartridge/PETsliding/3Finger/jamming. Existing free-material planar corner construction now independently verifies16element local10degree/28mm state;32element audit scope/results must be honored. Use accepted local-state hashes, never scalarSDF rejected states, and retain2degree mu.452FAIL plus4to32/base differences and coarseBRepFAIL. Next mechanism is ELASTIC PRELOADED TRANSFER AND MOTION ENVELOPE: apply the signed localframe guard/cable/gravity cut through actual finite Front/Back seats and measured CAD conicalhead/nut/nominalcore/engagement bounds using source-compatible BN6161076485 A2 dimensional identity; property70/reducedhead/thread/minimumallowables and installedpreload remain unknown. Conditional LP pressure1.6297MPa/boltallocation is not elasticstress/preload/capacity. Carry actual Root/Motor sixwrenches and running torque point into existing Root/Mount/host checks and source-backed motor duty/protectedpeak bounds; do not extrapolate one10degreepoint to fullstroke. Extend declared fresh geometric corner branches over physicalcontact transitions with primitive normalcones/allPET finitegeometry; explicit0..targetmotion friction/cable/sliding andcontact-loss conditions, spatial1percent andtime.1percent. No new general simulator or hidden Root/ties. Preserve Mountseatloss804.353066mm2,45of183conditionalcurrentFAIL,typicalmaterial/source/process/preload/host/globalenergy/final3Finger and all22UNQUALIFIED. NoStage3.')
failures=dict(status='CYCLE84_FAILURES_AND_SCOPE_LIMITS_PRESERVED',executions_with_nonzero_exit=[q for q in execs if q['exit_code']!=0],physical_failures=['Fresh4element scalarSDF10degree branch: force.000302775N,materialgap-1.309973um andPET/Front BRep1.781835mm3; inadmissible, never adopted or seeded.','Independent fresh2degree scalarSDF branch: force2.837059e-5N,materialgap-.128259um; no load adopted.','Fresh freecorner2degree branch solves residual1.2638e-13N but requiredmu.452272>.4 FAIL; no performancecredit.','Coarse4/8element corner BRep audits fail and base4to32 spatial differences exceed1percent. Fine16to32 local scalar metrics may pass, not global/time/energy/product convergence.','Golden official audit remainsINTEGRATED_NOT_QUALIFIED. All22currentP1gates remainUNQUALIFIED.'],implementation_failures=['First corner independent auditor incorrectly extracted [0] from SciPy1D numericalgradient and broadcast a scalar, spuriously large interfaceJacobian error; original source/results/log retained. Separate84b reshapes gradient and reports independent interface/corner/edge errors, with full fresh16/32BRep checks.','First admissible-cut producer had an unconditional zero return expression and SyntaxWarning. Its numeric outputs and log are preserved, but exit0 is not success evidence. Separate84b adds direct physicalN/Nmm sums and negativecontrol and returns failure when these fail.'],source_limits=['BN20 steel010.9 dimensional history differs from inherited A2-70 requirement. Dimension-compatible stainlessA2 BN6161076485 source drawing found, but property70/reducedhead/thread/lot proof remainsunknown; no material strength substitution.','Original currentCAD producer inherits contactguard status string from its adapter. Changed lists/verifieddelta show onlytwo actualstandard-length bolt solids; no newguard/material/Front change is claimed.'],all_prior_evidence_preserved=True,whole_system_release=False)
put(O/'failures.json',failures)
put(O/'mechanism_review.json',dict(status='SAME_P1_EXECUTED_MECHANISM_CONTINUATION',A=dict(mechanism='Continue smooth scalar signed-distance optimizer at a penetrated Front medial/corner seam',decision='REJECT_AS_OPERATING_CUT',evidence=ref(V/'primaryP1_contactwitness84/summary.json'),reason='One-sided derivatives differ at Front corner; fullmaterial gaps and force fail. No repeated cached8element420s run.'),B=dict(mechanism='Existing free-material corner normalcone with fresh S-shaped geometry seed and alloriginal inequalities',decision='USE_LOCAL_VERIFIED_REFERENCE_ONLY',evidence=[ref(V/'primaryP1_corneraudit84b_n16/summary.json'),ref(V/'primaryP1_corneraudit84b_n32/summary.json')],reason='Independentforce/primitivepullbacks/actualBRep scope checked;2degreefriction/coarsegeometry/baseconvergence and fullsystem limits retained.'),C=dict(mechanism='Standard12mm countersunk lengthreserve and actual head/nut/split-seat load transfer',decision='ADOPT_SAME_PRIMARY_CAD_NOT_CAPACITY',evidence=[cr,ref(V/'primaryP1_threadinvariants84/summary.json'),ref(V/'primaryP1_admissiblecut84b/summary.json')],reason='0.05to2.05mm conditional fullnut tipreserve; actual4/8/16cell signedN/Nmm loadtransfer and installedpreload requirements, no inventedtie or strength.'),externally_blocked=False,strategy_change=True,next_mechanism=nextmechanism))
affected=['continuous_load_path','terminal_retention','housing_shoulder_retention','numerical_convergence','changed_stage1_revalidation','qualified_worst_case','cad_model_match','root_palm_strength','motor_running_torque_speed','motor_alignment_reactions','overload_protection']
gates=[]
for g in parentg['gates']:
 q=dict(g);q['status']='UNQUALIFIED'
 if q['id'] in affected:q.update(reason=g['reason']+' Cycle84: actual2standardboltlength changes, fresh90assembly/32fastenerposes; explicitfreecornerlocalreference and conditional signedjoint/RootMotor cuts. Physicalpreload/source/headthread/elasticcapacity/selfgravity/host/fullstroke/time/globalenergy/final3Finger unqualified.',evidence=g.get('evidence',[])+[cr,ref(V/'primaryP1_admissiblecut84b/summary.json'),ref(O/'spatial_comparison.json'),ref(V/'primaryP1_drivecut84/summary.json')])
 gates.append(q)
G=B/'models/primary_system_gate_state84_threadreserve.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_P1_LENGTH_RESERVE_AND_ADMISSIBLE_LOCAL_CUT',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state83_splitlands.json'),criteria_unchanged=True,criteria=parentg['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json';put(summary,dict(status='ACTUAL_SAME_P1_STANDARD_LENGTH_CAD_AND_ADMISSIBLE_LOCAL_FORCE_TRANSFER_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,actual_changed_CAD=D['changed_CAD_files'],primary_parts=90,product_parts=72,test_fixture_parts=18,actual_product_results=evidence,local_metrics=dict(actual_changed_parts=2,unchanged_STEPs=88,added_mm3=sum(q['added_mm3'] for q in inv['delta']),removed_mm3=0,nominal_screw_length_mm=[10,12],conditional_full_nut_tip_reserve_mm=[.05,2.05],fastener_approach_poses=inv['pose_count'],nominal_final_exact_pairs=assembly['final_exact_pairs'],head_projected_area_mm2=[q['head_projected_area_mm2'] for q in conn['rows']],nut_bearing_area_mm2=[q['nut_bearing_area_mm2'] for q in conn['rows']],conditional_preload_cases=len(pre['cases']),local_corner_reference_metrics=[{k:branch[n][k] for k in ['mesh','tension_N','normal_N','force_N','minimum_dense100_gap_m','minimum_mu','stored_energy_J']} for n in [4,8,16,32]],independent16=a16,independent32=a32,signed_cut16finest={k:cut['cases'][-1][k] for k in ['maximum_required_cell_pressure_MPa','bolt_required_axial_tension_N','max_direct_physical_N_Nmm_residual']},root_motor_load_point=drive),source_identity=ref(V/'primaryP1_identity84b/summary.json'),source_resolution=ref(O/'source_resolution.json'),source_alternatives=ref(O/'source_alternatives.json'),official_golden_audit=ref(V/'primaryP1_release84/summary.json'),spatial_comparison=ref(O/'spatial_comparison.json'),failures=ref(O/'failures.json'),mechanism_review=ref(O/'mechanism_review.json'),system_gate_state=ref(G),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,accepted_complete_product_operating_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,SOFA_runs=0,whole_system_release=False,hardware_status='NOT_MEASURED',execution_count=len(execs),executions=execs,analysis_child_seconds=sum(q['elapsed_s'] for q in execs),all_owned_children_reaped=True,RUNNING_tasks=0,producer=ref(pathlib.Path(__file__)),next_task_id=NEXT,next_mechanism=nextmechanism))
state=rd(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_STANDARD_LENGTH_RESERVE_AND_ADMISSIBLE_LOCAL_CUT_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],product_fixture_exports=D['exports'],selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle=84,latest_cycle_summary=ref(summary),latest_evidence=evidence,historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),historical_previous_primary=ref(B/'cad/exports/primaryP1_splitlands83b/definition.json'),physical_model='ONE90part P1,72product18fixture. NewtwoM3x12 nominalcountersunk tails;88otherSTEPsexact. ExistingactualFrontupperseats/1mmbacking,sourceMotor/Drum/Tendon/Root/Mount,cartridge/PETsliding/3Finger/jamming retained. No material/capacity substitution.',load_BC='Independently admissible localfreecorner16reference,typicalmoduli/idealRoot/rigidTerminal/conditional3Fingergravity/mu.4. Signedlocalframe actualtab/splitseat rigidloadcut with explicitaxialconnector requirements. No installedpreload/headthread/source/elasticcapacity/selfgravity/host/fullstroke/dynamic/globalenergy certificate.',current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism,standard_fastener_dimensional_identity=ref(O/'source_resolution.json'))
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_P1_STANDARD_LENGTH_CAD_AND_LOCAL_LOAD_CUT_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,system_gate_state=ref(G),gates=gates,qualified_stage2_gate_count=0,latest_actual_product_validation=ref(summary),official_gate_audit=ref(V/'primaryP1_release84/summary.json'));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='DESIGN_IMPLEMENTED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='ActualtwoM3standardlengthCAD;90assembly/32fastenerposes; fullmaterialfreecornerlocalreference -> finite split and RootMotor loadcuts. All22remainUNQUALIFIED; all failures preserved.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2509,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;completeactual90bodyoperatingequilibria0','Localcornerreferenceonly:typicalmaterial/idealRoot/rigidTerminal/conditional100gshare;2degreemuFAIL and coarse/baseconvergenceFAIL retained','Elasticpreload/sourceheadthread/material/host/continuousduty/protectedpeak notqualified','Mountseatloss804.353066mm2;45of183conditionalcurrentFAIL;time/globalenergy/final3Finger remainopen'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=cr,latest_cycle=ref(summary),latest_cycle84_summary=ref(summary),whole_system_release=False);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEsameP1workingdesign;allfailurespreserved;NoStage3.'))
text=f'''# Same P1 standard-length reserve and admissible local load cut — cycle84, 2026-11-28

Start HEAD `{HEAD}`. Selected `{TASK}`.
ONE actual primary **primaryP1_threadreserve84a**,90parts:72product/18fixture,
separate from failedAO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Actual definition `{C}` SHA256 `{cr['SHA256']}`.
Cartridge/PETsliding/3Finger/jamming preserved. WorkingStage2, NOTrelease.

Changed CAD: TWOactualTerminalcountersunk bolts, nominalM3x10→M3x12;
new STEP/STL each,2mm tail extensionX57→59,28.2743338823mm³total added,removed0.
Both originalheads/socket/body retained;88otherSTEPs byteexact. Conditional
shorteststock.30mm/maxstack.25mm fullnut tipreserve .05→2.05mm, not measuredparts.
Independent32bolt/nutapproaches,2AFdrivers andmaximumstockX59.3tails clear.
Fresh90bodyreimport/{assembly['final_exact_pairs']}exactpairs/orderedassembly/RFtools/
5tendonroutes andfixtureinstall nominalchecks pass; notCCD/threadtightening.
Headconical projectedarea≈19.195131mm²,nutbearing17.118066mm²,nominalnut2.4mm.
BN20 steel010.9 mustnotstandinfor inheritedA2-70. ManufacturerBN6161076485
DIN7991A2 drawing dimensionmatches current12mmCAD; property70/lot/reducedhead/
thread/preload and capacity unqualified. No materialstrength substitution.

Fresh4element scalarSDF10°/2° solves FAILforce/materialgap; independent10°
PET/Front1.781835mm³intersectionFAIL. States never seeded/adopted. Witnesses
identify a nonsmooth Frontcorner seam. Reused existing free-material corner
normalcone construction on actualplanarFront with ONEfresh declaredS-shaped
geometry seed permesh. AlloriginalPETmaterial inequalities retained.
2°force1.26e-13N butrequiredmu.452272>.4 FAIL, no performancecredit.
10°n4/8/16/32 root force<8e-13N; hypothetical100g/3,mu.4,idealRoot/rigidTerminal,
typicalmoduli. This is specialized localreference, NOTcompleteproductoperation.
Fine16→32 force/energy metrics<1%; coarse/base→finestFAIL retained in spatialcomparison.
Corrected independent16force{a16['independent_force_N']:.6g}N,
primitiveJacobian{a16['primitive_Jacobian_error_m']:.6g}m, actualBRepintersections{len(a16['BRep_intersections'])}.
Corrected independent32force{a32['independent_force_N']:.6g}N,
primitiveJacobian{a32['primitive_Jacobian_error_m']:.6g}m, actualBRepintersections{len(a32['BRep_intersections'])}.
Movingrigid/fixedrigid anddeformedPET/Rail/object representations checked;
notcomplete90bodyCCD/dynamicSkin/tendon/manufacturing/host verification.
Firstindependentauditor scalar-gradient extractionbug preserved;84b separatelycorrects.

Only independentlyadmissible16localcut used: N{branch[16]['normal_N']:.9f}N,
T{branch[16]['tension_N']:.9f}N, gravityshare.326888333N. Directions pulledback
through currentTerminalrotation to actualguard/cableports and4/8/16finite
Front/Back/tabseats. Requiredminimaxpressure1.629664642MPa;
n16axialbolt requirements .958214909/1.297380717N (notinstalledpreload),
directphysicalN/Nmm residual{cut['cases'][-1]['max_direct_physical_N_Nmm_residual']:.6g}.
Boltallocationchanges/nonunique; rigidpressure is NOTelasticcontact/stress/capacity.
Separate9installationpreloadreferencecases,5/10/25Neachbolt, explicitnormal
pressure; deletingupperseats negativecontrolinfeasible. Not installedtorque/preload.
Firstcutproducer unconditionalexit0/SyntaxWarning preserved;84b directphysical
sums/negativecontrol/conditionalexit validatesactualresults, not exit0alone.
Root/Motor6wrenches includeobject/tendon/gravity and globalN/Nm balance.
Drumtorquepoint{drive['required_drum_torque_Nm']:.9f}Nm;
conditionalmotorcurveI{drive['conditional_linear_motor_current_A']:.6f}A,
notcontinuousduty/rating/protectedpeak orfullstroke certificate.

Newsystemgatesqualified0; all22UNQUALIFIED: {', '.join(ids)}.
Completeactual90bodyoperatingequilibria0. Physicalmass/inertia,selfgravity,
source minima,elasticpreload/head/thread,Mountseatloss804.353066mm²,
45of183conditionalcurrentFAIL,protectedpeak/time.1percent/globalenergy/
process/tolerance/host/final3Finger remainopen. HardwareNOT_MEASURED. NoStage3.
Nooldfailure/raw/evidence overwritten, SDK/criteria/protectedsourcepinsunchanged.

Results/failures/nextmechanism: `{summary}`, `{O/'failures.json'}`.
Executed{len(execs)}bounded4GiB/420schildren,sum{sum(q['elapsed_s'] for q in execs):.6f}s,
timeouts{sum(q['timeout'] for q in execs)},STOPevents{sum(q['STOP'] for q in execs)}.
Allownedchildrenreaped;RUNNINGtasks0. NoGitadd/commit/push/rewrite/deletion,
subagents/recursivelaunches/purchase/hardware/credentials/providerselection.
Workspace/childGitreadonlyboundaries retained. Supervisoralone saves exactbytes.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact-byte request `runtime/goal_authorized_20261127_7/save_request84.json`.
'''
for p in [B/'CHECKPOINT.md',pathlib.Path('product_prototype/reports/CHECKPOINT.md'),pathlib.Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+'\n---\n\n'+p.read_text())
put(O/'receipt.json',dict(status='CYCLE84_EXACT_CAD_LOAD_RESULTS_AND_FAILURES',start_HEAD=HEAD,task_id=TASK,candidate_reference=cr,summary=ref(summary),source_pins=pins,all_source_pins_match=True,executions=[q['reference'] for q in execs],owned_children_reaped=True,RUNNING_tasks=0,producer=ref(pathlib.Path(__file__)),original_receipt=ref(O/'original_receipt.json')))
print(json.dumps(dict(summary=ref(summary),candidate=cr,execution_count=len(execs),analysis_child_seconds=sum(q['elapsed_s'] for q in execs),all22='UNQUALIFIED',next=NEXT),indent=2))
