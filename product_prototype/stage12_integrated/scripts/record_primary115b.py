"""Cycle115 actual product record; no release or Git mutation."""
import json,time,subprocess
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,dump,sha
O=ROOT/'validation/integrated/primary_cycle115_record';TASK=json.loads((O/'prior_NEXT_TASK.json').read_text())['next']['id'];NEXT='goal_primary_guide113e_finite_Rail_endpoint_contact_geometry_and_interval_rank116';CP=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(CP.read_text());ids=json.loads((O/'prior_NEXT_TASK.json').read_text())['next']['system_gate_ids']
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()=='bd796cab4da998d6cc0450ae44b1a538b2f907ad'
pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values())
results={}
for folder in sorted((ROOT/'validation/integrated').glob('*115*')):
 p=folder/'summary.json'
 if p.exists() and folder!=O:results[folder.name]=ref(p)
for folder in sorted((ROOT/'cad/exports').glob('*115*')):
 p=folder/'summary.json'
 if p.exists():results[folder.name]=ref(p)
def get(tag):return json.loads((REPO/results[tag]['path']).read_text())
g=get('primaryP1_guideinterval115g');h=get('primaryP1_guideinterval115h');i=get('primaryP1_guideinterval115freshreview');domain=get('primaryP1_guideintervaldomain115g');loaded=get('primaryP1_guideintervalloaded115g');wire=get('primaryP1_guideintervalwire115g');chain=get('primaryP1_guideintervalloadchain115g');official=get('primaryP1_intervalofficialrelease115');audit=get('primaryP1_guideintervalaudit115b')
executions=[]
for p in sorted((ROOT/'validation/integrated').glob('primary115_exec*/execution.json')):
 e=json.loads(p.read_text());assert e['reaped'];executions.append(dict(execution=ref(p),plan=ref(p.parent/'plan.json'),**{k:e[k] for k in ['exit_code','elapsed_s','timeout','STOP','reaped']}))
assert not any(e['STOP'] for e in executions)
cad=[ref(p) for base in [(ROOT/'cad/exports'),(ROOT/'validation/integrated')] for f in sorted(base.glob('*115*')) for p in sorted(f.iterdir()) if p.suffix.lower() in ['.step','.stl']]
failures=dict(status='ACTUAL_CYCLE115_FAILURES_PRESERVED',timeout=[e['execution'] for e in executions if e['timeout']],source_path_typo=ref(ROOT/'validation/integrated/primary115_exec02/execution.json'),archive_domain_assertion=ref(ROOT/'validation/integrated/primary115_exec24/execution.json'),numpy_integer_serialization=[ref(ROOT/'validation/integrated'/x/'execution.json') for x in ['primary115_exec07','primary115_exec12']],recovery_policy='Saved numerical state re-evaluated with solver status UNKNOWN/false and no new solve. Later actual root executions report their own solver status; no inherited success.',unused_c_linearization='primaryP1_guideinterval115c/root_linearization.npz stores Q*R with wrong SciPy orientation. It was NEVER used: continuation requires saved raw fjac marker, absent in c. d/f/g/fresh use Q.T*R, with raw fjac/r. All physical residuals recomputed; no qualification from a cached matrix.',negative_normals_and_failed_iterations=[ref(ROOT/'validation/integrated'/x/'active_history.json') for x in ['primaryP1_guideinterval115g','primaryP1_guideinterval115h','primaryP1_guideinterval115ievalb']],original_dense_gap_criterion_retained=True,performance_credit=False,whole_system_release=False)
dump(O/'failure_review.json',failures)
nextmech=('Continue ONE actual107part primaryP1_guide113e,89product/18fixture, same50degree command,126.93068885024937mm cable, UM000047/integralMount fork, real6mm embedded nipple tail and full3 endpoint moments. No failedAO or old102part geometry transfer. Current12cell material-owned interval branch115g resolves valid freeface active cells with positive forces and exact rod/carrier/guide equations but original dense endpoint-plane gap -38.664901um, INTERIOR dense gap -4.241275um and actual PET/Rail intersections .064760845mm3 each remain FAIL;24cell115h fails active gaps; fresh-J115i TIMEOUT420s and115ievalb is an UNKNOWN/false-solver saved-state reevaluation, not convergence. FIRST derive a finite Rail-end/cap contact gap and paired virtual-work pullback from the actual same-pose Rail/Terminal STEP source geometry, including endpoint/sidewall domains, not an infinite normal plane at a clamped closest projection. Keep the original signed-plane diagnostic and1e-9m threshold visible; show independent signed-solid outside/inside distances and negative controls on preserved actual intersections before any geometry correction can replace a diagnostic. Retain actual roundedGuard/corner, gravity and finite cable/radialguide equations. The independent115h gap-row audit is fullrank (relative smallest singular value .0031227967934), so do not delete rows as redundant. At24cells continue from115ievalb only as an UNSOLVED seed and inspect full coupled KKT linearization/nonlinear active-gap mismatch and zero-multiplier violated rows against actual Beam element/material boundaries; use the existing interval active set with explicit redundant/domain/negative-force exchanges and fresh exact-residual verification, not a new general solver or fitted contact relief. Record each bounded state. Then repeat actual107part/wholewire/PET/Rail/object/tools/rotor same-pose CAD and source-owned Root/Drive/Mount/Ground loads. Normalcell convergence is distinct from Beam1percent and time.1percent. Actual7x7 EA/EI/fill/swage/profile/fatigue, installedrace/preload/drag, full3D support strength, protectedpeak/current/speed/duty and globalenergy remain unqualified. No accepted operating-demand or Stage3 from partial closure.')
notes={g:'Still UNQUALIFIED: '+next(r['update'] for r in json.loads((ROOT/'validation/integrated/primary_cycle114_record/system_gate_updates.json').read_text())['system_gates'] if r['gate_id']==g) for g in ids}
notes.update(cad_model_match=f"New actual same-pose107part product/fixture and continuous wire; {loaded['exact_queries']} exact queries; intersections {loaded['intersections']}. Original gap/domain checks retained, no complete model match.",finger_structure=f"Implemented fixed-material interval active set on current rounded geometry/gravity/finite cable.12cell force {g['force_N']}, dense gap {g['dense_Rail_gap_m']}m.24cell/fresh-J checks are reported independently. No accepted physical equilibrium or strength.",numerical_convergence='21 independent gap directional derivatives, maxerror '+str(audit['maximum_directional_error_m'])+'m; actual12/24 cell active-set branches and fresh Jacobian contrast do NOT pass normalcell/Beam1percent/time.1percent/globalenergy criteria.',continuous_load_path='Same-pose all107 conditional mass and full cable wrench cuts maxerror '+str(chain['maximum_cut_error_N_Nmm'])+'N/Nmm; necessary resultant bookkeeping only. Contact FAIL, elastic support allocation/strength absent.',tendon_force_stroke='Current12cell fixed-command finite cable T '+str(g['tendon_N'])+'N is an explicitly failed-contact sensitivity, not a qualified100g operating-demand bound.',motor_running_torque_speed='Current12cell failed-contact drum-only conditional cable torque '+str(chain['conditional_cable_only_motor_torque_Nm'])+'Nm excludes grounded guide. No current/speed/duty/protectedpeak qualification.',qualified_worst_case='No accepted complete physical product equilibrium; boundary projection and actual PET/Rail intersections, normalcell/fresh-J failures remain.',stage3_handoff='Unchanged official audit '+official['status']+' with '+str(len(official['errors']))+' errors. All22 current-primary gates UNQUALIFIED; noStage3.')
dump(O/'system_gate_updates.json',dict(status='ALL22_UNQUALIFIED_ACTUAL_CYCLE115_EVIDENCE',candidate_reference=ref(CP),system_gates=[dict(gate_id=k,status='UNQUALIFIED',newly_qualified=False,update=notes[k],evidence=list(results.values())) for k in ids],newly_qualified_system_gate_ids=[],remaining_gate_ids=ids,criteria_unchanged=True,whole_system_release=False))
dump(O/'source_receipt.json',dict(actual_HEAD='bd796cab4da998d6cc0450ae44b1a538b2f907ad',source_candidate=ref(CP),all107_part_sources=D['part_references'],preserved_states=[ref(p) for p in sorted(O.glob('prior_*'))],start_inventory=ref(O/'start_receipt.json'),start_inventory_time_note='start_unix in inventory is completion of source hashing; cycle start bounded by first prior copy mtime.',source_pins=pins,original_nominal_CAD_unchanged=True))
mechanism='Implement current107part P1 fixed-material midpoint interval/active-set contact with explicit negative/domain exchanges, current roundedGuard/gravity and original-command spatial finite cable/radialguide; create same-pose actual continuous wire/product/fixture CAD and verify all107 wrench cuts; preserve gap/intersection/rank failures.'
summary=dict(status='ACTUAL_P1_FIXED_MATERIAL_INTERVAL_FINITE_CABLE_PRODUCT_VALIDATION_ALL22_UNQUALIFIED',task_id=TASK,engineering_category='ACTUAL_PRODUCT_VALIDATION',mechanism=mechanism,candidate_reference=ref(CP),source_HEAD='bd796cab4da998d6cc0450ae44b1a538b2f907ad',parts=107,product_parts=89,fixture_parts=18,nominal_CAD_unchanged=True,actual_new_loaded_CAD=cad,actual_results=results,source_receipt=ref(O/'source_receipt.json'),failure_review=ref(O/'failure_review.json'),gate_updates=ref(O/'system_gate_updates.json'),current_working_case=results['primaryP1_guideinterval115g'],current_tendon_N=g['tendon_N'],current_normal_N=g['normal_N'],current_force_N=g['force_N'],current_carrier_residual_Nmm=g['carrier_residual_Nmm'],current_dense_Rail_gap_m=g['dense_Rail_gap_m'],current_cable_error_m=g['cable_error_m'],current_checks=g['checks'],current_loaded_intersections=loaded['intersections'],current_loaded_exact_queries=loaded['exact_queries'],current_wire_length_error_mm=wire['length_error_mm'],current_wire_relative_volume_error=abs(wire['volume_mm3']/wire['expected_volume_mm3']-1),all107_cut_error_N_Nmm=chain['maximum_cut_error_N_Nmm'],conditional_drum_only_torque_Nm=chain['conditional_cable_only_motor_torque_Nm'],local_contact_pullback_maxerror_m=audit['maximum_directional_error_m'],domain_audit=results['primaryP1_guideintervaldomain115g'],interior_dense_gap_m=domain['interior_minimum_gap_m'],normalcell24_checks=h['checks'],fresh24_checks=i['checks'],normalcell_or_Beam_convergence_qualified=False,source_EA_N=None,source_EI_Nmm2=None,whole_product_energy_J=None,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],remaining_gate_ids=ids,whole_system_release=False,stage3_authorized=False,official_release=official['status'],official_release_errors=len(official['errors']),execution_records=executions,analysis_children=len(executions),analysis_child_seconds=sum(e['elapsed_s'] for e in executions),analysis_limits=dict(bytes=4*1024**3,seconds=420),maximum_concurrent_analysis_children=4,timeouts=sum(e['timeout'] for e in executions),all_owned_children_reaped=True,owned_children_remaining=0,running_tasks=0,source_pins_unchanged=True,criteria_unchanged=True,no_git_add_commit=True,original_user_files_preserved=True,next_task_id=NEXT,next_mechanism=nextmech,strategy_change=True,worker_wall_seconds=time.time()-(O/'prior_NEXT_TASK.json').stat().st_mtime,alternatives=[dict(id='A',mechanism='Old freely drifting point contacts',selected=False,blocker='Preserved114 homotopy failures and physical penetration; no retagging as progress.'),dict(id='B',mechanism='Current material-owned interval plus finite endpoint geometry and rank-aware active set',selected=True,blocker='New actual equations/CAD/results isolate boundary and24cell constraints; all22 still unqualified.'),dict(id='C',mechanism='Change actual Finger/guide/standard rope architecture',selected=False,blocker='No source-backed physical necessity for arbitrary material relief or rope substitution proven. Would require actual source/finishedlength/command/assembly/load requalification; preserve existing cartridge/3Finger/jamming extension.')])
dump(O/'summary.json',summary);SREF=ref(O/'summary.json')
primary=json.loads((O/'prior_PRIMARY_PRODUCT.json').read_text());primary.update(status='PRIMARY_FIXED_MATERIAL_CONTACT_INTERVAL_VALIDATED_GAP_FAIL_ALL22_UNQUALIFIED',selected_task_id=TASK,next_task_id=NEXT,current_evidence=SREF,latest_cycle115=SREF,current_cycle_gate_updates=ref(O/'system_gate_updates.json'),current_cycle_actual_CAD_changed_files=cad,current_cycle_loaded_CAD=loaded['actual_loaded_CAD'],current_physics_status='Current12cell valid-domain positive contact equations close but original dense gap and actual paired PET/Rail intersections FAIL;24cell and fresh-J independent contrasts fail. All22 UNQUALIFIED.',latest_spatial_model_case=results['primaryP1_guideinterval115g'],latest_complete_wire=results['primaryP1_guideintervalwire115g'],latest_all107_loadchain=results['primaryP1_guideintervalloadchain115g'],whole_loaded_product_and_fixture=results['primaryP1_guideintervalloaded115g'],whole_loaded_product_CAD=ref(ROOT/'validation/integrated/primaryP1_guideintervalloaded115g/ACTUAL_PRODUCT.step'),whole_loaded_fixture_CAD=ref(ROOT/'validation/integrated/primaryP1_guideintervalloaded115g/TEST_FIXTURE.step'),prior_state_receipt=ref(O/'source_receipt.json'),next_mechanism=nextmech)
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,primary)
q=json.loads((O/'prior_NEXT_TASK.json').read_text())['next'];q['criteria']=q['criteria'].replace('actual102partCAD','actual107partCAD');q.update(id=NEXT,status='READY',priority=-3070,hypothesis=nextmech,concrete_first_step=nextmech,parent_result=SREF,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),known_blockers=[notes[k] for k in ['finger_structure','numerical_convergence','root_palm_strength','overload_protection']],last_run_utc=None,consecutive_runs=0,result=None,reason=None,next=None)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision='primaryP1_guide113e',next=q,running_task_records=[],resume_command=nextmech,warning='NoStage3; unchanged Supervisor alone saves verified bytes. No child Git writes/subagents/recursive launches.'))
tasks=json.loads((O/'prior_INTEGRATED_TASKS.json').read_text());found=False
for r in tasks['tasks']:
 if r['id']==TASK:r.update(status='ACTUAL_PRODUCT_VALIDATION_PARTIAL_CONTACT_FAIL',result=SREF,next=NEXT,reason='Implemented actual fixed-material interval/active set and same107part CAD/load validation; original gap/domain/24cell/fresh-J failures preserved, no system gate qualified.');found=True
assert found and not any(r['id']==NEXT for r in tasks['tasks']);tasks['tasks'].append(q);tasks.update(latest_cycle=115,latest_cycle115=SREF,current_primary=ref(ROOT/'PRIMARY_PRODUCT.json'),current_candidate=ref(CP),whole_system_release=False);assert not any(r.get('status')=='RUNNING' for r in tasks['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',tasks)
text=f'''# Current ONE P1 material-owned contact interval product — cycle115

Actual Git `bd796cab4da998d6cc0450ae44b1a538b2f907ad`; no Git add/commit.
Selected `{TASK}`. ONE primary remains **primaryP1_guide113e**,107parts
(89product/18fixture), separate from failedAO and archived directroute102.
Candidate SHA256 `{ref(CP)['SHA256']}`. Actual integral Mount fork,
UM000047, original50degree command and126.93068885024937mm finished cable
retained. Cartridge/Root, distal PET slide,3Finger/jamming extension preserved.
Nominal machined CAD unchanged; actual new wire/product/fixture solids below.

Implemented current fixed-material midpoint interval active set, replacing
freely drifting probes while retaining rounded Guard/corner, actual gravity,
spatial finite cable/both cylinders/all3 endpoint moments and radial guide.
12cell branch115g explicitly removed negative forces and invalid Rail-end
reactions, then closes force {g['force_N']:.12g}N, carrier
{g['carrier_residual_Nmm']:.12g}Nmm and cable {g['cable_error_m']:.12g}m.
T={g['tendon_N']:.12g}N,N={g['normal_N']:.12g}N. Valid active freeface domains
and positive forces are necessary checks, NOT complete physical equilibrium.
Original dense gap **{g['dense_Rail_gap_m']:.12g}m FAIL**; interior-domain audit
minimum {domain['interior_minimum_gap_m']:.12g}m. Boundary plane witnesses and
Euclidean diagnostics are both retained; no silent endpoint exclusion/PASS.
24cell branch115h and fresh-J115i timeout/115ievalb reevaluation remain separate, with checks and failures in
`primary_cycle115_record/summary.json`; no normalcell/Beam/time convergence credit.

Actual new CAD: `cad/exports/primaryP1_guideintervalwire115g/COMPLETE_WIRE.step`
and `validation/integrated/primaryP1_guideintervalloaded115g/ACTUAL_PRODUCT.step`
plus separate TEST_FIXTURE.step. Full6mm embedded straight tail and real outlet;
wire length error {wire['length_error_mm']:.12g}mm, relative volume error
{summary['current_wire_relative_volume_error']:.12g}. All107 source identities
verified; {loaded['exact_queries']} exact same-pose required queries.
Actual intersections: {loaded['intersections']}. Assembly FAIL retained.
All107 conditional mass/full cable wrench cuts close to
{chain['maximum_cut_error_N_Nmm']:.12g}N/Nmm. Conditional drum-only torque
{chain['conditional_cable_only_motor_torque_Nm']:.12g}Nm excludes grounded guide.
No operating-demand, elastic Root/Mount/fixture support strength, source rope
EA/EI/swage/profile/race/preload/drag/protection/current/speed or globalenergy PASS.
21 independent contact directional derivatives maxerror
{audit['maximum_directional_error_m']:.12g}m; local gap pullback only.

Failures preserved:2 bounded420s timeouts (first after saved iterate, fresh-J after saved evaluations); source-path typo;
2 NumPy-int serialization failures and one archive-domain assertion failure (mismatched recovery source was blocked). Archived failed-output states were
re-evaluated with UNKNOWN/false solver status; new root runs alone report their
own status. Negative normal active sets and cached-J failures preserved. Local gap rows fullrank; no redundant-row deletion or solver success inferred from a small force norm. The
unused115c Q*R matrix is rejected; actual continuation uses raw-marked Q.T*R
and independent exact nonlinear checks. No fake PASS or failure performance credit.

Newly qualified0; **ALL22 UNQUALIFIED**. Per-gate evidence and all remaining IDs:
`primary_cycle115_record/system_gate_updates.json`. Unchanged official release
`{official['status']}`, {len(official['errors'])}errors. NoStage3.
{len(executions)} bounded analysis children,4GiB/420s,max4 concurrent;
{summary['timeouts']}timeouts; all reaped, owned children0,RUNNING tasks0.
Pins/manager/security/save/guard/gates/SDK and original criteria unchanged.
No subagents/recursive launches/purchase/hardware/credentials/paid-provider
selection/Git staging/commit/push/history rewrite/deletion. Supervisor save pending.

Concrete next `{NEXT}`:
{nextmech}
'''
(ROOT/'CHECKPOINT.md').write_text(text+'\n---\nPreserved prior checkpoint follows.\n\n'+(O/'prior_CHECKPOINT.md').read_text())
for name in ['README_CURRENT.md','AUTONOMOUS_RESUME.md']:(ROOT/name).write_text(text)
for name in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']:(REPO/name).write_text(text+'\nPreserved prior source is hashed in `primary_cycle115_record/source_receipt.json`.\n')
print(json.dumps(dict(summary=SREF,executions=len(executions),newly_qualified=0,next=NEXT)))
