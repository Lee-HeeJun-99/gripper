"""Exact cycle85 evidence, continuous goal queue and supervisor request; no Git writes."""
import json,hashlib,subprocess,shutil
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';O=V/'primary_cycle85_record';R=B/'runtime/goal_authorized_20261127_7'
HEAD='0fb3d520dbc44bc3d3d2bb6e779880468431ee45';TASK='goal_primary_threadreserve84a_preloaded_transfer_and_motion_envelope85';NEXT='goal_primary_threadreserve84a_seated_product_ground_compliance86'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=Path(p);return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
def names(*args):return set(subprocess.check_output(['git',*args,'-z']).decode().split('\0'))-{''}
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
ledger=rd(R/'ledger.json');assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
checkpoint=rd(R/'checkpoint_before85.json');assert checkpoint['HEAD']==HEAD
C=B/'cad/exports/primaryP1_threadreserve84a/definition.json';D=rd(C);cr=ref(C);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values())
O.mkdir();statepaths=[B/x for x in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','CANDIDATE_RELEASE_STATUS.json','NEXT_TASK.json','INTEGRATED_TASKS.json','CHECKPOINT.md']]+[Path(x) for x in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']]
for p in statepaths:shutil.copyfile(p,O/('prior_'+str(p).replace('/','__')))
executions=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary85_*_execution/execution.json'))];assert len(executions)==len(list(V.glob('primary85_*_execution/plan.json'))) and len(executions)==27 and all(q['reaped'] and not q['timeout'] and not q['STOP'] for q in executions)
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);assert not any(q.get('status')=='RUNNING' for q in queue['tasks'])
parentg=rd(B/'models/primary_system_gate_state84_threadreserve.json');ids=[q['id'] for q in parentg['gates']];assert len(ids)==22
motion=[]
for n,degs in [(16,[0,4,6,14,20,30,40,60]),(32,[6,20])]:
 for deg in degs:
  p=V/f'primaryP1_motion85_{deg}deg_n{n}/cases.json';r=rd(p)[0];motion.append(dict(source=ref(p),**{k:v for k,v in r.items() if k not in ['state','extra_contact_stations_m']}))
put(O/'motion_envelope.json',dict(status='ACTUAL_SAME_P1_FRESH_LOCAL_STATIC_MOTION_BRANCHES_NOT_FULLSTROKE',candidate_reference=cr,declared_commands_deg=[0,4,6,14,20,30,40,60],rows=motion,continuous_operating_interval_certified=False,accepted_complete_product_equilibria=0,whole_system_release=False))
pre=[rd(V/f'primaryP1_finitepreload85b_h{h}/summary.json') for h in ['12','08','06']];aud=rd(V/'primaryP1_finitepreloadaudit85b/audits.json');assert len(aud)==3 and all(q['accepted_only_finite_linearized_reference'] for q in aud)
spatial=[]
for a,b in zip(pre[:-1],pre[1:]):
 rel={k:abs(a[k]-b[k])/abs(b[k]) for k in ['energy_Nmm','maximum_displacement_mm','max_element_vonMises_MPa']};spatial.append(dict(meshes_mm=[a['h_mm'],b['h_mm']],relative=rel,all_below1percent=all(v<=.01 for v in rel.values()),eligible_for_full_system=False))
rel={k:abs(pre[0][k]-pre[-1][k])/abs(pre[-1][k]) for k in ['energy_Nmm','maximum_displacement_mm','max_element_vonMises_MPa']};spatial.append(dict(meshes_mm=[1.2,.6],relative=rel,all_below1percent=all(v<=.01 for v in rel.values()),eligible_for_full_system=False))
mpairs=[]
for deg in [6,20]:
 a=rd(V/f'primaryP1_motion85_{deg}deg_n16/cases.json')[0];b=rd(V/f'primaryP1_motion85_{deg}deg_n32/cases.json')[0];rel={k:abs(a[k]-b[k])/abs(b[k]) for k in ['normal_N','tension_N','stored_energy_J']};mpairs.append(dict(command_deg=deg,meshes=[16,32],relative=rel,local_scalar_metrics_below1percent=all(v<=.01 for v in rel.values()),geometry_eligibility='6degree16/32 actualBRep pass;20degree16BRepFAIL/32pass; no base4/8tofinest or fullinterval/time/globalcertificate'))
put(O/'spatial_comparison.json',dict(status='ACTUAL_P1_PRELOAD_SPATIAL_FAIL_AND_LOCAL_MOTION_METRICS_NOT_SYSTEM_CONVERGENCE',candidate_reference=cr,preload=spatial,motion=mpairs,global_spatial_qualified=False,time_convergence_qualified=False))
loads=rd(V/'primaryP1_finitearealoadpath85c/loads.json');lp=rd(V/'primaryP1_finitearealoadpath85c/summary.json');ports=rd(V/'primaryP1_finitearealoadpath85c/ports.json');assert all(lp['checks'].values());assert len(loads)==2
failures=dict(status='ACTUAL_CYCLE85_FAILURES_IMMUTABLE_AND_CONSERVATIVE_SCOPE',executions_with_nonzero_exit=[q for q in executions if q['exit_code']!=0],physical_or_numerical_failures=['Fresh0/4degree cornerbranches require mu.786259/.417345 above assumed.4 despite force/gap equilibrium; not performance rewarded. Not proof all possiblecontactbranches fail.','Fresh30degree localbranch has33.7861um interiorPET/Rail penetration;40degree202.364um. Tip/corner activebranch cannot represent newcontact.60degree solverfails with negativeforces and2.18144mm gap; not a physical equilibrium.','Independent16element14/20degree sectorPET/Front intersections .0129702469/.0492994322mm3; preserve conservative-sector geometry FAIL.20degree32sector passes, not permission to ignore16FAIL.','Original conicalpreload samplednode solves at1.2/.8/.6mm pass nodalforce/energy but finitecircularseat audit gaps -41.04646/-61.56651/-27.84495nm FAIL. Separate85b adds realfinitefeatures retaining alloriginalrows; originalFAILs unchanged.','Correctedfinitepreload meshes remain above1percent: use saved adjacent ANDbasefinest differences, not pointwiseequilibrium as convergence.','0.4mm Front attempt exits1 with NumPy ArrayMemoryError at444MiB denseRHS allocation under4GiB cap; no timeout or result invented, no retry of this finecase. Input/ports/log retained.','Original RootMotorMount carry uses historicalsample(30,40,-20) outside actualfixture after seatwindow removal. Originalexit2 preserved; finiteBRep85b/c uses truecommonpatches after explicit .1mmkeytakeup.','85b finitearea result has correct pressurearea/resultants but overlyrestrictive centroid-inside test fails for four nonconvex cells; resultantcentroid neednotlie in material. Separate85c checks exactsharedarea+firstmoment while retaining diagnosticflags andoriginalFAIL.','Pinnedgoldenaudit INTEGRATED_NOT_QUALIFIED; all22 currentP1gates UNQUALIFIED.'],source_or_physical_limits=['Conical10N/head is prescribedaxial reference, not installedpreload, boltstiffness/head/thread/sourcecapacity. TypicalFrontE69GPa, rigidBack/Railcuts. No coupledoperatingpreload state.','6/20degree loads use verifiedlocal32states only, idealRoot/rigidTerminal/typicalmoduli and hypothetical100g/3 gravityshare with mu.4. No actual3Finger/whole90body equilibrium.','FiniteMountseatedreference explicitly .1mmtakeup. StandardM3signedshear andM5axial connectors have no installedpreload/stiffness/strength/locking/finite-slip proof. Positive selfstress leaves boltupperforces unbounded.','Conditionalmotorcurve .357425/.366708A and .028611/.029642Nm at6/20degrees are not continuousduty/bearingrating/installedlimiter/protectedpeak bounds.','Physicalmass/inertia/selfgravity/materialminima/host/time.1percent/globalenergy/fullstroke/final3Finger remainopen. PriorMountseatloss804.353066mm2 and45of183conditionalcurrentFAIL retained.'],all_prior_evidence_preserved=True,newly_qualified_system_gate_ids=[],whole_system_release=False)
put(O/'failures.json',failures)
nextmechanism=('Continue ONE primaryP1_threadreserve84a,90parts72product18fixture, allCAD byteexact and cartridge/PETsliding/3Finger/jamming retained. Next mechanism is actual seated PRODUCT-TO-GROUND COMPLIANT TRANSFER, not more isolated Terminal mesh: use cycle85 independently admissible6/20degree n32 state hashes and exact Root/Motor sixwrenches, with finiteBRep Mount/fixture normalpatches (5555.833877mm2 after explicit .1mm+x takeup) and actualtwo keywall areas17.975543/24mm2. Preserve nominalcentred shear infeasibility and historicalunsupported(30,40,-20)sample; never restore that nonexistent support. Use existing floating-body finitecontact/standardconnector models on actualMount/fixture, source-compatible M3/M5 head/nut/core/engagement and explicitly bounded preload/connector compliance; resolve takeup/seatloss/tilt and fullsixreaction balance rather than hidingfixation or using minimumLPforces as uppercapacity. Carry conditional motor torque/current points (.028611/.029642Nm,.357425/.366708A) into source-backed duty and actualprotectedpeak alternatives; no idealcap/stallrating substitution. Operatingcontact remains separate: local6/20points are not fullstroke;30/40degree interiorPET/Railcontact requires existing distributed/material-contact branch with allinequalities, or evidence-led sameproduct geometry change, never adoption of rejected states. Preserve independent16geometryFAIL, originalnodalpreloadgapFAIL,0.4mm4GiBmemoryFAIL, allpreloadmesh>1percent, old45/183currentFAIL and all22UNQUALIFIED. Globalenergy/time.1percent, physicalsource/selfgravity/host/final3Finger remainblocked. NoStage3.')
put(O/'mechanism_review.json',dict(status='ACTUAL_SAME_P1_ENGINEERING_CONTINUATION',A=dict(mechanism='Extrapolate10degreepoint or smoothcornerbranch across0..60',decision='REJECT',evidence=ref(O/'motion_envelope.json'),reason='Lowcommandfriction,interiorcontacttransition,coarseBRep and60solverFAIL explicitly measured.'),B=dict(mechanism='ActualwholeFront conicalpreload with finiteplanarmatingfeatureexchange',decision='RETAIN_INDEPENDENT_REFERENCE_NOT_CAPACITY',evidence=ref(V/'primaryP1_finitepreloadaudit85b/summary.json'),reason='Alloriginalrows retained; independentfinitearea/gap/elementforce/energy checks. MeshFAIL and installedpreload/source/fullproduct limits remain.'),C=dict(mechanism='ActualRootMotorreturn loadcut to realfiniteMount/fixture patches',decision='CONTINUE_SAME_PRODUCT_COMPLIANT_GROUND_TRANSFER',evidence=ref(V/'primaryP1_finitearealoadpath85c/summary.json'),reason='Physicallyabsent historicalsample rejected. Truefinitepressure resultants balance allsix; exactkeytakeup andunboundedconnector maxima need realcompliance/sourcebounds.'),externally_blocked=False,strategy_change=True,next_task_id=NEXT,next_mechanism=nextmechanism))
affected=['continuous_load_path','terminal_retention','housing_shoulder_retention','numerical_convergence','qualified_worst_case','cad_model_match','root_palm_strength','motor_running_torque_speed','motor_alignment_reactions','overload_protection','tendon_force_stroke','finger_structure','static_dynamic_consistency']
evidence=[ref(V/n/'summary.json') for n in ['primaryP1_motion85_0deg_n16','primaryP1_motion85_4deg_n16','primaryP1_motion85_6deg_n16','primaryP1_motion85_14deg_n16','primaryP1_motion85_20deg_n16','primaryP1_motion85_30deg_n16','primaryP1_motion85_40deg_n16','primaryP1_motion85_60deg_n16','primaryP1_motion85_6deg_n32','primaryP1_motion85_20deg_n32','primaryP1_motionaudit85_n16','primaryP1_motionaudit85_6n32','primaryP1_motionaudit85_20n32','primaryP1_preloadaudit85','primaryP1_finitepreload85b_h12','primaryP1_finitepreload85b_h08','primaryP1_finitepreload85b_h06','primaryP1_finitepreloadaudit85b','primaryP1_finitearealoadpath85c','primaryP1_release85']]
gates=[]
for old in parentg['gates']:
 g=dict(old);g['status']='UNQUALIFIED'
 if g['id'] in affected:g.update(reason=old['reason']+' Cycle85 actualsameCAD: freshmotionbranches, finiteconicalpreload reference and RootMotorMount finitearea sixwrench cuts. Mesh/time/fullinterval/preload/source/host/globalenergy remainunqualified; allfailures retained.',evidence=old.get('evidence',[])+[ref(O/'motion_envelope.json'),ref(V/'primaryP1_finitepreloadaudit85b/summary.json'),ref(V/'primaryP1_finitearealoadpath85c/summary.json'),ref(O/'spatial_comparison.json')])
 gates.append(g)
G=B/'models/primary_system_gate_state85_motion_preload.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_SAME_P1_MOTION_PRELOAD_LOADPATH_REFERENCES',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state84_threadreserve.json'),criteria_unchanged=True,criteria=parentg['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json';put(summary,dict(status='ACTUAL_SAME_P1_MOTION_FINITE_PRELOAD_AND_GROUND_LOADPATH_VALIDATION_ALL22_UNQUALIFIED',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,primary_parts=90,product_parts=72,test_fixture_parts=18,actual_changed_CAD=[],unchanged_actual_part_STEPs=90,actual_product_results=evidence,motion=ref(O/'motion_envelope.json'),motion_static_solves=10,independently_admissible_new_local_state_mesh_commands=[[16,6],[32,6],[32,20]],continuous_motion_interval_certified=False,preload_finite_results=[{k:q[k] for k in ['h_mm','nodes','tetra','energy_Nmm','max_element_vonMises_MPa','maximum_displacement_mm','minimum_full_finite_gap_mm','force_residual_N','physical_fixed_Front_DOF']} for q in pre],preload_independent_audit=ref(V/'primaryP1_finitepreloadaudit85b/summary.json'),finite_ground_shared_area_mm2=ports['whole_shared_area_mm2'],key_contact_areas_mm2=[q['area_mm2'] for q in ports['actual_seated_shared_patches'] if q['role'].startswith('actual_key')],independently_admissible_local_root_motor_ground_loads=loads,spatial_comparison=ref(O/'spatial_comparison.json'),failures=ref(O/'failures.json'),mechanism_review=ref(O/'mechanism_review.json'),official_golden_audit=ref(V/'primaryP1_release85/summary.json'),system_gate_state=ref(G),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,accepted_complete_product_operating_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,time_convergence_qualified=False,SOFA_runs=0,whole_system_release=False,hardware_status='NOT_MEASURED',executions=executions,execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),all_owned_children_reaped=True,RUNNING_tasks=0,source_pins_verified=True,producer=ref(Path(__file__)),next_task_id=NEXT,next_mechanism=nextmechanism))
state=rd(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_SAME_CAD_MOTION_FINITE_PRELOAD_AND_LOADPATH_REFERENCES_ALL22_UNQUALIFIED',latest_cycle=85,selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle_summary=ref(summary),latest_evidence=evidence,historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism,load_BC='Cycle85 verifiedlocal6/20degree32element cornerreferences, idealRoot/rigidTerminal/typicalmoduli/conditional100gshare/mu.4 only. WholeFrontprescribed10N/head finiteplanarpreload reference withrigidBack/Rail cuts; independentforce/energy/gap checked, meshFAIL. RootMotor sixwrenches and exactfiniteMount/fixture seated.1mm interface necessarycones, not elasticjoint/preload/source/host/full90equilibrium.',physical_model='ONEunchanged90STEP P1threadreserve84a,72product18fixture. Standard12mmboltreserve and allphysicalinterfaces retained. Newactualvalidation, noCAD/mass/materialsubstitution.');put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_SAME_P1_MOTION_PRELOAD_LOADPATH_ALL22_UNQUALIFIED',candidate=cr,system_gate_state=ref(G),gates=gates,qualified_stage2_gate_count=0,latest_actual_product_validation=ref(summary),official_gate_audit=ref(V/'primaryP1_release85/summary.json'));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='ACTUAL_PRODUCT_VALIDATION_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='Freshmotionbranches, wholeactualFrontconicalpreload finitecontact and realRootMotorMount cut; all22unqualified. Source/preload/mesh/time/global/wholeproductfailures preserved.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2510,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;actualcomplete90bodyoperatingequilibria0','Fresh0/4muFAIL;30/40interiorcontactFAIL;60solverFAIL;16coarseBRepFAIL retained','Conicalpreloadfinitegapfixedbut1percentmeshFAIL;0.4mm4GiBallocationFAIL retained;installedpreload/headthread/sourcecapacityunknown','Mountnominalcentredshearinfeasible;actualseated.1mmfinitepressurecones notelasticpreload/tilt/hoststrength;historicalsupportsampleabsent','Motorconditionalcurrentpoints notduty/protectedpeak;45of183oldcurrentFAIL,physicalmass/source/time/globalenergy/final3Fingerremainopen'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue.update(current_primary=cr,latest_cycle=ref(summary),latest_cycle85_summary=ref(summary),whole_system_release=False);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEactualP1;allfailurespreserved;NoStage3.'))
text=f'''# Same P1 motion, finite conical preload and product-to-ground loads — cycle85, 2026-11-28

Start actual HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary remains **primaryP1_threadreserve84a**,90 parts:72 product/18 fixture,
separate from failed AO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Definition `{C}` SHA256 `{cr['SHA256']}`.
Actual changed CAD this cycle: **none; all90 input STEP hashes verified unchanged**.
This is ACTUAL_PRODUCT_VALIDATION. Existing source-dimensional M3x12 solids,
replaceable cartridge, distal PET sliding,3Finger/jamming extension retained.
Stage2 working specimen, NOT release; no old evidence overwritten.

Ten fresh local static branches: n16 at0/4/6/14/20/30/40/60deg and n32 at6/20deg.
Same material/geometry/conditional100g/3 gravityshare/mu.4, idealRoot/rigidTerminal.
0deg mu.786259 and4deg mu.417345 fail.6deg n16/32 force/Jacobian/actualBRep
independently pass;20deg n32 also independently passes. Local16→32 scalar
force/energy metrics <1percent at6/20, but20deg n16 PET/Front .0492994322mm3
FAIL;14deg n16 .0129702469mm3 FAIL retained. No fullmesh/interval/time certificate.
30/40deg interiorPET/Rail penetration33.7861/202.364um;60deg solverfails,
negativeforces/2.18144mm gap. No failedstate used as structural operating load.
A corner/tip active branch is not distributedcontact/fullstroke equivalence.

Actual entire Front conical normal traction,10N axial/head prescribed reference,
E69GPa/nu.3 typical, rigidactualBack/capturedRail matingcuts; no fixedFrontDOF.
Original1.2/.8/.6mm nodalcontact energy/force checks pass but independentfinite
circularseat gaps -41.04646/-61.56651/-27.84495nm FAIL. Preserve originals.
Separate85b retains alloriginalrows and adds actual clippedrectangle/disk affine
extrema with bounded exchange. Independent actualsurfacearea coverage,
elementforce/energy/staticwork/finitegap and perturbedfield rejection pass3/3.
Finest force residual≈1.2e-11N; minimumfinitegap -4.99508e-10mm, within original
-1e-9mm reference criterion. Energies .00471913536/.00593018427/.00684611080Nmm;
maximumdisplacement .00215870/.00288991/.00341556mm. Mesh1percent FAIL,
includingbasefinest. Peakstress14.7399/17.5473/21.3413MPa is unqualified,
not sourcecapacity.0.4mm attempt exits1 ArrayMemoryError on444MiB allocation
under4GiB, not timeout. No retry or memorylimit increase. Installedpreload,
bolt/head/thread, Back/Rail elasticcoupling and operating+preload remainopen.

Actual accepted6/20deg n32 local cuts propagate all6 Root/Motor N/Nmm
wrenches; internal tendonforce/torque cancellation independently holds.
Existing historicalMountsample(30,40,-20) is outsideFixture: originalFAIL saved.
New exactfiniteBRep commonMount/fixture area after explicit+.1mm keytakeup is
5555.833877mm2; keywalls17.975543/24mm2. Area+firstmoment reproduced; uniform
finitepatch pressure resultants neednot have centroids inside nonconvexpatches.
85b overlyrestrictive centroidcontrolFAIL retained;85c correctarea audit used.
Root/Mount necessarycones residual≤1.5e-14N/Nmm; nominalcentredfrictionless
Mountshear remains infeasible. Axialboltupperforces remainunbounded. This is
necessary seated statics, not boltpreload/stiffness/tilt or completeproductequilibrium.
6/20deg drumtorque .0286107214/.0296424760Nm; conditionalmotorcurve
.357424851/.366708059A. Not sourcecontinuousduty/rating/protectedpeak orfullstroke.

Newlyqualifiedsystemgates0. ALL22 UNQUALIFIED: {', '.join(ids)}.
Physicalmass/inertia/selfgravity/source minima/installation/process/host,
Mountseatloss804.353066mm2,45of183oldconditionalcurrentFAIL,time.1percent,
globalenergy and final3Finger remainopen. Acceptedcomplete90bodyequilibria0.
Pinnedofficialgoldenaudit INTEGRATED_NOT_QUALIFIED. HardwareNOT_MEASURED. NoStage3.

Results/failures: `{summary}`, `{O/'failures.json'}`;
spatial comparison `{O/'spatial_comparison.json'}`. Executed27 boundedchildren,
4GiB/420s each, total{sum(q['elapsed_s'] for q in executions):.6f}s; timeouts0,
STOPevents0; allownedchildrenreaped, RUNNINGtasks0. Sourcepins unchanged.
No git add/commit/push, deletion/historyrewrite, SDK/criteria/security changes,
subagents/recursive launches, hardware/purchase/credentials/providerselection.
Original user untracked files preserved; managercheckpoint85 is manifestbaseline.
Supervisor alone saves exact verified bytes; no new commit is claimed.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact-byte save request `runtime/goal_authorized_20261127_7/save_request85.json`;
read-only preflight/seal verification required before handoff.

---

'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+p.read_text())
assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items())
assert not any(q.get('status')=='RUNNING' for q in rd(B/'INTEGRATED_TASKS.json')['tasks'])
actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']));files=[ref(Path(p)) for p in sorted(actual)]
results=[ref(summary),ref(V/'primaryP1_finitepreloadaudit85b/summary.json'),ref(V/'primaryP1_finitearealoadpath85c/summary.json'),ref(V/'primaryP1_motionaudit85_6n32/summary.json'),ref(V/'primaryP1_motionaudit85_20n32/summary.json')];assert all(r in files for r in results)
request=dict(expected_HEAD=HEAD,message='Stage2 P1: finite conical preload, motion failures and actual Root/Motor/Mount load cuts; all22 unqualified',files=files,results=results,engineering_progress=dict(category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,mechanism='Same90part P1 fresh motion branches and wholeFront conicalpreload with finiteplanarcontact extrema; actualRootMotor return through truefiniteMount/key patches, retaining mesh/fullstroke/preload/source FAILs',system_gate_ids=affected,actual_change_files=sorted(p for p in actual if '/scripts/' in p),candidate_reference=cr,next_task_id=NEXT,strategy_change=True));put(R/'save_request85.json',request)
print(json.dumps(dict(status='CYCLE85_RECORDED_SAVE_PENDING',files=len(files),results=len(results),execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),remaining_gates=22,next_task_id=NEXT)))
