"""Record numerical actual-product validation of the same P1, never a release."""
import json,hashlib,subprocess
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle81_record'
TASK='goal_primary_shoulders80d_full_material_contact_load81';NEXT='goal_primary_shoulders80d_exact_corner_and_structural_transfer82';HEAD='a84e5b27caa52335d3be03b7f9856c7cecac806a'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for q in iter(lambda:f.read(1048576),b''):h.update(q)
 return dict(path=str(p),SHA256=h.hexdigest())
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
pins=rd(R/'ledger.json')['source_pins'];assert all(ref(p)['SHA256']==h for p,h in pins.items())
C=B/'cad/exports/primaryP1_shoulders80d/definition.json';cr=ref(C);D=rd(C);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values())
execs=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary81_*_execution/execution.json'))]
assert len(execs)==len(list(V.glob('primary81_*_execution/plan.json'))) and all(q['reaped'] for q in execs)
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);assert not any(q.get('status')=='RUNNING' for q in queue['tasks'])
prior=rd(B/'models/primary_system_gate_state80_shoulders.json');ids=[q['id'] for q in prior['gates']];assert len(ids)==22
A=V/'primaryP1_projectionaudit81b_816/summary.json';M=V/'primaryP1_transfermesh81/summary.json';I=V/'primaryP1_identity81/summary.json';release=V/'primaryP1_release81/summary.json';a=rd(A);mesh=rd(M)
finalaudit=V/'primaryP1_projectionaudit81c_n8/summary.json';extra=[ref(finalaudit)] if finalaudit.exists() else []
nextmechanism=('Continue SAME90part primaryP1_shoulders80d, source-backed drive/Root/cartridge and3Finger/jamming extension unchanged. Finish material-relative finite-arc Rail projection with exact finite Terminal face/corner extrema over ALL PET and re-exchange after every nonlinear polish; independently reject actual BRep overlap above1e-8mm3, force above1e-8N and Jacobian above1e-9m before adopting Root/Motor loads. No clearance/material fit or failed continuation seed. New full Terminal guard-to-tab1N and full windowfixture +/-1Nmm tractions transmit via real faces with no fixedDOF, but 1percentmesh FAIL: guard h1->.5 compliance30.2689percent, fixture h4->3 compliance29.7827/30.1455percent. Use existing FEM with physical local feature resolution and consistent finite-face tractions to resolve those actual support branches; do not substitute unitface loads for operating edgecontact, certify actualhost or use oldfixtureFEM. Tab/preload/bridge/Mountseat804.353066mm2loss and source minima remain. Preserve all22,100g actualcoupled load,45/183 currentfail,duty/protectedpeak,time.1percent/globalenergy/final3Finger gates. NoStage3.')
failures=dict(status='ALL_CYCLE81_FAILURES_PRESERVED',failed_executions=[q for q in execs if q['exit_code']!=0],numerical_failures=[dict(result=ref(A),accepted_local_branches=a['accepted_local_branches'],mesh_pairs=a['mesh_pairs']),dict(result=ref(M),mesh_qualified=[g['mesh_qualified'] for g in mesh['groups']])],implementation_failures=['primary_guard_transfer81.py has a generated closing-bracket SyntaxError, original source/log preserved; separate81b corrects syntax.','Windowfixture h3 solved and wrote its16MB field but MemoryError in whole-file SHA reading while matrix/factor remained allocated, at unchanged4GiB. Original partial field/log preserved. Separate primary_fixture_transfer81.py frees factor/augmentedK before summary/hash; fresh81b_h3 completes same equations/mesh/loads within same limits.','81a sparse Terminal witnesses miss topcorner0.00631477372mm3 actual overlap despite low KKT. Exactfinitearc-plane/corner/medial candidates81b reduce n8 overlap to7.91055922e-7mm3 but stillFAIL unchanged1e-8criterion. n16 contact force fails and mesh mismatch4.54percent.','Postpolish exact-feature exchange81c hit420.182583s timeout, terminated SIGTERM/reaped, no cases/summary produced. Original inputs/source/emptylog remain. No retry and no equilibrium/force/geometry claim.','verify_transfer_mesh81.py is an unexecuted draft referring to the failed h3 summary; executed separate81b reads the fresh completed h3 summary.'],historical_failures='All previous45/183 currentFAIL, Mountseat804.353066mm2lossFAIL, oldfixtureFEM invalidation, contact/seam/mesh/time/globalenergy/source/preload/host/protectedpeak failures remain.',existing_evidence_overwritten=False)
put(O/'failures.json',failures)
put(O/'alternatives.json',dict(status='SAME_PRODUCT_METHOD_REVIEW_WITH_EXECUTED_EVIDENCE',A=dict(mechanism='Same-material Rail witness plus sparse planar Terminal sampling',decision='DO_NOT_ADOPT_LOADS',blocker='Historical rejected10states; fullmaterial/corner and material projection omission.'),B=dict(mechanism='Material-relative closest finite Rail arc plus exact Terminal finite-plane/corner/medial extrema and postpolish exchange',decision='CONTINUE_CONDITIONALLY',evidence=[ref(A)]+extra,blocker='No actual90body equilibrium; unchanged force/geometry/mesh criteria apply.'),C=dict(mechanism='Direct full actual Terminal and windowfixture finite-face unit-traction free-body FEM',decision='ACTUAL_NUMERICAL_REFERENCE_ONLY',evidence=ref(M),blocker='ConvergenceFAIL, typicalEonly, nonoperating traction distribution; source/preload/host/coupledload remain.'),externally_blocked=False,next_mechanism=nextmechanism))
G=B/'models/primary_system_gate_state81_projection.json';gates=[]
for q in prior['gates']:
 z=dict(q);z.update(status='UNQUALIFIED',evidence=q.get('evidence',[])+[ref(A),ref(M)],reason=q['reason']+' Cycle81 same90STEP numerical validation: Railmaterialprojection/fullPETcorner audit remains rejected; actual completeTerminal/fixture tractionFEM transfers loads but spatialconvergenceFAIL, sourceEonly, no operating/support certificate.');gates.append(z)
put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_PRODUCT_CONTACT_AND_STRUCTURAL_VALIDATION',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state80_shoulders.json'),criteria_unchanged=True,criteria=prior['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json';metric=dict(contact_mesh_pairs=a['mesh_pairs'],canonical_accepted_b=a['accepted_local_branches'],n8_first_overlap_mm3=.006314773719952271,n8_exactfeature_overlap_mm3=7.91055921862649e-7,structural_mesh_groups=mesh['groups'],actual_full_part_FEMs=7,actual_product_solids=72,actual_fixture_solids=18,unchanged_STEPs=90)
put(summary,dict(status='ACTUAL_SAME_P1_CONTACT_AND_FULL_SOLID_LOAD_TRANSFER_VALIDATION_ALL22_UNQUALIFIED',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,actual_changed_CAD=[],CAD_change='None this cycle; direct new numerical validation of actual selected90STEP specimen, not new coupons or old retagged results.',primary_parts=90,product_parts=72,test_fixture_parts=18,local_metrics=metric,actual_product_results=[ref(A),ref(M)]+extra,source_identity=ref(I),official_golden_audit=ref(release),source_backed_standard_parts=ref(B/'models/standard_drive/batch6_sources1/reviewed.json'),source_material_contract=ref(B/'models/materials/primary_material_contract1.json'),producer=ref(Path(__file__)),solved_local_mechanisms=['Actual material-relative finite Rail arc projection replaces same-material pairing. Analytic contact Jacobian checks at n8pass but actual geometry still rejects the state; no false operatingload.','Exact finite Terminal arc/plane/corner/medial candidates expose and reduce the previously missed topcorner interference; positive oldsamplegap is not physical clearance.','Seven completed full actual-solid FEMs: Terminal h2/1/.5 and changed windowfixture h8/6/4/3, finiteface traction pullback, independent stress-force/energy, free-body sixwrench and sixneutralgauges, physicalfixedDOF0. Mesh1percentFAIL, no support/capacity certificate.','Fixture memory-at-save failure resolved by freeing matrixfactor before hashing, without increasing4GiB/420s or changing physics; originalfailure/partialfield preserved.'],accepted_physical_product_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,SOFA_runs=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,system_gate_state=ref(G),failures=ref(O/'failures.json'),alternatives=ref(O/'alternatives.json'),executions=execs,execution_count=len(execs),analysis_child_seconds=sum(q['elapsed_s'] for q in execs),all_owned_children_reaped=True,RUNNING_tasks=0,hardware_status='NOT_MEASURED',whole_system_release=False,next_task_id=NEXT,next_mechanism=nextmechanism))
state=rd(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_SAME90_CONTACT_AND_STRUCTURAL_VALIDATION_ALL22_UNQUALIFIED',selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle=81,latest_cycle_summary=ref(summary),latest_evidence=[ref(A),ref(M)]+extra,historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism)
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_CONTACT_STRUCTURAL_VALIDATION_ALL22_UNQUALIFIED',candidate=cr,system_gate_state=ref(G),qualified_stage2_gate_count=0,gates=gates,latest_actual_product_validation=ref(summary),official_gate_audit=ref(release));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='VALIDATED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='Same90actualCAD, newmaterial-relative/fullcorner contact and sevenfullsolidFEM results; physicalequilibria0,1percentmeshFAIL,all22UNQUALIFIED. Failures preserved.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2506,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED; actual90bodyoperatingequilibria0','FiniteTerminalcorner contact/normal projection and postpolishgeometry/force/mesh unmet','Actual fullTerminal/windowfixture structural1percentmeshFAIL; source minima/host/preload missing','Mountseatloss804.353066mm2/current45of183/duty/protectedpeak/time/globalenergy/final3Finger open'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue['latest_cycle81_summary']=ref(summary);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='SameP1; preserved failures; NoStage3.'))
text=f'''# Same P1 actual contact and full-solid load transfer — cycle81, 2026-11-28

Starting actual HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary remains **primaryP1_shoulders80d**,90parts:72product/18fixture,
separate from failedAO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Cartridge,3Finger and future jamming extensions/source-backed standardparts retained.
Actual changed CAD this cycle: **none**. All90STEP hashes match. This is fresh
ACTUAL_PRODUCT_VALIDATION of the selected physical geometry, not a DESIGN_CHANGE.

Material-relative closest finiteRailarc projection replaces same-material pairing.
Full PET finiteTerminal arc/plane/corner/medial candidates catch the topZ-84 seam.
First n8 10deg scalar-contact solution still overlaps actualFront0.00631477372mm³.
Exactfeatures reduce it to7.91055922e-7mm³, still FAIL existing1e-8mm³ criterion.
Final81b audit accepts0/2states. At10deg n8/n16T=2.740422480/2.621476573N;
relativeT4.53736%,normal4.50795%,displacement4.14014%FAIL1%.
The n16 force residual9.88024e-5N alsoFAIL1e-8N. These are NOT designloads.
One bounded81c postpolish exact-feature exchange is preserved separately;
it TIMED OUT at420.182583s, SIGTERM/reaped, with no completed case/summary.
Inputs/source/emptylog remain; no equilibrium or postpolish-success claim, no retry.
Actual90bodyoperatingequilibria0. No fullstroke/duty/protectedpeak certificate.

Seven new complete actual-solid FEMs, no idealcoupon: actualTerminalFront
including26mm² guardfaces,6mm² roots/U shoulders and16mm² Railtabseats at
h2/1/.5mm; actual changedwindowfixture at h8/6/4/3mm.
Unitnormal1N guard-to-tabs and +/-1Nmm Mount-to-externalplate traction branches
use geometricallyclipped realfaces. All seven pass independentstress-force/energy,
freebody6wrench and zero neutralgaugereaction checks; physicalfixedDOF0.
They are referencebranches, NOT operatingedgecontact/coupledpreload/hostbounds.
Guard h1→.5 compliance30.2689% and fixture h4→3 compliance29.7827/30.1455%
FAIL unchanged1%mesh. TypicalE69/200GPa is not a source minimum or strengthPASS.
No capacity/stiffness certificate is transferred. OriginalMountseat804.353066mm²
lossFAIL and oldfixtureFEM invalidation remain. Time.1%/globalenergy remain open.

SyntaxError in firstguardproducer and fixture h3 MemoryError at finalhash
are preserved. Separateguard81b corrects syntax. Freshfixture81b_h3 frees solved
factor/K before saving/hash, samephysics/mesh and4GiB/420s. Partialoriginalfield
and log remain. All source/model/native entry identities and failures are in
`{summary}` and `{O/'receipt.json'}`. Existing criteria/pins unchanged.

New system gates qualified0; all22UNQUALIFIED: {', '.join(ids)}.
HardwareNOT_MEASURED. NoStage3. ActualCAD/BOM product/fixture split unchanged.
Executed{len(execs)} boundedchildren; sum{sum(q['elapsed_s'] for q in execs):.6f}s,
timeouts{sum(q['timeout'] for q in execs)},STOPevents{sum(q['STOP'] for q in execs)}.
All ownedchildren reaped; RUNNINGtasks0. No Gitadd/commit/push/rewrite/deletion,
subagents/recursivelaunches/SDK/purchase/hardware/credentials/providerselection.
Manager/security/save/guard/gate pins and childGitreadonly boundaries retained.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact-byte request `runtime/goal_authorized_20261127_7/save_request81.json`;
Supervisor alone verifies/saves. Priorstate archived in `primary_cycle81_record`.
'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+'\n---\n\n'+p.read_text())
print(json.dumps(dict(summary=ref(summary),executions=len(execs),child_seconds=sum(q['elapsed_s'] for q in execs),newly_qualified=0,remaining=22)))
