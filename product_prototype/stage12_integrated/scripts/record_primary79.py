"""Record one actual P1 guard/window design cycle, preserving all failed evidence."""
import json,hashlib,subprocess,shutil
from pathlib import Path
B=Path('product_prototype/stage12_integrated');V=B/'validation/integrated';R=B/'runtime/goal_authorized_20261127_7';O=V/'primary_cycle79_record'
HEAD='1ffc83ec08047475fe9ad0c43cf0f4e4a13d4e2f';TASK='goal_primary_standard77a_finitepad_object_contact79';NEXT='goal_primary_window79e_distal_slide_guide80'
def read(p):return json.loads(p.read_text())
def put(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
pins=read(R/'ledger.json')['source_pins'];assert all(ref(Path(p))['SHA256']==h for p,h in pins.items())
C=B/'cad/exports/primaryP1_window79e/definition.json';D=read(C);cr=ref(C);assert len(D['part_references'])==90 and all(ref(Path(q['path']))==q for q in D['part_references'].values())
A=V/'primaryP1_windowaudit79_816/summary.json';audit=read(A);ar=read(Path(audit['audits']['path']));assert len(ar)==8 and audit['accepted_local_branches']==0
GP=V/'primaryP1_guardverify79b/summary.json';guard=read(GP);AP=V/'primaryP1_windowassembly79/summary.json';assembly=read(AP);IP=V/'primaryP1_windowinstall79/summary.json';install=read(IP);FP=V/'primaryP1_windowfaces79/summary.json';faces=read(FP)
assert all(assembly['checks'].values()) and install['failed_tools']==0 and install['failed_poses']==0
assert all(guard['checks'].values()) and D['checks']['new_fixture_valid_single'] and not D['checks']['all10_interface_areas_preserved']
seeds=[V/'primaryP1_guardseed79_n8',V/'primaryP1_guardseed79_n16'];sr=[read(p/'cases.json') for p in seeds]
executions=[dict(reference=ref(p),**read(p)) for p in sorted(V.glob('primary79_*_execution/execution.json'))]
assert executions and all(q['reaped'] for q in executions)
assert all((p/'execution.json').exists() for p in V.glob('primary79_*_execution'))
queue=read(B/'INTEGRATED_TASKS.json');selected=next(t for t in queue['tasks'] if t['id']==TASK);assert not any(t.get('status')=='RUNNING' for t in queue['tasks'])
old=read(B/'models/primary_system_gate_state78_contact.json');ids=[q['id'] for q in old['gates']];assert len(ids)==22
O.mkdir()
for name in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','CANDIDATE_RELEASE_STATUS.json']:shutil.copyfile(B/name,O/('prior_'+name))
commons=[Path(p) for p in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']]
for p in commons:shutil.copyfile(p,O/('prior_common_'+p.name))
nextmechanism='Continue SAME90part primaryP1_window79e, integralTerminalcontactguard and actualouterUwindowfixture. Replace the distal curvedfunnel/seam with a manufacturable open sliding-guide/retention geometry using proven planar/contact models, while preserving distalPET axialsliding, swivel/tendon retention, cartridge and3Finger/jamming extension. Derive the material-relative PET travel and admissible normal/cable load from fixed finiteobjectpose/gravity and positivebend; do not fitclearance to failedstates, propagate failedcontinuation seeds, hide negativebend or treat huge/negativeT asdesignloads. Independently check actualdeformedPET/Rail/Terminal nonoverlap and normalvirtualwork before adopting Root/Motor sixwrenches. Then verify actual6mm2guardlands and windowUbridge/Mount/host compliance under justifiedloads; Mountseat804.353066mm2loss remainsFAIL, oldfixtureFEM invalidated. Retain45/183 currentFAILs, protectedpeak/duty/materialminimum/physicalfriction/process/tolerance/1percentmesh/.1percenttime/globalenergy/final3Finger gates. NoStage3.'
newcad=[B/'cad/exports/primaryP1_guard79c/F0_TERMINAL_FRONT.step',B/'cad/exports/primaryP1_guard79c/F0_TERMINAL_FRONT.stl',B/'cad/exports/primaryP1_window79e/BENCH_SUPPORT.step',B/'cad/exports/primaryP1_window79e/BENCH_SUPPORT.stl']
original=read(B/'cad/exports/primaryP1_standard77a/definition.json');unchanged=sum(D['part_references'][k]==r for k,r in original['part_references'].items());assert unchanged==88
areas=D['finite_interface_comparison'];mount=next(q for q in areas if q['label']=='Mount_fixture_face');lost=mount['original_area_mm2']-mount['new_area_mm2']
prior_ar=read(V/'primaryP1_seedprismaudit79_816/audits.json')
fixture_before=max(h['common_mm3'] for r in prior_ar for h in r['actual_BRep_intersections'] if h.get('part')=='BENCH_SUPPORT' and h.get('other')=='OBJECT')
fixture_after=max([h['common_mm3'] for r in ar for h in r['actual_BRep_intersections'] if h.get('part')=='BENCH_SUPPORT' and h.get('other')=='OBJECT'] or [0.])
assert fixture_before>50000 and fixture_after==0
put(O/'alternatives.json',dict(status='SAME_PRODUCT_MECHANICAL_ALTERNATIVES_EXECUTED_NOT_EXTERNAL_BLOCK',A=dict(mechanism='Originaltwo10mm2pads,worldX normal or virtualbottom',decision='REJECT',evidence=ref(V/'primaryP1_prismaudit79_816/summary.json'),blocker='Actualobject hitsSwivel/Terminal before presumed pads;originalmu.4gravitybranchfails10degrees and independentgeometry/seam/KKT/mesh reject.'),B=dict(mechanism='Integralpairedforward/lower contactguard on SAME Terminal',decision='IMPLEMENTEDaftertwofailedfastenerclearanceversions',evidence=ref(GP),blocker='New6mm2 roots,contactedgepressure/material/strength/process unqualified;doesnotfixinternalPETguide.'),C=dict(mechanism='Actualfixture objectwindow plus externalUconnection',decision='IMPLEMENTEDworkingcandidatewindow79e',evidence=ref(C),blocker='Initialwindow splitsfixture;outerUreconnects butMountseatloses804.353066mm2,notrelaxed. Newfixtureload/FEM/hostbounds required.'),next_mechanism=nextmechanism,externally_blocked=False,hardware='NOT_MEASURED'))
put(O/'failures.json',dict(status='ALL_CYCLE79_FAILURES_PRESERVED',failed_executions=[q for q in executions if q['exit_code']!=0],initial_errors=['Python3.10 starred-subscript syntax; archivedfailed_source.py','Missing OCP environment before reuse existing/tmp paths','Unmatchedparenthesis in guardproducer; exactfailed_source.py archived','Wrong facehelper signature; originalsource/result retained','InvaliddeformedsectorBRep AssertionError; canonicalaudit explicitlyrecords constructionerror and rejects,neverreplaces it with zero geometry'],CAD_failures=[dict(candidate='primaryP1_guard79a',interferences=read(B/'cad/exports/primaryP1_guard79a/summary.json')['interferences']),dict(candidate='primaryP1_guard79b',interferences=read(B/'cad/exports/primaryP1_guard79b/summary.json')['interferences']),dict(candidate='primaryP1_window79d',result=ref(V/'primaryP1_windowsplit79/summary.json')),dict(candidate='primaryP1_window79e',failed_check='all10_interface_areas_preserved',Mount_area=mount)],numerical_failures='All8canonicalwindowstates rejected. Originalguardcontinuation reachedhuge/nonphysicalornegativecable branches and negativebend; no designload or performancecredit. Independentpositive-parentseeds stillfail actualPET/Rail/Terminal BRep/seam/KKT/mesh.',metadata_correction='Archived79b/79cinputs textual z[-104,-90] isstale; numericalOFFSET[-.0224,-.0135]/HALF.0065 loadedfromactualguard79c definition, so actualfacesz[-104,-91],26mm2 verified independently. Finalsource textcorrected, oldproducer/inputs unchanged.',source_and_scope='Existingmanufacturerdrive/standardhub/class8Rootnut evidence reused, no newcertificate/purchase/hardware. Old183currentfailures andallhistoricalmesh/time/energyfailures retained.',no_existing_evidence_overwritten=True))
gates=[]
for q in old['gates']:
 row=dict(q);row.update(status='UNQUALIFIED',evidence=q.get('evidence',[])+[ref(A),ref(C)],reason=q['reason']+' Cycle79newTerminalguard/windowfixture are actualCAD,notrelease. Noacceptedphysicalequilibrium;oldfixtureFEMnotcurrent,MountseatlossFAIL andPET/Terminal/seam/KKT/mesh remain.');gates.append(row)
G=B/'models/primary_system_gate_state79_window.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_GUARD_WINDOW_WORKING',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state78_contact.json'),criteria_unchanged=True,criteria=old['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json'
put(summary,dict(status='ACTUAL_P1_GUARD_AND_WINDOW_DESIGN_ADVANCED_ALL22_UNQUALIFIED',category='DESIGN_CHANGE',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,actual_changed_CAD=[ref(p) for p in newcad],changed_actual_parts=['F0_TERMINAL_FRONT','BENCH_SUPPORT'],unchanged_original77_STEP_count=unchanged,primary_parts=90,product_parts=72,test_fixture_parts=18,producer=ref(Path(__file__)),actual_product_results=[ref(C),ref(GP),ref(AP),ref(IP),ref(FP),ref(A)],retained_numerical_contrasts=[ref(p/'summary.json') for p in seeds]+[ref(V/'primaryP1_prismaudit79_816/summary.json'),ref(V/'primaryP1_guardaudit79c_816/summary.json'),ref(V/'primaryP1_seedprismaudit79_816/summary.json')],source_identity=ref(V/'primaryP1_identity79b/summary.json'),source_backed_parts=ref(B/'models/standard_drive/batch6_sources1/reviewed.json'),source_material_contract=ref(B/'models/materials/primary_material_contract1.json'),solved_local_mechanisms=['Actualintegralpairedcontactguard shieldsrigidTerminal/swivel overALLpositive0..90degrees byconservativeBRepbounds.','Actual90parts/BOM/reimported nominalpairs andsampledorderedassembly,RFtool/Tendonroute,Mountinstallation/6mmradius8AFsocketenvelopes passlimitedgeometricchecks.','Finiteobjectfixtureintersection removed byactualwindow,originalsplitfailure resolved byouterUbridge,allstandardnut/head/hostfinite seats retainedpositive.','Finiteobjectpose/currentworldnormal/gravitytangentialtraction pulledbackatactualmaterialedge;Root/Motorcuts independentlyreconstructed,invalidbranchesrejected.'],local_metrics=dict(actual_contact_face_X_mm=28,actual_contact_face_Z_range_mm=[-104,-91],actual_each_contact_face_area_mm2=26,actual_each_attachment_section_mm2=6,added_terminal_geometric_volume_mm3=guard['added_geometric_volume_mm3'],net_removed_fixture_geometric_volume_mm3=D['removed_fixture_volume_mm3'],rigid_shield_conservative_minimum_mm=min(q['conservative_minimum_X_clearance_mm'] for q in guard['support_bound']),fixture_object_common_before_mm3=fixture_before,fixture_object_common_after_mm3=fixture_after,Mount_contact_area_before_mm2=mount['original_area_mm2'],Mount_contact_area_after_mm2=mount['new_area_mm2'],Mount_contact_area_lost_mm2=lost,Mount_area_preservation_check='FAIL_UNCHANGED',finite_seat_pairs=faces['finite_seat_pairs'],Mount_installation_poses=install['pose_count'],tool_envelopes=install['tool_count'],canonical_rows=len(ar),canonical_accepted=0,positive_seed_n8_tension_N=[q['tension_N'] for q in sr[0]],positive_seed_n16_tension_N=[q['tension_N'] for q in sr[1]],positive_seed_n8_normal_N=[q['normal_N'] for q in sr[0]],positive_seed_n16_normal_N=[q['normal_N'] for q in sr[1]],conditional_numerical_branches=[sum(q['conditional_static_branch_accepted'] for q in rows) for rows in sr],mesh_pairs=audit['mesh_pairs'],original183_current_failures=45),accepted_physical_product_equilibria=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,SOFA_runs=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,system_gate_state=ref(G),failures=ref(O/'failures.json'),alternatives=ref(O/'alternatives.json'),official_golden_audit=ref(V/'primaryP1_release79/summary.json'),executions=executions,execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),all_owned_children_reaped=True,RUNNING_tasks=0,hardware_status='NOT_MEASURED',whole_system_release=False,next_task_id=NEXT,next_mechanism=nextmechanism,limitations=['windowgeometrycontrast holdsunchangedlocalFingerstates fixed;no newlysolved90bodyequilibrium andno inheritedfixturestiffness.','Hypotheticalthreeequallyspacedcontacts balance100g onlyconditionally;actual3Finger/objectfriction/gravity/pressure/drive/protectedpeak notcertified.','Wholebodyforce/momentalgebra andgeometryzero intersections are notglobalstoredenergy/mass/inertia/strength certificates.','All22and1percentmesh/.1percenttime/source-minimum/process/tolerance/host/final3Fingercriteria unchanged. NoStage3.']))
state=read(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_GUARD_WINDOW_WORKING_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,candidate_reference=cr,definition=cr,actual_part_references=D['part_references'],assembly=D['assembly'],BOM=D['BOM'],product_fixture_exports=D['exports'],selected_task_id=TASK,next_task_id=NEXT,system_gate_state=ref(G),latest_cycle=79,latest_cycle_summary=ref(summary),latest_evidence=[ref(AP),ref(IP),ref(A),ref(GP)],historical_previous_state=ref(O/'prior_PRIMARY_PRODUCT.json'),physical_model='Actual90STEP/BOM,72product/18fixture. IntegralTerminalguard plussinglebodywindowfixture/outerUbridge. Finiteobjectstaticbranches rejected. OldfixtureFEMnotcurrent.',load_BC='Fixedfiniteprism apothem28mm,z[-120,-20]mm,pairedactualguardedges,conditional100g/3verticaltraction,solvednormal/cable reactions. Root/Motor idealcuts only; actualfixturecompliance/host/preload notqualified.',current_physics_status='NOT_QUALIFIED',newly_qualified_system_gate_ids=[],whole_system_release=False,next_mechanism=nextmechanism)
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
release=read(B/'CANDIDATE_RELEASE_STATUS.json');release.update(status='ACTUAL_GUARD_WINDOW_ALL22_UNQUALIFIED',revision=D['revision'],candidate=cr,system_gate_state=ref(G),qualified_stage2_gate_count=0,gates=gates,latest_actual_product_validation=ref(summary),official_gate_audit=ref(V/'primaryP1_release79/summary.json'));put(B/'CANDIDATE_RELEASE_STATUS.json',release)
selected.update(status='DESIGN_ADVANCED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='ActualTerminalguard andwindowfixture implemented,nominalassembly/toolchecks pass;allphysicalcontact/seam/mesh/Mountarealoss failures retained.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2504,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),parent_candidate=cr,target_candidate=cr,target_revision=D['revision'],primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;actual90bodyoperatingequilibria0','DistalPET/Terminal BRep overlaps and seamJacobian/positivebranch/KKT/1percentmesh FAIL','WindowMountseat804.353066mm2lossFAIL,newouterUbridge/6mm2guardland/materialminimum/host/preload notqualified','Actualphysicalfriction/current/speed/duty/protectedpeak/time.1percent/globalenergy/final3Finger stillopen'])
assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(nt);queue['latest_cycle79_summary']=ref(summary);put(B/'INTEGRATED_TASKS.json',queue);put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='ONEcoherentP1,allfailurespreserved,NoStage3.'))
text=f'''# Same P1 actual contact guard and fixture window — cycle79, 2026-11-28

Actual starting HEAD `{HEAD}`. Selected `{TASK}`.
ONE primary is now **primaryP1_window79e**, same90parts: **72 product /18 fixture**,
separate from failed AO. Definition `{C}`. Stage2 working design; NOT released.
Original77a, failedguard79a/b and splitwindow79d are preserved. Official RevAA unchanged.
Cartridge, distal PET sliding,3-Finger and future jamming extension remain.

**Changed actual CAD:** Terminal Front gains integral twin2mm contact rails at
x28mm,z-104..-91mm,26mm² contact face each; actual connection section6mm² each.
New Terminal volume +{guard['added_geometric_volume_mm3']:.8f}mm³. Fixture gets a finite
triangular access window and a physical outer U bridge reconnecting its left Mount
seat. Net fixture volume change -{D['removed_fixture_volume_mm3']:.8f}mm³. Physical mass/inertia
remain null. Source-backed standard Motor/hub/Root nuts/bolts and88otherSTEP references
remain exact. Product and fixture assemblies/BOMs remain disjoint.

Fresh actual90body finalpairs, sampled side-insertion/order/RF tools/Tendon route,
whole product installation and {install['tool_count']} unchanged tool envelopes pass their
finite nominal scopes. No CCD, thread tightening, process or tolerance certificate.
Independent actualBRepbounds prove rigidTerminal/swivel shielding for ALL positive
0..90degree rotations, at least3mm conservative inward support separation. Actual
fixture/object common falls {fixture_before:.8f}->0mm³ in the controlled geometry contrast.
No states are fitted to cancel residuals or rigidly realigned.

**Failure retained:** firsttwo guard shapes hit Swivel fasteners; the first window
split into2valid solids. The new outer U restores ONE fixture solid and preserves
all8fastener seats plus externalplate seat area. Mount/fixture seat remains positive,
but falls {mount['original_area_mm2']:.9f}->{mount['new_area_mm2']:.9f}mm², loss{lost:.9f}mm².
The unchanged area-preservation check is FAIL. This is not a strength or stiffness
PASS; old fixtureFEM is historical and cannot validate the new bridge/window.
All23nominal finite seatpairs remain positive; pressure/preload/prying unknown.

Finite fixed object normal/gap and100g/3vertical gravity traction replace the old
world-X-as-rotating-normal assumption. Rotated flat pads contact at actual material
edges. Both normal endpoint inequalities and gravity virtual work are retained.
Original guard continuation produced huge/negative tensions and wrong bend branches;
all are rejected and preserved. One bounded independent positive-parent seed contrast
produces numerical local branches {sum(q['conditional_static_branch_accepted'] for q in sr[0])}/4 n8 and
{sum(q['conditional_static_branch_accepted'] for q in sr[1])}/4 n16, but canonical actual
BRep/seam/force/mesh audit accepts **0/8**. PET/Terminal and PET/Rail overlaps remain.
One10degree mesh pair is below1% numerically but is ineligible; other3pairs fail.
The window audit holds these local states fixed as a geometry contrast; it is NOT
new90body equilibrium or a transfer of old fixture stiffness. Symmetric3-contact
100g balance is hypothetical; actual3-Finger physical operating equilibria0.
Old45/183current failures retained; drive duty/current/protectedpeak remain unknown.

All execution/source failures are retained, including initial syntax/import/helper
errors, invalid sector BRep construction, KKT, friction/negativebend and unchanged
golden release rejection. Canonical audit records invalid BRep as rejection, not
zero geometry. Archived input prose saying guard topz-90 is stale: actual definition
and numerical offset/half-length use z-91, confirmed by26mm² actual faces. Final
source text corrected; archived producers/results remain exact.

**New system gates qualified0; all22 UNQUALIFIED:** {', '.join(ids)}.
No source-minimum/guard-root/window-bridge/host/contact/preload strength,1%mesh,
.1%time,global stored-energy,physical mass/inertia,protectedpeak or final3Finger
release. Hardware NOT_MEASURED. **No Stage3.**

Executed{len(executions)} bounded4GiB/420s analysis children; sum{sum(q['elapsed_s'] for q in executions):.6f}s.
Timeouts{sum(q['timeout'] for q in executions)};STOP events{sum(q['STOP'] for q in executions)}.
All children reaped; RUNNING tasks0. Exactcommands/exits/logs/results: `{summary}`.
Source pins match; manager/security/save/guard/gate/criteria/SDK unchanged. No Git
add/commit/push/history rewrite/deletion, subagents/recursive workers, hardware,
purchase,credentials or provider selection. Workspace/childGit boundaries retained.

Concrete NEXT `{NEXT}`: {nextmechanism}

Exact-byte request `runtime/goal_authorized_20261127_7/save_request79.json` is for
Supervisor verification/save only. Original states archived in `{O}`.

---

'''
(B/'CHECKPOINT.md').write_text(text+(O/'prior_CHECKPOINT.md').read_text())
for p in commons:p.write_text(f'# Cycle79 same P1 contact guard/window — all22 unqualified\n\nPrimary `primaryP1_window79e`,90actualparts(72product/18fixture). TerminalFront andfixtureCADchanged;88original77aSTEP exact. Freshnominalassembly/installation/tools pass,fixture/objectintersection removed. Mountseat6370.486822->5566.133756mm2loss remainsFAIL;newfixturestiffness/6mm2guardlands unqualified. All8actualcontactstates rejected by PET/Terminal/seam/KKT/mesh;physicalequilibria0. HardwareNOT_MEASURED;NoStage3. Canonical `{summary}`. Next `{NEXT}`:sameproductdistalPETopen-sliding-guide/retention geometry,thenvalidphysicalcuts/guard/fixturecompliance;criteriaunchanged. See `product_prototype/stage12_integrated/CHECKPOINT.md` and`NEXT_TASK.json`.\n\n---\n\n'+p.read_text())
print(json.dumps(dict(status='CYCLE79_ACTUAL_CAD_RECORDED_ALL22_UNQUALIFIED',summary=ref(summary),candidate=cr,executions=len(executions),next=NEXT)))
