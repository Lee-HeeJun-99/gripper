"""Record actual same-P1 planar guide/outboard Rail capture engineering cycle."""
import json,hashlib,subprocess
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle80_record'
HEAD='7c8bedfe00f05e6d9ae5042d8df9fb205a02c5f1';TASK='goal_primary_window79e_distal_slide_guide80';NEXT='goal_primary_shoulders80d_full_material_contact_load81'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):p=Path(p);return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
pins=rd(R/'ledger.json')['source_pins'];assert all(ref(p)['SHA256']==h for p,h in pins.items())
C=B/'cad/exports/primaryP1_shoulders80d/definition.json';D=rd(C);cr=ref(C);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values())
A=V/'primaryP1_shouldersaudit80_816/summary.json';audit=rd(A);ar=rd(audit['audits']['path']);assert len(ar)==10 and audit['accepted_local_branches']==0
seat=V/'primaryP1_shouldersseats80b/summary.json';assembly=V/'primaryP1_shouldersassembly80/summary.json';inner=V/'primaryP1_shouldersinner80/summary.json';install=V/'primaryP1_shouldersinstall80/summary.json';faces=V/'primaryP1_shouldersfaces80/summary.json';guard=V/'primaryP1_shouldersguard80/summary.json';drive=V/'primaryP1_shouldersdrive80/summary.json';identity=V/'primaryP1_identity80b/summary.json';release=V/'primaryP1_release80b/summary.json'
assert all(rd(seat)['checks'].values()) and all(rd(assembly)['checks'].values()) and rd(inner)['failed_poses']==0
assert rd(install)['failed_poses']==0 and rd(install)['failed_tools']==0 and all(rd(faces)['checks'].values()) and all(rd(guard)['checks'].values())
assert all(rd(identity)['trusted_source_checks'].values())
execs=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary80_*_execution/execution.json'))];assert len(execs)==42 and all(q['reaped'] for q in execs)
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);assert not any(q.get('status')=='RUNNING' for q in queue['tasks'])
prior=rd(B/'models/primary_system_gate_state79_window.json');ids=[q['id'] for q in prior['gates']];assert len(ids)==22
old=rd(B/'cad/exports/primaryP1_window79e/definition.json');changed=[k for k in D['part_references'] if D['part_references'][k]!=old['part_references'][k]];assert sorted(changed)==['F0_RAIL_L','F0_RAIL_R','F0_TERMINAL_BACK','F0_TERMINAL_FRONT']
newcad=[Path(D['part_references'][k]['path']) for k in changed];newcad=[p for s in newcad for p in [s,s.with_suffix('.stl')]]
rows=[rd(V/f'primaryP1_shouldersload80_n{n}/cases.json') for n in [8,16]]
nextmechanism=('Continue SAME90part primaryP1_shoulders80d, continuous X49 PET guide and actual outboard Rail tabs/front U shoulders/back bridge; four16mm2 nominal seats and original free Rail blanks retained. Use the existing planar arc solver with exact finite arc/plane/corner contact extrema over ALL PET material and material-relative Rail normal projection, rather than same-material Rail pairing or a77mm rigid cuff. Current88mm tab-support reduction is conditional: independently reject PET/Rail/Terminal intersections and nonsmooth Jacobian failures before accepting loads. At10deg newtensions2.6805685/2.6389442N differ1.5773percent; no state is independently accepted. Do not fit clearance/material, propagate failed seeds or use rejected Root/Motor cuts as design loads. Then bound actual tab/bridge/6mm2guard and windowfixture/Mount/host/preload compliance under justified forces; Mountseat804.353066mm2 lossFAIL, protectedpeak/duty/source minima/tolerance/1percentmesh/.1percenttime/globalenergy/final3Finger remain. NoStage3.')
put(O/'alternatives.json',dict(status='ACTUAL_SAME_PRODUCT_ALTERNATIVES_EXECUTED',A=dict(mechanism='Full-depth central slot without new Rail retention',candidate=ref(B/'cad/exports/primaryP1_slide80a/definition.json'),decision='REJECT',blocker='Actual valid CAD and assembly do not restore removed lower Rail capture; explicit retention audit FAIL.'),B=dict(mechanism='Planar upper guide retaining lower5mm original grip',candidate=ref(B/'cad/exports/primaryP1_slide80b/definition.json'),decision='PRESERVED_INTERMEDIATE',blocker='Retained originalgrip but lower contact/seam and inherited PETdomain/77mmcuff problems remain; numerical states rejected.'),C=dict(mechanism='Continuous central PET guide plus outboard .2mm Rail flanges and actual Terminal U/back seats',candidate=cr,decision='ADOPT_WORKING_DESIGN_NOT_RELEASE',blocker='Tab-only80c lacked seats; actual80d gives four16mm2 clipped seats. Preload/strength/compliance and all10canonical loadstates remain unqualified.'),externally_blocked=False,next_mechanism=nextmechanism))
put(O/'failures.json',dict(status='ALL_NEW_AND_HISTORICAL_FAILURES_PRESERVED',failed_executions=[q for q in execs if q['exit_code']!=0],CAD_failures=[dict(candidate='primaryP1_slide80a',evidence=ref(V/'primaryP1_slideverify80a/summary.json'),reason='Fullslot removes lower Rail capture despite nominalassemblyPASS.'),dict(candidate='primaryP1_tabs80c',evidence=ref(V/'primaryP1_tabsseats80/summary.json'),reason='Outboard tabs alone have no front/back finite seats; no retentionfunction claim.')],execution_failures=['80_08 n16 IndexError in inherited featureexchange: model stations updated but tangent stations stale. Partialcases and source preserved; separate80c producer synchronizes both and asserts rowcounts.','Original seatverifier filters merged backface by its centroid; reports0 on80d though commonface spans inward/outward. Separate80b verifier clips actualRail solid to declared outboardregion before commonface integration; all four16mm2. Originalfailure preserved.'],model_failures=['Inherited Terminal contact omitted all PETmaterial s<RailLength; fullmaterial-domain contrast adds these constraints and fails independently too.','Old77mm idealcuff reduction not transferred to outboardtab capture atZ-95; separate88mm model/analytic/independent sources used. Fullcutconstraint/connector/backing compliance still unknown.','Original unexecuted verify_slide_load80.py draft treated first lowergrip entry as an axialstop; it was never used as finalcriteria. Actualguide is open and has no invented axialstop. Corrected separateverifiers report materialtravel without treating axialentry as failure/PASS.','Final10/10 independent states rejected for geometry/Jacobian/KKT/friction or mesh ineligibility. No rejected state becomes designload.'],historical='All prior45/183 currentFAILs, Mountseat804.353066mm2lossFAIL, oldfixtureFEM invalidation, previous contact/seam/mesh/time/globalenergy/host/material/process/preload/protectedpeak failures retained.',criteria_unchanged=True,existing_evidence_overwritten=False))
G=B/'models/primary_system_gate_state80_shoulders.json';gates=[]
for q in prior['gates']:
 r=dict(q);r.update(status='UNQUALIFIED',evidence=q.get('evidence',[])+[cr,ref(A),ref(seat)],reason=q['reason']+' Cycle80 actual openPETguide/outboard Rail capture has finite seats and nominalassembly only. All10independent loadstates rejected;88mm support model conditional, tab/Ubridge strength/preload/source minima and oldfixture/host gates remain.');gates.append(r)
put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_OPEN_GUIDE_OUTBOARD_CAPTURE',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state79_window.json'),criteria_unchanged=True,criteria=prior['criteria'],newly_qualified_system_gates=[],gates=gates))
metrics=dict(changed_product_parts=changed,unchanged_window79e_STEP_count=86,unchanged_standard_motor_hub_root_fixture=True,nominal_outboard_tab_seat_areas_mm2=[q['outboard_nominal_seat_area_mm2'] for q in rd(seat)['rows']],PET_slot_X_mm=49,PET_slot_Y_mm=[-7.3,7.3],PET_slot_Z_mm=[-101,-84],Rail_tabs_X_mm=[50.3,50.5],Rail_tabs_absolute_Y_mm=[2.5,10.5],Rail_tabs_Z_mm=[-100,-95],Rail_support_datum_Z_mm=-95,conditional_Rail_span_mm=88,old77mm_model_not_transferred=True,internal_half_installation_poses=rd(inner)['pose_count'],finite_root_mount_fixture_seats=rd(faces)['finite_seat_pairs'],wholeproduct_installation_poses=rd(install)['pose_count'],tool_envelopes=rd(install)['tool_count'],conditional_branches_per_mesh=[sum(q['conditional_static_branch_accepted'] for q in rr) for rr in rows],n8_tensions_N=[q['tension_N'] for q in rows[0]],n16_tensions_N=[q['tension_N'] for q in rows[1]],n8_PET_relative_travel_mm=[q['PET_material_relative_travel_mm'] for q in rows[0]],n16_PET_relative_travel_mm=[q['PET_material_relative_travel_mm'] for q in rows[1]],canonical_states=10,canonical_accepted=0,mesh_pairs=audit['mesh_pairs'],original_current_failure_count=45,original_current_rows=183)
S=O/'summary.json';put(S,dict(status='ACTUAL_P1_OPEN_PET_GUIDE_AND_OUTBOARD_RAIL_CAPTURE_ADVANCED_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,actual_changed_CAD=[ref(p) for p in newcad],primary_parts=90,product_parts=72,test_fixture_parts=18,producer=ref(Path(__file__)),actual_product_results=[ref(p) for p in [seat,assembly,inner,install,faces,guard,A,drive]],source_identity=ref(identity),source_backed_standard_parts=ref(B/'models/standard_drive/batch6_sources1/reviewed.json'),source_material_contract=ref(B/'models/materials/primary_material_contract1.json'),local_metrics=metrics,solved_local_mechanisms=['Four actual changed productpart solids establish separate centralPETsliding and outboardRailcapture geometry in same90part Motor/Drum/Tendon/Finger/Root/Mount/fixture specimen.','Independent clipped actualBRep commonfaces show16mm2 at each of4front/back outboardRail seats; freeRailblank geometry unchanged. This is not capacity/preload.','Fresh actual90solid/finalpairs/orderedmoduleassembly/RFtool/Tendonroute, fixtureinstallation,8tools and16Terminalhalfapproaches pass finite nominal scopes.','FullPETmaterial-domain contrast exposes formerlyomitted contacts; separate88mm tab-support kinematics/energy/Jacobian/independentsector audit prevents transfer of old77mm idealcuff loads.'],accepted_physical_product_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,SOFA_runs=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,system_gate_state=ref(G),failures=ref(O/'failures.json'),alternatives=ref(O/'alternatives.json'),official_golden_audit=ref(release),executions=execs,execution_count=len(execs),analysis_child_seconds=sum(q['elapsed_s'] for q in execs),all_owned_children_reaped=True,RUNNING_tasks=0,hardware_status='NOT_MEASURED',whole_system_release=False,next_task_id=NEXT,next_mechanism=nextmechanism,limitations=['No actual90body compliant equilibrium, installed3Finger closure, hardware, physicalmass/inertia or globalstoredenergy certificate.','Nominal .2mm Rail tabs and U/back bridges require material minima/preload/prying/grip/tabroot/guidecontact/host strength and compliance, not a mere finiteface PASS.','FinalPET/Rail sector audit includes actualclipped/posed capturedRailtabs; flexiblefreeRail/PET sectors use conservative transverse widths, not a fully resolved3D continuum surface.','All22 originalcriteria and1percentmesh/.1percenttime remain. NoStage3.']))
state=rd(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_OPEN_GUIDE_OUTBOARD_CAPTURE_WORKING_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],product_fixture_exports=D['exports'],selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle=80,latest_cycle_summary=ref(S),latest_evidence=[ref(p) for p in [seat,assembly,inner,A,drive]],historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),physical_model='Actual90STEP/BOM,72product/18fixture. ContinuouscentralPETslot,twooutboardRailtabs,frontUshoulders/backbridge. New88mm tab-support planar reduction conditional and all10canonicalstates rejected.',load_BC='Fixedfiniteprism apothem28mm,z[-120,-20]mm;actualpairedguardedges;conditional100g/3gravitytraction,normal/cableunknownssolved. Root/Motor idealcuts not accepted designloads; tab/preload/fixture/host compliance unknown.',current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism)
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_OPEN_GUIDE_OUTBOARD_CAPTURE_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,system_gate_state=ref(G),qualified_stage2_gate_count=0,gates=gates,latest_actual_product_validation=ref(S),official_gate_audit=ref(release));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='DESIGN_ADVANCED_UNQUALIFIED',result=ref(S),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='Actual4part openPETguide/outboardRailtab/frontU/backbridge design; finite4x16mm2seats andassembly checked. All10canonicalstates/mesh and22systemgates remainunqualified.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2505,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(S),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;actual90bodyoperatingequilibria0','WholePET Terminal arc/plane/corner seams and same-material Rail pairing still fail independent geometry/Jacobian; all10states rejected','Tab/U/backbridge/preload/6mm2guard/host/windowfixture/Mountseatloss notqualified','Current45/183historicalFAIL,physicalfriction,duty/protectedpeak,time.1percent/globalenergy/final3Finger open'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue['latest_cycle80_summary']=ref(S);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEcoherentP1;allfailurespreserved;NoStage3.'))
text=f'''# Same P1 actual open PET guide and outboard Rail capture — cycle80, 2026-11-28

Starting actual HEAD `{HEAD}`. Selected `{TASK}`. ONE primary is now
**primaryP1_shoulders80d**, same **90 parts: 72 product / 18 fixture**, separate
from failed AO. Definition `{C}`. Working Stage2 design, NOT released.
Motor → Drum → Tendon → Finger → Root → product Mount → separate fixture →
external plate remains the actual assembly path. Source-backed standard Motor,
hub, Root nuts/bolts, cartridge,3-Finger and future jamming interfaces retained.

Actual changed solids: **Terminal Front, Terminal Back, Rail L, Rail R**.
Continuous central PET slot X49,Y±7.3,Z[-101,-84]mm replaces the curved front
funnel. Two .2mm lower Rail flanges occupy |Y|[2.5,10.5],Z[-100,-95]mm.
Actual front U shoulders and back bridge route the Rail capture around the PET
slot. Independent clipped commonfaces give **four16mm² tab seats**. Original
free Rail blanks are exact;86 other window79e STEP references remain exact.
Product/fixture CAD and BOM ledgers remain disjoint; physical mass/inertia null.

Fresh reimported90solid/finalpairs/orderedmoduleassembly/RFtool/Tendonroute,
fixture installation and8tool envelopes pass finite nominal checks. Both bare
Terminal halves approach actual PET/Rail tabs in16 sampled poses without volume
interference. All23Root/Mount/fixture nominal seats remain positive. No CCD,
thread tightening, manufacturing tolerance, preload, capacity or hardware claim.
The unchanged26mm² guard faces and6mm² roots retain the rigid0..90deg support
bound. New front/back/tab/bridge strength and process minima remain unqualified.

Failures drove actual revisions and remain immutable. Fullslot80a removed Rail
capture; retainedgrip80b kept a lower contact seam. Tab-only80c had NO outboard
seats;80d adds the actual U/back seats. First seat verifier rejected merged back
faces by centroid. The separate canonical verifier clips the declared outboard
Rail solid before exact face intersection; it measures16mm² each, without
changing the positive-area criterion. Every earlier failure/source is preserved.

The inherited model omitted PET material s<RailLength from Terminal contact.
Full-material-domain experiments expose that missing interaction. Outboard tab
support atZ-95 also invalidates transfer of the77mm idealcuff: new independent
rod/analytic/sector sources use **88mm**, correct cable/guard offsets and actual
posed captured Rail tabs. This remains an ideal connector/support contrast.
Original feature/tangent row synchronization IndexError and partialn16 output
are preserved; a separate producer synchronizes both station sets.

Final n8/n16 static branches under fixed finite object and100g/3vertical traction
are numerical contrasts only. **Independent audit accepts0/10**. PET/Rail/Terminal
BRep intersections, contact Jacobian/KKT/friction failures remain. Loaded8→16
mesh comparisons all fail at least one unchanged1% metric; the0degree numerical
pair is ineligible. At10degrees T=2.680568522/2.638944241N differs1.577308%,
normal differs1.861631%, raw contact displacement1.009787%. These are NOT design
loads. Root/Motor sixwrenches, material-relative PET travel and source-backed
motor current/speed diagnostics are retained with rejection flags. No admissible
fullstroke demand, real friction, drive duty or protected peak is established.
Original45/183 current failures remain; no invalid state earns performance credit.

New system gates qualified **0**; all **22 UNQUALIFIED**:
{', '.join(ids)}.
Window Mountseat804.353066mm²lossFAIL and oldfixtureFEM invalidation remain.
No source minimum/preload/prying/host/1%mesh/.1%time/globalenergy/final3Finger
release. Hardware NOT_MEASURED. **No Stage3.**

Executed42 bounded4GiB/420s analysis children, actual sum
{sum(q['elapsed_s'] for q in execs):.6f}s; timeout{sum(q['timeout'] for q in execs)},STOPevents{sum(q['STOP'] for q in execs)}.
All children reaped; RUNNING tasks0. Commands/exits/logs/results and intake hashes:
`{S}` and `primary_cycle80_record/receipt.json`. Source pins match. Manager,
security/save/guard/gate/criteria/SDK unchanged. No Gitadd/commit/push/history
rewrite/deletion/subagents/recursive workers/purchase/hardware/credentials/provider
selection. Workspace and child Git read-only boundaries retained.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact-byte save request: `runtime/goal_authorized_20261127_7/save_request80.json`.
Supervisor alone verifies and saves. Prior state files are archived in
`primary_cycle80_record`; original candidates/evidence remain untouched.
'''
cp=B/'CHECKPOINT.md';cp.write_text(text+'\n---\n\n'+cp.read_text())
for p in [Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+'\n---\n\n'+p.read_text())
print(json.dumps(dict(summary=ref(S),candidate=cr,execution_count=len(execs),child_seconds=sum(q['elapsed_s'] for q in execs),newly_qualified=0,remaining=len(ids))))
