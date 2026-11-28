"""Cycle102 actualproduct receipts and continuous queue; never writes Git index."""
import json,copy,shutil,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';checkpoint=rt/'checkpoint_before102.json';cp=json.loads(checkpoint.read_text());assert cp['HEAD']=='4a0d166eabceff6022ec4df5f381ad7fe59aaf09'==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists();assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
b=ROOT/'validation/integrated';out=b/'primary_cycle102_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
for name in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 dest=out/('prior_'+name);shutil.copyfile(ROOT/name,dest);prior[name]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=cp['HEAD'],original_manager_checkpoint=ref(checkpoint),prior_files=prior))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];TASK=task['id'];assert TASK=='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102';NEXT='goal_primary_relief97a_finite_wire_exit_and_vector_carrier_feedback103';candidate=ref(ROOT/'cad/exports/primaryP1_relief97a/definition.json');state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];assert len(gates)==22
expaths=[b/f'primary102_exec{i:02}/execution.json' for i in range(1,15)];execs=[json.loads(p.read_text()) for p in expaths];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs)
tags=['primaryP1_freeswivel102a','primaryP1_freeaudit102a','primaryP1_freewire102a','primaryP1_freeswivel102_30','primaryP1_freeloadchain102a','primaryP1_freeswivel102_50','primaryP1_vectorlands102a','primaryP1_freerelease102_30','primaryP1_freeaudit102_50','primaryP1_freewire102_50','primaryP1_swivelwork102a','primaryP1_freeaudit102_30','primaryP1_freewire102_30','primaryP1_tiltcad102a'];results={t:json.loads((b/t/'summary.json').read_text()) for t in tags};refs=[ref(b/t/'summary.json') for t in tags];loaded=[ref(p) for tag in tags for p in sorted((b/tag).iterdir()) if p.suffix in ['.step','.stl']];a=results['primaryP1_freeswivel102a'];ver=results['primaryP1_freeaudit102a'];vec=results['primaryP1_vectorlands102a'];drive=results['primaryP1_freeloadchain102a'];wire50=results['primaryP1_freewire102_50'];assert all(a['checks'].values()) and not wire50['checks']['full_wire_clear'];work=results['primaryP1_swivelwork102a'];assert all(work['checks'].values())
mechanism='Continue ONE102part P1 relief97a. First implement actual Front/spacer axialshoulder clearance for freecarrier tilt: current exacttiltedCAD has6Front-to-axle/spacer/sleeve/nut penetrations1.414e-6..1.75705e-5mm3. Use actualSTEP shoulder/retention geometry and sourcebacked connector bounds; retain requiredbearinglands/radialclearances and do not remove retentionfunction. Rebuild ONEcoherent candidate, massledger and loadedhardwarechecks. Resolve actual finitewire/factorynipple outlet at50degrees: newfreehinge rodforce closes but straightwire penetrates actualnipple2.962375542e-8mm3 above unchanged1e-8. Extract actualbore/endface and use archivedwireconstruction/source bendradius to formulate physically admissible finiteendcontact/force/moment/length pullback; do NOT prescribe an arbitrary circularbend as equilibrium, clip wire, enlarge bore, relax tolerance or add bearingfriction. Cablebendstiffness/strandhysteresis and cablegravity need sourceowned bounds, not fittedmoduli. Couple this outlet and finiteYvectorcarrier translation/twoaxialtilts into existing rod/freehinge: conditional40frozenrod tilts reach5.151e-6 and zerotilt firstmoment residual2.653e-3Nmm. Keep30secondaryrelease and40/50secondaryactive branches, ALLdenseRailgaps, actualnested100/10/20micrometreclearances, wholeFrontBack objectiveBiot/split/movingBack1.7nut1.5 laws. Independently recheck actualtiltedhardware/PET/Rail/object/wholewire and forcevirtualwork before continuousstroke. Then Root/Motorhost/Mount retainedpreload/compliance/sourceprotectedpeak and originalmesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22. NoStage3.'
failures=['Initial30secondary-active solve FAIL: solver/force/nonnegative and others; force1.64793431N, secondarynormal-.17141265N. Preservedexit2; not physical infeasibility proof.','30exactsecondaryrelease passes originallocalchecks but is a different finitecontactbranch; no continuousbranchtransition/CCD or fullstroke certification.','50localrod and independentparallelaxis BRep pass but completefinitewire/nipple intersects2.9623755422076927e-8mm3>1e-8: preservedexit2, actualassembly50FAIL. RigidBRep audit excludeswire and cannot override this.','Planarzero-tilt carrier pose fails finiteYfirstmoment compatibility up to.00265279074Nmm. Vectorendpointnormalcontrast needs nonzero twoaxialtilts; exacttiltedCAD is a frozenrodcontrast and not coupledforceequilibrium.','ExacttiltedCAD FAIL:6Front-to-axle/spacer/sleeve/nut penetrations1.414392126e-6..1.757049957e-5mm3. Endpointcenterline normalcontrast omits finiteaxialface/shoulder contact. Preservedexit2; no tiltassembly or equilibriumPASS.', 'Massless tautcable omits distributedcablegravity/bendstiffness/strandhysteresis. Only conditionalsolidmass/carriergravity added; no physicalfullproductselfweight/energy claim.','Priorfinitehardwarepenetrations/contactpartition/bodymesh/history/time/globalenergy/sourceallowables/protectedpeak/retainedpreload/Stage1/final3Finger remain; all22UNQUALIFIED.']
updates={}
for g in gates:updates[g]=dict(status='UNQUALIFIED',newly_satisfied=False,evidence=[],remaining='Original same-revision physical/source/structural/assembly qualification remains required; no transfer of local contrast to this system gate.')
for g in ['cad_model_match','continuous_load_path','terminal_retention','tendon_force_stroke']:
 updates[g].update(evidence=[ref(b/t/'summary.json') for t in ['primaryP1_freeaudit102a','primaryP1_freeaudit102_30','primaryP1_freewire102_50']],remaining='Newactual freehinge/rod/partialgravity and discreteposes only. Finitewire50FAIL; no continuousstroke, finiteelasticFrame or fully coupledtilt/contact/energy. ExacttiltedrigidCAD alsoFAILS6finiteaxialface/shoulderinterferences.')
updates['physical_mass_inertia'].update(evidence=[ref(b/'primaryP1_freeswivel102a/summary.json')],remaining='ActualSTEP conditionalmaterialmass used for swivel/sleeve/axle/spacers plus priornineparts. ActualsupplierCOM/inertia/materialminima, cablegravity and fullproductselfweight unknown.')
updates['numerical_convergence'].update(evidence=[ref(b/'primaryP1_swivelwork102a/summary.json'),ref(b/'primaryP1_freeaudit102a/summary.json')],remaining='Independentlocalforce/Jacobian/freeanglevirtualwork is not mesh/history/time/globalenergy convergence. Original1percent/.1percent requirements and failures remain.')
for g in ['root_palm_strength','motor_running_torque_speed','motor_alignment_reactions']:
 updates[g].update(evidence=[ref(b/'primaryP1_freeloadchain102a/summary.json'),ref(b/'primaryP1_vectorlands102a/summary.json')],remaining='Freshphysicalcablepair and necessaryRoot/drive/Mount/fixturecuts; M3axialmaxima unbounded, retainedpreload/compliance/sourceallowables/protectedpeak/duty unknown.')
dump(out/'system_gate_updates.json',updates)
summary=dict(status='ACTUAL_P1_FREE_SWIVEL_GRAVITY_BRANCH_RELEASE_AND_FINITE_WIRE_FAILURE_ALL22_UNQUALIFIED',task_id=TASK,candidate_reference=candidate,producer=ref(out/'producer.py'),prior_state=ref(out/'prior_state_receipt.json'),research_results=refs,executions=[ref(p) for p in expaths],owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,running_tasks=0,actual_nominal_CAD_changed_files=[],actual_loaded_CAD=loaded,design_scope='ONE102part84product18fixture P1. Newloadedposes are actualCAD but not changedmanufacturingdesign; ACTUAL_PRODUCT_VALIDATION.',conditional_group_mass_kg=a['conditional_group_mass_kg'],freehinge40=dict(tendon_N=a['tendon_N'],normal_N=a['normal_N'],cable_moment_Nm=a['cable_swivel_moment_Nm'],gravity_moment_Nm=a['gravity_swivel_moment_Nm'],moment_residual_Nm=a['axis_moment_residual_Nm'],wire_axis_misalignment_rad=a['wire_axis_misalignment_rad']),independent_force_N=ver['independent_force_N'],independent_gravity_pullback_error=ver['gravity_error_generalized'],independent_freehinge_residual_Nm=work['freehinge_residual_Nm'],vector_finiteY_contrast=ref(b/'primaryP1_vectorlands102a/summary.json'),drive40=drive['drive'],Root40_applied_N_Nmm=drive['Root_applied_N_Nmm'],solved_local_mechanisms=['Freeindependent swivelYangle, actual16mmnippleexit/drumtangent/freecablelength coupled to existing rod/contact plus conditionalswivel/sleeve/axle/spacergravity.','Three independentnested radialseating directions follow cumulative physicalcable+gravityload; no fittedbearingmoment.','30secondarynormal exactrelease removes inactiveDOF, retains ALLdensephysicalRailgaps;40/50activebranch localchecks pass.','Independentcomplexstep rod/carriergravity/freehinge/translationvirtualwork and actualdiscreteCAD/wiretests.','FiniteYtwo-plane supportcontrast exposes axialtilt; newexacttiltedsolids exported as frozenrodcontrast only.'],failures=failures,system_gate_updates=ref(out/'system_gate_updates.json'),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,whole_system_release=False,accepted_physical_product_equilibria=0,physical_mass_kg=None,next_task_id=NEXT,next_mechanism=mechanism)
dump(out/'summary.json',summary);sref=ref(out/'summary.json')
state.update(status=summary['status'],latest_cycle102=sref,selected_task_id=TASK,next_task_id=NEXT,next_mechanism=mechanism,current_cycle_actual_CAD_changed_files=[],current_cycle_loaded_CAD=loaded,CAD_this_cycle=summary['design_scope'],newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_physical_product_equilibria=0,current_cycle_gate_updates=ref(out/'system_gate_updates.json'));state['current_evidence']=list(state['current_evidence'])+[sref]
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,state)
new=copy.deepcopy(task);new.update(id=NEXT,status='READY',priority=-3003,hypothesis=mechanism,concrete_first_step=mechanism,parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),result=None,next=None,reason=None,last_run_utc=None,consecutive_runs=0,known_blockers=failures)
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[t for t in queue['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='ACTUAL_PRODUCT_VALIDATION_COMPLETED_UNQUALIFIED',result=sref,reason='Actualfreehinge/carriergravity and30contactrelease/40/50discretebranch validation advanced;50finitewireFAIL and finiteYtilt/cable/Framecoupling incomplete. No systemgates qualified.',next=NEXT);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(new);queue.update(latest_cycle=102,latest_cycle102=sref,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in queue['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',queue);dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision='primaryP1_relief97a',next=new,running_task_records=[],resume_command=mechanism,warning='Allfailures immutable; noStage3.'))
text=f'''# Actual P1 free-swivel gravity, contact release and finite wire outlet — cycle102

Starting actual HEAD `{cp['HEAD']}`. Selected `{TASK}`.
ONE primary **primaryP1_relief97a**,102parts/84product/18fixture remains separate from failed AO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate preserved;
source-backed standard drive/fasteners,cartridge/PET distal sliding/3Finger/jamming retained.
Nominal manufacturing CAD changed: **NONE**. ACTUAL_PRODUCT_VALIDATION.
Actual NEW CAD: {len(loaded)} loaded shaft/Terminal/object/wire/tiltedcarrier STEP+STL files;
exact paths/hashes in `validation/integrated/primary_cycle102_record/summary.json`.
These are actual solved/contrast poses, not newmanufacturingdesign or integratedrelease.
Candidate definition SHA256 `{candidate['SHA256']}`.

Free independent swivel angle now replaces imposed cablealignment. Actual16mmnippleexit
and drumtangent/freecablelength are coupled to prior nonlinearrod/materialcontacts.
Swivel/sleeve/axle/spacers use actualSTEP conditionalmaterialmass and gravity pullback,
plus priorninepart distributedgravity; not physicalmaterialcertification/fullproductselfweight.
At40degrees T={a['tendon_N']:.12f}N/N={a['normal_N']:.12f}N.
Cable/gravity My={a['cable_swivel_moment_Nm']:.12g}/{a['gravity_swivel_moment_Nm']:.12g}Nm,
residual{a['axis_moment_residual_Nm']:.6g}Nm, wireaxis misalignment{a['wire_axis_misalignment_rad']:.12g}rad.
Three distinct nested100/10/20micrometre seatingdirections follow cumulativegravity+cableforce.
No friction/residualcountertorque or arbitrary force invented.
Independentcomplexstep force{ver['independent_force_N']:.6g}N,
gravitypullbackerror{ver['gravity_error_generalized']:.6g}, freeanglepotential residual
{work['freehinge_residual_Nm']:.6g}Nm; dropgravity negativecontrol rejects.
40actualdiscrete moving/fixed/PET/Rail/object BRep and fullwire/rotor checks pass locally.

Initial30secondaryactive branch FAILS solver/force/nonnegative (force1.64793431N,
secondarynormal-.17141265N); originalraw/exit2 preserved. ExactsecondaryRELEASE
then passes same localforce/gap/nonnegative and ALLdenseRailinequalities; physical
inactive reaction exactly0. Its independentCAD and wirechecks are recorded separately.
50secondaryactive localrod/independentparallelaxisBRep pass. But actual COMPLETEwire
intersects F0_TIP_FACTORY_NIPPLE **2.9623755422076927e-8mm3 > unchanged1e-8**:
wire50 exit2 preserved. BRep audit excludeswire and cannot override this failure.
No30→40→50continuousbranch/CCD/fullstroke certification from isolatedposes.

FiniteYvectornormal contrast uses actual twoFrontlands and sleeve/swivel spans,
12free radialtranslation/twoaxialtilt variables, actualgravity/cablefirstmoments.
Zero-tilt firstmoment incompatible up to.002652790740Nmm. Frozenrod normalcontrast
closes and gives maxslope~5.151024e-6; it is NOT coupledrod/contactforceequilibrium.
New exact tiltedcarrier/Terminal solids FAIL6Front-to-axle/spacer/sleeve/nut
interferences1.414392126e-6..1.757049957e-5mm3 (exit2 preserved). The reduced
endpointcenterline constraints omit actual finiteaxialfaces/shoulders. These are NOT
physicaltiltassemblyPASS. Allrawrigidintersections are recorded;
deformedPET/Rail/object/wire are explicitly absent from that tiltedcontrast.
Endpointcenterline support is not a finiteelasticpressure or completeexacttiltcontact solver.

Fresh40Rootapplied `{drive['Root_applied_N_Nmm']}` N/Nmm. Physical cablepair acts at
actualexit and drumtangent and cancels without compensation through necessaryRoot/drive/
Mount/fixturecuts. All M3axialmaxima stillunbounded; minimumLP allocation is NOT capacity.
Drive torque{drive['drive']['torque_Nm']:.12f}Nm/archivedtypicalcurrent
{drive['drive']['archived_typical_current_A']:.12f}A/rpm{drive['drive']['archived_typical_speed_rpm']:.9f};
not installedprotectedpeak, actualduty or strengthPASS. Legacy cable_port_mm is hingeaxis;
actualcableforce is applied at E=axis+rotated16mmexit in equations/cuts.
Cable distributedgravity/strandbend law/hysteresis remain omitted, not secretlyzero physicalterms.

All14bounded4GiB/420s children reaped; total{summary['owned_child_seconds']:.6f}s,
0timeouts/STOP; queueRUNNING0. Sourcepins unchanged; no gitadd/commit/subagents/SDK/guardedits.
Newlyqualifiedsystemgates0; all22UNQUALIFIED: {', '.join(gates)}.
Eachgate evidence/blocker updated in `primary_cycle102_record/system_gate_updates.json`.
Prior finitehardware/contactpartition/bodymesh/history/time/globalenergy/physicalmaterial/
protectedpeak/retainedpreload/Stage1/final3Finger failures remain. NoStage3/hardwareclaim.

Concrete NEXT `{NEXT}`: {mechanism}

---

'''
p=ROOT/'CHECKPOINT.md';p.write_text(text+p.read_text());print(json.dumps(dict(summary=sref,loaded_CAD=len(loaded),children=len(execs),seconds=summary['owned_child_seconds'],remaining_gates=len(gates))))
