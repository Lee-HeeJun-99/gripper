"""Exact actual positive-tab-capture design evidence, never system release."""
import json,hashlib,subprocess,time
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle82_record';HEAD='54d7aa4c97dc6c543eee4b0aaa9115cd48c9eb41';TASK='goal_primary_shoulders80d_exact_corner_and_structural_transfer82';NEXT='goal_primary_capture82a_bearing_lips_and_admissible_load83'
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
C=B/'cad/exports/primaryP1_capture82a/definition.json';D=rd(C);cr=ref(C);assert len(D['part_references'])==90 and all(ref(q['path'])==q for q in D['part_references'].values());assert all(D['checks'].values())
execs=[dict(reference=ref(p),**rd(p)) for p in sorted(V.glob('primary82_*_execution/execution.json'))];assert len(execs)==len(list(V.glob('primary82_*_execution/plan.json'))) and all(q['reaped'] for q in execs)
queue=rd(B/'INTEGRATED_TASKS.json');selected=next(q for q in queue['tasks'] if q['id']==TASK);assert not any(q.get('status')=='RUNNING' for q in queue['tasks'])
prior=rd(B/'models/primary_system_gate_state81_projection.json');ids=[q['id'] for q in prior['gates']];assert len(ids)==22
names=['primaryP1_tabwrench82_old','primaryP1_tabwrench82_new','primaryP1_captureinvariants82','primaryP1_captureassembly82','primaryP1_productassembly82','primaryP1_captureinstall82','primaryP1_captureseats82','primaryP1_capturejointfaces82','primaryP1_capturestructural82','primaryP1_captureguardP2_82_h2','primaryP1_captureguardP2_82_h1','primaryP1_capturecapP2_82_h1','primaryP1_caplocalP2_82_025']
evidence=[ref(V/n/'summary.json') for n in names];A=V/'primaryP1_tabwrench82_new/summary.json';M=V/'primaryP1_capturestructural82/summary.json';I=V/'primaryP1_identity82/summary.json';release=V/'primaryP1_release82/summary.json';a=rd(A);m=rd(M)
assert a['normal_wrench_matrix_rank']==6 and a['normal_cone_all12'];assert all(rd(V/'primaryP1_captureinvariants82/summary.json')['checks'].values())
nextmechanism=('Continue SAME90part primaryP1_capture82a and source-backed Motor/Drum/Tendon/Root/Mount, cartridge/3Finger/jamming interfaces. New .5mm-stock outboard tab Y/Z lips provide nominal positive seats, NOT capacity or gripper closure. Use existing full-solid P2 FEM with explicit local lip/neck and guard-root resolution, consistent finite-face tractions and independent stress-force/energy; both local and farfield/curvedgeometry refinement must be tested, not adjacent-only or order contrast. NewGuard h2->h1 compliance9.15845percent and cap coarse->local.25 compliance10.95528percent FAIL1percent; .125localP1 SuperLU failed and is preserved, do not repeat unchanged or raise4GiB/420s. Derive signed bearing/preload and Front/Back fastener reactions for actual gravity/tendon/contact before applying an operatingload; no uniformunitface field as capacity/worstcase bound. For unchanged central PET guide, replace nonsmooth scalarrectangle KKT witness exchange with existing exact finiteface/corner normalcone/Jacobian treatment and independent BRep rejection over allmaterial; cached28mm branch timedout420s, no automaticretry/failedseed/clearancefit. Verify all90 actual pose/loadcuts and force1e-8N/common1e-8mm3/Jacobian1e-9m before adopting Root/Motor loads. Retain source minima/process/toolradius/tolerance/preload/host, Mountseat804.353066mm2loss/current45of183/duty/protectedpeak/time.1percent/globalenergy/final3Finger gates. NoStage3.')
failures=dict(status='CYCLE82_ALL_FAILURES_AND_PARTIAL_ARTIFACTS_PRESERVED',failed_executions=[q for q in execs if q['exit_code']!=0],implementation_failures=['primary_guard_quadratic82.py failed int32 JSON serialization at mesh logging. Original source/log/inputs preserved. Separate82b casts node count.','82b h2 andh1 completed fields but failed numpybool JSON serialization, preserving partialsummary/field/iterations. Separate82c casts checkbools; fresh solves complete without rewriting failedbytes.','primary_tab_capture82.py generated unmatched closingparenthesis and omitted finalserialization; originalsource/log preserved. Separate82b corrected source before newCADgeneration.'],physical_numerical_failures=['Oldparent guard P2 h1->.5 compliance5.57121percentFAIL; this oldFront is not currentFront stiffness evidence.','Newguard P2 h2->h1 compliance9.15845percentFAIL; cap P2coarse->local.25 compliance10.95528percentFAIL with farfield1mm fixed, NOTglobalmesh; unchangedfixtureP2h8->6 compliance2.19304percentFAIL.','LocalcapP1 .125 mesh34709nodes/175328tetra reached SuperLU SystemError gstrf invalidarguments at4GiB. No solvedstate/field/summary, no capacity or inferred memory diagnosis; inputs/ports/log preserved.','Cached exact-feature28mmobject branch hit420.087722s timeout, SIGTERM/reaped, no cases/summary. No retry/acceptedload.','First projection command accidentally used18mm instead of inherited28mm plane. Kept as distinct unintendedpose contrast, never a sameposeconvergence result: T.934086824N,N.168466781N,requiredmu1.940372645,mu.4FAIL and conditionalbranch false; no performancecredit.','Pinned officialgolden release audit remainsINTEGRATED_NOT_QUALIFIED; not transferred to newP1.'],historical_failures='All oldAO failures, Mountseatloss804.353066mm2, oldfixtureFEM invalidation,45of183 currentFAIL,contactseam/force/mesh/time/globalenergy/source/preload/host/protectedpeak/final3Finger remain.',existing_evidence_overwritten=False)
put(O/'failures.json',failures)
put(O/'alternatives.json',dict(status='SAME_PRODUCT_PHYSICAL_STRATEGY_REVIEW_WITH_EXECUTED_EVIDENCE',A=dict(mechanism='Retain Xonly tab seats and infer tangential transfer from unspecified friction',decision='REJECT_AS_PHYSICAL_LOADPATH',evidence=ref(V/'primaryP1_tabwrench82_old/summary.json'),blocker='Actual finite normalwrenchspanRank3, only6of12unitdirections; no sourcepreload/friction'),B=dict(mechanism='Integraloutboard .5mmstock upper/lower/outerY lips on sameFront, no addedpart or centralPETrelief',decision='ADOPT_WORKING_CAD_ONLY',evidence=[ref(C),ref(A),ref(V/'primaryP1_captureinvariants82/summary.json')],blocker='Actual positiveareabearing seats and rank6normalcone are geometric only; strain/pressure/material/process/preload/compliance/loadgate stillunqualified'),C=dict(mechanism='Quadraticfullactualsolid finitefaceNeumann references plus exactfeaturecontact solve',decision='USE_NUMERICAL_REFERENCES_ONLY',evidence=ref(M),blocker='MeshFAIL,failedfinelocaldirectsolve,420scontacttimeout,no actualoperatingequilibrium; no unitloadperformance/strength transfer'),externally_blocked=False,strategy_change=True,next_mechanism=nextmechanism))
G=B/'models/primary_system_gate_state82_capture.json';gates=[]
for q in prior['gates']:
 z=dict(q);z.update(status='UNQUALIFIED',evidence=q.get('evidence',[])+[ref(A),ref(M)],reason=q['reason']+' Cycle82 actualFront positiveY/Ztabcapture added; actualnominal90assembly passes but rank6normalwrenchgeometry is not capacity/gripperclosure. P2fullsolidmeshFAIL and coupledoperatingload/source/process/preload/host/time/globalenergy missing.');gates.append(z)
put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_POSITIVE_TAB_CAPTURE_DESIGN',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state81_projection.json'),criteria_unchanged=True,criteria=prior['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json';metrics=dict(actual_changed_solids=1,unchanged_STEPs=89,added_Front_volume_mm3=rd(V/'primaryP1_captureinvariants82/summary.json')['added_volume_mm3'],removed_Front_volume_mm3=0,central_PET_slot_delta_mm3=0,old_normal_wrench_rank=3,new_normal_wrench_rank=6,old_normal_cone_directions=6,new_normal_cone_directions=12,upper_lower_each_tab_edge_area_mm2=.64,outer_each_tab_area_mm2=1.,retained_X_seats_mm2=[16.,16.,16.,16.],new_guard_P2_h1_compliance_mm_N=rd(V/'primaryP1_captureguardP2_82_h1/summary.json')['normal_work_compliance_mm_N'],new_cap_P2_local025_compliance_mm_N=rd(V/'primaryP1_caplocalP2_82_025/summary.json')['axial_opening_compliance_mm_N'],structural_groups=m['groups'])
put(summary,dict(status='ACTUAL_SAME_P1_POSITIVE_TAB_CAPTURE_DESIGN_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,actual_changed_CAD=D['changed_CAD_files'],primary_parts=90,product_parts=72,test_fixture_parts=18,local_metrics=metrics,actual_product_results=evidence,source_identity=ref(I),official_golden_audit=ref(release),source_backed_standard_parts=ref(B/'models/standard_drive/batch6_sources1/reviewed.json'),source_material_contract=ref(B/'models/materials/primary_material_contract1.json'),producer=ref(Path(__file__)),solved_local_mechanisms=['Actual originalXonlytabseats cannot provideY/ZforceorXmoment without friction/preload. New upper/lower/outside nominalbearing surfaces make fullnormalwrenchspan with no addedpart; not measurednormalforceclosure or capacity.','Added19.84mm3 newFrontmaterial, no removal, centralPETslotexactand89otherSTEPsexact. Positive added-to-originalmaterialinterfaces: two7mm2outer andtwo8.96mm2horizontal, actualsinglevalidFront.','Fresh90bodyreimport/finalpairs/orderedassembly/RFdriver/tendonroutes/fixtureinstall/eighttoolenvelopesand16Terminalapproaches pass nominalsampled scopes;23Root/Mount/fixture seats staypositive. NoCCD/thread/preload/processclaim.','WholeactualnewFront guardnormalandcapopening tractions use finite actualfaces, nofixedDOF, neutralrigidgauges, independentstress-force/energy andsameP1loadrestriction. HigherorderremovescoarseP1stiffnessbias, but existing1percentmesh remainsFAIL.'],accepted_physical_product_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,SOFA_runs=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,system_gate_state=ref(G),failures=ref(O/'failures.json'),alternatives=ref(O/'alternatives.json'),executions=execs,execution_count=len(execs),analysis_child_seconds=sum(q['elapsed_s'] for q in execs),all_owned_children_reaped=True,RUNNING_tasks=0,hardware_status='NOT_MEASURED',whole_system_release=False,next_task_id=NEXT,next_mechanism=nextmechanism))
state=rd(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_POSITIVE_TAB_CAPTURE_DESIGN_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],product_fixture_exports=D['exports'],selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle=82,latest_cycle_summary=ref(summary),latest_evidence=evidence,historical_previous_state=ref(O/'prior_product_prototype__stage12_integrated__PRIMARY_PRODUCT.json'),historical_previous_primary=ref(B/'cad/exports/primaryP1_shoulders80d/definition.json'),historical_evidence_applicability='OldFrontFEM doesnotvalidate changedFront. Exactsame fixtureSTEP/ports permitonlysameunittractionreference, notcoupledload/supportbound. HistoricalAO/keeper/oldfixturefields preserved, notcurrentrelease.',physical_model='Actual90STEP/BOM72product18fixture. Same centralPETslot/tabs/frontU/backbridge with added actual .5mm-stock outboard top/bottom/outerY lips. Nominalnormalwrenchrank6 is notmeasurednormalcapacity/gripperclosure.',load_BC='NewwholeFrontunitXguard and axialcapopening finiteface traction branches only. TypicalE69GPa/.3,no physicalfixedDOF; independentforce/energy. Actual100g/cable/edgecontact/preload/friction/FrontBackbolts/capbearing/hostoperatingload remainsunqualified. No rejectedRoot/Motorcuts adopted.',current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism)
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
r=rd(B/'CANDIDATE_RELEASE_STATUS.json');r.update(status='ACTUAL_POSITIVE_TAB_CAPTURE_DESIGN_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,system_gate_state=ref(G),qualified_stage2_gate_count=0,gates=gates,latest_actual_product_validation=ref(summary),official_gate_audit=ref(release));put(B/'CANDIDATE_RELEASE_STATUS.json',r)
selected.update(status='DESIGN_IMPLEMENTED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='ActualsingleFrontpositiveY/Ztabcaptureandfresh90assembly/newfullsolidFEM; meshFAIL,cachedcontacttimeout,physicalequilibria0,all22UNQUALIFIED. No failedstate earnsperformancecredit.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2507,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED; actual90bodyoperatingequilibria0','Newtabpositivebearing geometry only; pressure/strain/preload/process/source/capacitymissing','NewFrontP2guardandlocalcapmesh1percentFAIL; local.125P1solverfailed','28mmexactfeaturecachedbranch420stimeout; no automaticretry or adoptedload','Mountseatloss804.353066mm2/current45of183/duty/protectedpeak/time/globalenergy/final3Finger open'])
assert not any(q['id']==NEXT for q in queue['tasks']);queue['tasks'].append(nt);queue['latest_cycle82_summary']=ref(summary);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEsameP1workingdesign; allfailurespreserved; NoStage3.'))
text=f'''# Same P1 actual positive tab capture — cycle82, 2026-11-28

Starting actual HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary is now **primaryP1_capture82a**, same90parts:72product/18fixture,
separate from failedAO. Motor→Drum→Tendon→Finger→Root→Mount→fixture→externalplate.
Source-backed drive/Root standard parts, cartridge, distal PET sliding,3Finger
and future jamming interfaces retained. WorkingStage2design, NOT released.
Definition `{C}` SHA256 `{cr['SHA256']}`.

**Changed actual CAD: F0_TERMINAL_FRONT STEP/STL.** Added19.84mm³, removed0;
89otherSTEPsexact and central14.6mm PETslot exact. Integral .5mm-stock upper/lower
andouterY lips cover outboardtabedges, .2mmoverhang, upperZ-95 preserves88mm
freeRailspan. Two7mm²outer andtwo8.96mm²horizontal actualmaterialconnections.
Existing four16mm²Xseats retained; neweachupper/loweredge.64mm², outereach1mm².
OldXonlynormalwrenchrank3/6of12directions becomesrank6/12of12nominaldirections.
This is finitefaceGEOMETRY, notpressure/preload/capacity/measurednormalLP or
3Fingerwrenchclosure. No unspecifiedfriction tie supplies missingY/Zloadpath.

Fresh90bodyreimport/finalpairs/orderedassembly/RFdriver/tendonroute,16bareTerminal
approaches,fixtureinstallation andeighttoolenvelopes pass nominalsampledscopes.
All23Root/Mount/fixture seats remainpositive. NoCCD/threadtightening/tolerance/
manufacturing/host/preloadcertificate. Physicalmass/inertia remainnull.

WholeactualnewFrontFEM: Xguard-to-tabnormal1N and opposingactualupper/lower
capopening1N; P1/P2 finitefacepullback, nofixedDOF, neutralrigidgauges,
independentstress-force/energy, exactP1loadrestriction. Referencebranches only,
NOTactualgravity/tendon/edgecontact/preload or worstcasecapacity.
NewGuardP2h2→h1 compliance9.15845%FAIL1%; newcapcoarse→local.25
10.95528%FAIL; fixed1mmfarfield localcontrast is NOTglobalconvergence.
NewcaplocalP2compliance3.129560172e-5mm/N, newguardh1P2.000985709947mm/N.
OldparentGuardP2h1→.5 5.57121%FAIL and cannotvalidatechangedFront.
UnchangedactualwindowfixtureP2h8→6 2.19304%FAIL; exactpartunitreference only.
TypicalE69/200GPa is NOTsourcestrengthminimum. No strength/stiffnessgatePASS.

Failures preserved: int32andnumpyboolserialization (partialfields/summaries),
firstCADproducerSyntaxError; separatecorrectedproducers completefreshoutputs.
LocalcapP1.125 has34709nodes/175328tetra and SuperLUSystemError, no solvedfield.
Cachedexactfeature28mmcontactbranch timedout420.087722s, SIGTERM/reaped, no
cases/summary and no retry. First18mmcommand is an unintendeddistinctposecontrast,
NOTsameposeconvergence: requiredmu1.94037FAILassumed.4, no performancecredit.
Actual90bodyoperatingequilibria0. Existing45/183currentfail,Mountseatloss
804.353066mm²,oldfixtureFEMinvalidation,duty/protectedpeak/time/globalenergy
/source/process/preload/host/final3Finger failures remain. Officialgolden
release audit INTEGRATED_NOT_QUALIFIED; noPASStransferred.

Newsystemgatesqualified0; all22UNQUALIFIED: {', '.join(ids)}.
HardwareNOT_MEASURED. **NoStage3.** Existingcriteria/pins unchanged.
Execution/source/results/failures: `{summary}`, `{O/'receipt.json'}`.
Executed{len(execs)}bounded4GiB/420schildren; sum{sum(q['elapsed_s'] for q in execs):.6f}s,
timeouts{sum(q['timeout'] for q in execs)},STOPevents{sum(q['STOP'] for q in execs)}.
All ownedchildren reaped; RUNNINGtasks0. NoGitadd/commit/push/rewrite/deletion,
subagents/recursivelaunches/SDK/purchase/hardware/credentials/providerselection.
Manager/security/save/guard/gatepins and childGitreadonlyboundaries retained.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exactbyte request `runtime/goal_authorized_20261127_7/save_request82.json`;
Supervisoralone verifies/saves. Originalstate archived in `primary_cycle82_record`.
'''
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:p.write_text(text+'\n---\n\n'+p.read_text())
print(json.dumps(dict(summary=ref(summary),executions=len(execs),child_seconds=sum(q['elapsed_s'] for q in execs),newly_qualified=0,remaining=22,next=NEXT)))
