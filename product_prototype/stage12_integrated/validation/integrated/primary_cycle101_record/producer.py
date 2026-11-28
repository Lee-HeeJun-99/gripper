"""Preserve actual P1 gravity feedback results and explicit remaining system gates. No Git mutation."""
import json,copy,shutil,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=json.loads((rt/'checkpoint_before101.json').read_text());assert cp['HEAD']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists();assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
out=ROOT/'validation/integrated/primary_cycle101_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
for name in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 dest=out/('prior_'+name);shutil.copyfile(ROOT/name,dest);prior[str((ROOT/name).relative_to(REPO))]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=cp['HEAD'],original_checkpoint=ref(rt/'checkpoint_before101.json'),prior_files=prior))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];TASK=task['id'];assert TASK=='goal_primary_relief97a_density_owned_loaded_host_and_carrier_equilibrium101';NEXT='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102';candidate=ref(ROOT/'cad/exports/primaryP1_relief97a/definition.json');state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];b=ROOT/'validation/integrated';execpaths=[b/f'primary101_exec{i:02}/execution.json' for i in range(1,16)];execs=[json.loads(p.read_text()) for p in execpaths];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs)
tags=['primaryP1_materialgravity101a','primaryP1_gravityrod101zero','primaryP1_gravityrod101a','primaryP1_gravityrod101b','primaryP1_gravityaudit101a','primaryP1_gravityrod101release','primaryP1_gravityrod101release80','primaryP1_gravityrod101exact40','primaryP1_gravityrod101exact80','primaryP1_gravityrod101_30','primaryP1_gravityaudit101b','primaryP1_gravityloadchain101','primaryP1_gravityrod101_50','primaryP1_swivelgravity101','primaryP1_gravitycomparison101'];results=[ref(b/t/'summary.json') for t in tags];a=json.loads((b/'primaryP1_gravityaudit101b/summary.json').read_text());assert all(a['checks'].values());loaded=[ref(p) for tag in ['primaryP1_gravityaudit101a','primaryP1_gravityaudit101b'] for p in sorted((b/tag).iterdir()) if p.suffix in ['.step','.stl']];sw=json.loads((b/'primaryP1_swivelgravity101/summary.json').read_text());compare=json.loads((b/'primaryP1_gravitycomparison101/summary.json').read_text());drive=json.loads((b/'primaryP1_gravityloadchain101/summary.json').read_text())
mechanism='Continue ONE102part P1 relief97a. Add free swivel rotation to existing actual nipple/cable-tangent geometry and unilateral nested100/10/20micrometre carrier equilibrium; current cable-aligned swivel has conditionalgravity My=-.383978174Nmm with no cablebalancingmoment, so do not impose cablealignment or fabricate bearingfriction. Include actual11.1265g swivel group plus shaft/sleeve/spacers and cable in force/moment/virtualwork and iterate rod at40degrees before fullstroke30/50 branch transitions. Keep finiteYlands/axialtilt/normalrelease and existing wholeFrontBack objectiveBiot/split/movingBack1.7-nut1.5 laws; no new general solver. Retain existing loadedCAD checks and independently verify newly solved poses. Then feed physicalmaterial/sourceownedmass into Root/Motorhost/Mount retainedpreload/compliance; supplierCOM/inertia/sourceallowables/protectedpeak remainunknown. Body1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 required; noStage3.'
failures=['Threeactive gravitycontact branches40/80fail thirdnormalnegative~-.1317N although forcebalance closes. Preservedexit2.','Initialreleasedroot leaves negative inactive multiplier~1e-30; strictnonnegativeFAIL preserved. Exactreducedrelease removes inactiveDOF at0 without changing criteria;40/80 localchecks pass.','30/50degree partialgravity continuations fail physicalbranch checks; no fullstroke certificate.','Current cable-aligned actualswivel group has nonzero conditionalgravity moment; partial9part12.2186g rodfeedback is NOT fullproductselfweight.','Independent audit101a checks derivatives/geometry on rejectedthreeactive state; exit0 does not override negative multiplier. Audit101b requires sourcebranch too.','Physicalmaterials/COM/inertia/preload/sourceallowables/protectedpeak and priorfinitehardwarepenetration/contactpartition/bodymesh/history/time/globalenergy/Stage1/final3Finger failures remain. Selected wholeFrontBack/carrier coupling incomplete.']
dump(out/'summary.json',dict(status='ACTUAL_P1_MATERIAL_OWNED_PARTIAL_GRAVITY_REEQUILIBRIUM_AND_SWIVEL_IMBALANCE_ALL22_UNQUALIFIED',task_id=TASK,candidate_reference=candidate,producer=ref(out/'producer.py'),prior_state=ref(out/'prior_state_receipt.json'),research_results=results,executions=[ref(p) for p in execpaths],owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,running_tasks=0,actual_nominal_CAD_changed_files=[],actual_loaded_CAD=loaded,gravity_feedback_part_count=9,conditional_gravity_feedback_mass_kg=.012218611269092808,independent_gravity_force_N=a['independent_force_N'],gravity_pullback_error=a['gravity_error_generalized'],loaded_BRep_intersections=a['intersections'],drive=drive['drive'],Root_applied_N_Nmm=drive['Root_applied_N_Nmm'],swivel_unbalanced_gravity_N_Nmm=sw['conditional_gravity_wrench_at_axis_N_Nmm'],newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,whole_system_release=False,physical_mass_kg=None,failures=failures,next_task_id=NEXT,next_mechanism=mechanism))
sref=ref(out/'summary.json');state.update(status='ACTUAL_P1_PARTIAL_GRAVITY_AND_FREE_SWIVEL_IMBALANCE_ALL22_UNQUALIFIED',latest_cycle101=sref,selected_task_id=TASK,next_task_id=NEXT,next_mechanism=mechanism,current_cycle_actual_CAD_changed_files=[],current_cycle_loaded_CAD=loaded,CAD_this_cycle='No nominal manufacturingCAD change. New actual loadedshaft/Terminal/object STEP+STL on gravitysolved/rejectedposes; actual102part identity retained.',newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_physical_product_equilibria=0);state['current_evidence']=list(state['current_evidence'])+[sref]
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,state)
new=copy.deepcopy(task);new.update(id=NEXT,status='READY',priority=-3002,hypothesis=mechanism,concrete_first_step=mechanism,parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),result=None,next=None,reason=None,last_run_utc=None,consecutive_runs=0,known_blockers=failures)
q=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[t for t in q['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='ACTUAL_PRODUCT_VALIDATION_COMPLETED_UNQUALIFIED',result=sref,reason='Actual materialmass/partialdistributedgravityfeedback/loadedCAD and RootdriveGround demands; free swivelgravitymoment blocks fullselfweight and wholeFrontBack/carrier coupling remains incomplete. No gates qualified.',next=NEXT);assert not any(t['id']==NEXT for t in q['tasks']);q['tasks'].append(new);q.update(latest_cycle=101,latest_cycle101=sref,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in q['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',q);dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision='primaryP1_relief97a',next=new,running_task_records=[],resume_command=mechanism,warning='All failures immutable; no Stage3.'))
text=f'''# Actual P1 material-owned gravity feedback and free-swivel imbalance — cycle101

Actual starting HEAD `{cp['HEAD']}`. Selected `{TASK}`.
ONE primary primaryP1_relief97a remains102parts/84product/18fixture, separate from failed AO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate retained;
cartridge/PET distal sliding/3Finger/jamming extension retained. Nominal CAD changed: NONE.
ACTUAL_PRODUCT_VALIDATION: actual new loadedshaft/Terminal/object STEP+STL from two fresh
102sourcehashed actualproduct BRep audits. These are solvedposes, not newmanufacturingdesign.
Candidate definition SHA256 `{candidate['SHA256']}`.

All102actualSTEP mass coefficients mapped to an explicit conditional materialledger.
Supplier1101motor9.5g and1996singlehub2.8g (excludessetscrew) rechecked primaryspecspages.
Their physicalCOM/inertia remainNULL; nominalenvelope COM intervals areconditional only.
Conditional product.575579137563kg/fixture5.758001947609kg are NOT actualmass or upperbounds.
PET1400/Al2700/othermetal7900 are sensitivities, not deliveredmaterialassignments/sourceallowables.
Exact40/80slab quadrature of actualskin/tabbedRails preservesvolume<9.93e-14relative,
centroid<2.29e-12mm. Fixedproximalmaterial and rotatingcapturedcontinuation separated.
Nineactualskin/Rails/FramefixedTerminal/flushfastenerparts12.218611269g conditionalmass
now feed distributedgravity and currentdeformedcentroids back into existing nonlinearrod/contact.
Freecarrier/swivel/cablegravity are explicitly omitted; no fullproductselfweight claim.
Zero-gravitycontrol recoverspriorstate<4.0e-14, tension<2.85e-14N.

Threeactive40/80branches forceclose but thirdreaction~-.1317N FAIL, preservedexit2.
Initialreleasedroot negative~1e-30 inactivevariable FAIL strictnonnegative, also preserved.
Newreducedrelease algebra removes inactiveDOF exactly at0; originalgap/force/reactioncriteria unchanged.
At40degrees bothmassquadraturelevels passalllocalchecks: fineT2.435467579177N,
N1.452804041903N, force3.26712e-15N; zero-gravityT2.350787103061N.
40→80massquadrature is independent of SAME64rodmesh; it is NOT body/rod/contact/time convergence.
Fresh30/50continuations FAIL; allrawstates/checks retained, no fullstroke/netload certification.
Independent complexstep gravity/elastic/contact pullback force={a['independent_force_N']:.9g}N,
generalizedgravitygradienterror={a['gravity_error_generalized']:.9g}; negativecontroldropgravity rejects.
Fineexactrelease actualloadedshaft/Terminal/PET/Rail/rigid/object BRep has{a['intersections']}hits.
Audit101a onlychecks force/geometry on rejectedthreeactivebranch; its exit0 isNOT branchPASS.
Audit101b also requiresallsourcebranchchecks. Discreteposes areNOT continuousstroke/CCD certification.

FreshpartialgravityRoot appliedF[.640314127366,0,1.849232810128]N,
Mx.000698736884Nmm/My-5.867226421160Nmm. Physicalcable actionreaction and necessary
Root/drive/Mount/fixturecuts close without compensation. M3axial maxima remainunbounded.
Drivetorque.027399010266Nm/archivedtypicalcurrent.346522485A/speed259.052020rpm;
not protectedpeak/runningduty/strengthPASS. Retainedpreload/compliance remainunknown.
Separate actualswivel11.1265gconditionalmass has gravityMy-.383978174032Nmm in current
cablealignedpose; cablemomentatpivot0. Independentpotentialrotationerror3.56e-14Nm.
No balancingfriction/torque invented. This pose isNOT freeswivelgravityequilibrium.

New summaries/exactcommands/sourcehashes/failures/loadedCAD:
`validation/integrated/primary_cycle101_record/summary.json` (15actualanalysischildren).
Allbounded4GiB/420s children reaped; total{sum(e['elapsed_s'] for e in execs):.6f}s,
0timeout/STOP; queueRUNNING0. Sourcepinsunchanged; no gitadd/commit/subagents/SDK/guardedits.
Newlyqualifiedgates0; all22UNQUALIFIED: {', '.join(gates)}.
Priorfinitehardwarepenetrations/contactpartition/bodymesh/history/time/globalenergy failures remain.
No actualintegratedrelease, Stage3 or hardwareclaim. Supervisor alone saves exactverifiedbytes.

Concrete NEXT `{NEXT}`: {mechanism}

---

'''
p=ROOT/'CHECKPOINT.md';p.write_text(text+p.read_text());print(sref)
