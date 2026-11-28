"""Record actual P1 geometry-derived gravity work; no Git writes or physical release."""
import json,copy,shutil,subprocess
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=json.loads((rt/'checkpoint_before100.json').read_text());assert cp['HEAD']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists();assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items())
out=ROOT/'validation/integrated/primary_cycle100_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');mutable=[ROOT/p for p in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']];prior={}
for p in mutable:
 dest=out/('prior_'+p.name);shutil.copyfile(p,dest);prior[str(p.relative_to(REPO))]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=cp['HEAD'],original_checkpoint=ref(rt/'checkpoint_before100.json'),prior_files=prior))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];TASK=task['id'];NEXT='goal_primary_relief97a_density_owned_loaded_host_and_carrier_equilibrium101';candidate=ref(ROOT/'cad/exports/primaryP1_relief97a/definition.json');state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];b=ROOT/'validation/integrated';tags=['primaryP1_mass100a','primaryP1_mass100b','primaryP1_rootgravity100'];execs=[json.loads((b/f'primary100_exec{i:02}/execution.json').read_text()) for i in [1,2,3]];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs);assert [e['exit_code'] for e in execs]==[2,0,0]
mechanism='Continue ONE102part P1 relief97a; map actual BOM materials and supplier motor mass/centroid to the new102STEP mass-coefficient ledger, retaining envelope/internal-void unknowns. Then transform distal material centroids with current nonlinear rod/terminal pose and include distributed gravity in rod/contact equilibrium, not just postprocessed Root demands. Couple actual100/10/20micrometre carrier clearances to wholeFrontBack finitehardware normalrelease/reactivation using existing objectiveBiot/split/movingBack1.7-nut1.5 model. Close Root/Motorhost retainedpreload/compliance before bounding M3axial maxima, which remain unbounded in all9gravity contrasts. Fullstroke,protectedpeak/sourceallowables,body1percent/time.1percent/globalenergy/Stage1/final3Finger and all22gates remain required. NoStage3.'
dump(out/'summary.json',dict(status='ACTUAL_P1_102STEP_MASS_COEFFICIENT_AND_ROOT_GRAVITY_SENSITIVITY_ALL22_UNQUALIFIED',task_id=TASK,candidate_reference=candidate,producer=ref(out/'producer.py'),prior_state=ref(out/'prior_state_receipt.json'),research_results=[ref(b/t/'summary.json') for t in tags],executions=[ref(b/f'primary100_exec{i:02}/execution.json') for i in [1,2,3]],owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,running_tasks=0,actual_CAD_changed_files=[],physical_mass_kg=None,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,whole_system_release=False,failures=['Default fixed-order BRep integration failed assembly/part property agreement. Original100a preserved; adaptive1e-10 integration100b resolves it without tolerance relaxation.','No density/source-backed motor internal mass or loaded-centroid certification. Uniformdensity contrasts are sensitivity only.','All9Root necessarywrenches close but axial maxima remainunbounded; no retainedpreload/compliance/strengthPASS.','Selected carrier/wholeFrontBack coupled equilibrium not completed; prior mesh/contact/history/time/globalenergy failures unchanged.'],next_task_id=NEXT,next_mechanism=mechanism))
sref=ref(out/'summary.json');state.update(status='ACTUAL_P1_GEOMETRIC_MASS_AND_GRAVITY_SENSITIVITY_ALL22_UNQUALIFIED',latest_cycle100=sref,selected_task_id=TASK,next_task_id=NEXT,next_mechanism=mechanism,current_cycle_actual_CAD_changed_files=[],CAD_this_cycle='No nominal CAD change; actual102STEP mass and selfweight sensitivity validation.',newly_qualified_system_gate_ids=[],whole_system_release=False);state['current_evidence']['cycle100']=sref
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,state)
new=copy.deepcopy(task);new.update(id=NEXT,status='READY',hypothesis=mechanism,concrete_first_step=mechanism,parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),result=None,next=None,reason=None,last_run_utc=None,consecutive_runs=0)
q=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[t for t in q['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='ACTUAL_PRODUCT_VALIDATION_COMPLETED_UNQUALIFIED',result=sref,reason='Actual102STEP inertia/mass coefficients and9distalgravity Root connector contrasts; selected coupled contact equilibrium remains incomplete. No gates qualified.',next=NEXT);assert not any(t['id']==NEXT for t in q['tasks']);q['tasks'].append(new);q.update(latest_cycle=100,latest_cycle100=sref,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in q['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',q);dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision='primaryP1_relief97a',next=new,running_task_records=[],resume_command=mechanism,warning='All failures immutable; no Stage3.'))
text=f'''# Actual P1 geometric mass and Root gravity demands — cycle100

Starting actual Git `{cp['HEAD']}`; selected `{TASK}`.
ONE primary primaryP1_relief97a,102parts/84product/18fixture remains separate from failed AO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate and
cartridge/PET distal sliding/3Finger/jamming extension preserved. No nominal CAD changed.
This cycle is ACTUAL_PRODUCT_VALIDATION, not DESIGN_CHANGE.

Actual all102 source-hashed STEP solids integrated for volume, centroid and full inertia tensor.
Product182316.829352390mm3; fixture1169502.228948214mm3. Product/fixture remain separate.
Initial fixed-order integration100a FAILS part/assembly agreement and is preserved with exit2.
Adaptive1e-10 integration100b passes the SAME checks: product relative volume1.11e-15,
centroid3.35e-14mm, inertia2.82e-15; fixture1.65e-13/2.31e-11mm/1.59e-13.
No physical density assigned. Motor envelope is not internal motor mass; physicalmass/inertia stay null.
Nine uniformdensity1000/2700/7850kgm3 and threegravity orientations are explicit sensitivity cases,
NOT actual material values or safe upperbounds. Product gravity cut loads use SI moments; archived
Nmm contact moments explicitly converted. Wholeproduct Root-cut field is aggregate host sensitivity,
not a FingerRoot demand. Separate actual distal-ID inventory supplies the Root-only gravity contrast.
Its9necessary M3connector equilibria close; all9axial maxima remainunbounded. No strengthPASS.
Nominalcentroids are not deformedcentroids; gravity was NOT fed back to nonlinearrod/contact.

New summaries: validation/integrated/primaryP1_mass100a/summary.json (FAIL),
primaryP1_mass100b/summary.json and primaryP1_rootgravity100/summary.json.
Full cycle receipt: validation/integrated/primary_cycle100_record/summary.json.
Three bounded4GiB/420s children reaped; total {sum(e['elapsed_s'] for e in execs):.6f}s;
0timeouts/STOP. QueueRUNNING0. Sourcepins unchanged, no gitadd/commit/subagents/SDK/guard edits.
Newlyqualified gates0; all22UNQUALIFIED: {', '.join(gates)}.
No actual integrated release, Stage3 or hardware claim. Prior finitehardwarepenetration,
contactpartition/bodymesh/history/time/globalenergy/sourceprotectedpeak failures remain.
Selected wholeFrontBack/carrier coupling remains INCOMPLETE; this cycle independently advances
its requested physicalmass/selfgravity/load track, not a claim that all selected mechanisms are solved.

NEXT `{NEXT}`: {mechanism}

---

'''
p=ROOT/'CHECKPOINT.md';p.write_text(text+p.read_text());print(sref)
