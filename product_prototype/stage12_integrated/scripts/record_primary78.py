"""Record actual same-P1 finite-pad drive validation without promoting failures."""
import json,pathlib,hashlib,subprocess,shutil
B=pathlib.Path('product_prototype/stage12_integrated');V=B/'validation/integrated';O=V/'primary_cycle78_record';R=B/'runtime/goal_authorized_20261127_7'
HEAD='f6c0fd2da3005366a358463fbe57cada65f600e0';TASK='goal_primary_standard77a_fullstroke_contact_drive78';NEXT='goal_primary_standard77a_finitepad_object_contact79'
def read(p):return json.loads(p.read_text())
def put(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def ref(p):return dict(path=str(p),SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(B/'runtime/STOP').exists() and not(R/'STOP').exists()
pins=read(R/'ledger.json')['source_pins'];assert all(ref(pathlib.Path(p))['SHA256']==h for p,h in pins.items())
O.mkdir();C=B/'cad/exports/primaryP1_standard77a/definition.json';cr=ref(C);D=read(C)
assert len(D['part_references'])==90 and all(ref(pathlib.Path(q['path']))==q for q in D['part_references'].values())
changed_state=['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','CANDIDATE_RELEASE_STATUS.json']
for name in changed_state:shutil.copyfile(B/name,O/('prior_'+name))
commons=[pathlib.Path(p) for p in ['product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md','reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md']]
for p in commons:shutil.copyfile(p,O/('prior_common_'+p.name))
AP=V/'primaryP1_faceaudit78_816/summary.json';A=read(AP);audits=read(pathlib.Path(A['audits']['path']))
assert A['rows']==14
F=V/'primaryP1_contactface78d/summary.json';face=read(F)['selected_face'];N8=V/'primaryP1_facecontact78_n8/summary.json';N16=V/'primaryP1_facecontact78_n16/summary.json';rows8=read(V/'primaryP1_facecontact78_n8/cases.json');rows16=read(V/'primaryP1_facecontact78_n16/cases.json')
executions=[dict(reference=ref(p),**read(p)) for p in sorted(V.glob('primary78_*_execution/execution.json'))]
assert all(q['reaped'] for q in executions)
old=read(B/'models/primary_system_gate_state77_standard.json');ids=[q['id'] for q in old['gates']];assert len(ids)==22
nextmechanism='Continue same90part primaryP1_standard77a and actualpaired x40Terminalpads (each10mm2,y±4.5,z-91.5mm). Replace legacyworldX/virtualbottom load with explicitfiniteobjectpose/gap/currentnormal/tangentialgravity balance and unilateral physicaltractions pulled back atactualfaces. FinitepadworldX mu.4cone fails20..60deg; do not use these asnormal100g designloads. ExactPET/Terminal BRep intersections and seamJacobianFAILs must reject states; no clearancefitting or materialchange tohide them. Compare actualobjectcontact Root/Motor sixwrenchcuts before compliantstandardRoot/Mount/fixture/prying and independentdrive/duty/protectedpeak. Retain old45/183currentFAILs, newmeshFAILs,1percentmesh/.1percenttime/globalenergy/materialminimum/host/tolerance/final3Finger;NoStage3.'
put(O/'alternatives.json',dict(status='PRODUCT_ALTERNATIVES_REVIEW_NOT_EXTERNAL_BLOCK',A=dict(mechanism='Keep originalvirtualbottomworldX port',decision='REJECTasactualcontactload',evidence=ref(V/'primaryP1_contactaudit78b_816/summary.json'),blocker='Portnotfiniteexteriorcontactpatch;newBRep/KKT/seam/meshFAILs. Mixedjournalconventionspreserved,correctedindependentauditonly.'),B=dict(mechanism='Actualtwofinitepadtraction plusfiniteobjectpose/currentnormal/gap',decision='NEXTonSAMEP1',evidence=ref(AP),blocker='CurrentworldXtractionneedsmu>.4 at20..60deg;actualnormal/verticalfriction/objectequilibriumunsolved.'),C=dict(mechanism='Redesignpadnormaloraddselfaligningcontactshoe',decision='DEFERuntilBdeterminesrequiredorientation/load/stroke',blocker='Wouldrequireactualnewsolids/mates/assembly/retentionandmass;do notfitCADtounverifiedsinglemeshstates.'),externally_blocked=False,source_minimum_and_hardware='NOT_MEASURED;nosupplierpurchaseornewprovider'))
put(O/'failures.json',dict(status='ALL_FAILURES_PRESERVED',executions=[q for q in executions if q['exit_code']!=0],original_mixed_sign_journal=ref(V/'primaryP1_contactdrive78c_n8/cases.json'),correction='OriginalRootsupport-on-Finger andwire-on-Motorcannotbesummed. Newauditsreconstructbothsupport-on-bodycutsindependentlyfromphysicalsourcepoints. Originaljournalandfirstauditunchanged;firstauditomittedseamJacobiangate,notcanonical.',actual_finite_face_selection_failures='Initialx40centralfaceassumptionfailed;actualBRepinventoryhasTWOoffset10mm2pads. FirstmissingOCP/skfemimportsandbothselectionassertionsretained.',physical_failures=dict(finitepad_mu04_cone_failures_n8=sum(not q['mu04_contact_cone_pass'] for q in rows8),finitepad_mu04_cone_failures_n16=sum(not q['mu04_contact_cone_pass'] for q in rows16),geometry_and_numerical_audit_rejections=A['rejected_local_rows'],mesh_all_metric_pass_count=sum(q['all_below_1percent'] for q in A['mesh_pairs']),mesh_pairs=len(A['mesh_pairs'])),no_old_evidence_overwritten=True))
gates=[]
for q in old['gates']:
 row=dict(q);row['status']='UNQUALIFIED';row['evidence']=q.get('evidence',[])+[ref(AP)];row['reason']=q['reason']+' Cycle78actualfinitepadtractioncontrastdoesnotqualifyactualobjectnormal/friction/gravityequilibrium orphysicalRootMountMotorclosure;newKKT/BRep/seam/mesh/contactconeFAILspreserved.';gates.append(row)
G=B/'models/primary_system_gate_state78_contact.json';put(G,dict(status='ALL22_UNQUALIFIED_ACTUAL_FINITEPAD_DRIVE_CONTRAST',candidate=cr,predecessor=ref(B/'models/primary_system_gate_state77_standard.json'),criteria_unchanged=True,criteria=old['criteria'],newly_qualified_system_gates=[],gates=gates))
summary=O/'summary.json'
put(summary,dict(status='ACTUAL_P1_FINITE_FACE_DRIVE_VALIDATION_ADVANCED_NOT_RELEASE',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,start_HEAD=HEAD,candidate_reference=cr,primary_parts=90,product_parts=72,test_fixture_parts=18,actual_changed_CAD=[],CAD_change_count=0,actual_CAD='Sameexact90STEP/BOM/assembliesretained;nonewsolidorDESIGN_CHANGEcreditclaimed.',actual_product_results=[ref(N8),ref(N16),ref(AP),ref(F)],contrast_results=[ref(V/'primaryP1_contactdrive78b_n8/summary.json'),ref(V/'primaryP1_contactdrive78c_n8/summary.json'),ref(V/'primaryP1_contactdrive78c_n16/summary.json'),ref(V/'primaryP1_contactaudit78_n8/summary.json'),ref(V/'primaryP1_contactaudit78b_816/summary.json')],producer=ref(pathlib.Path(__file__)),failures=ref(O/'failures.json'),alternatives=ref(O/'alternatives.json'),system_gate_state=ref(G),solved_local_mechanisms=['ActualfiniteTerminalBRepinventoryreplacesvirtualbottomloadportwithtwo10mm2materialfaces;resultantthroughactualarea-centroidx40,y0,z-91.5.','Prescribed24.0671209057mmcablemotionwithfiniteRail/PETelastic/contactconstraintssolvesdeformationandtensioninstead ofassumingcurvature.','Analyticforcemappingcheckedwithindependentcomplexstepenergy/portJacobian,originalunilateralcontactderivativechecks,actualdeformedPET/Rail/TerminalBRepcommon,explicitcurrentnormal/frictioncone.','BothRootandMotorsupport-on-bodycutwrenchesreconstructedfromsourcepositions/forces,notfittedresidualcancellation;negativecontrolsdropnormalortendonload.'],local_metrics=dict(command_degrees=[q['command_angle_deg'] for q in rows8],stroke_mm=rows8[-1]['stroke_mm'],normal_branch_worldX_N=rows8[0]['normal_N'],actual_pad_area_mm2=face['area_mm2'],actual_pad_centroid_mm=face['centroid_mm'],n8_tension_N=[q['tension_N'] for q in rows8],n16_tension_N=[q['tension_N'] for q in rows16],n8_conditional_numerical_equilibria=read(N8)['conditional_reduced_equilibria'],n16_conditional_numerical_equilibria=read(N16)['conditional_reduced_equilibria'],n8_mu04_cone_failures=sum(not q['mu04_contact_cone_pass'] for q in rows8),n16_mu04_cone_failures=sum(not q['mu04_contact_cone_pass'] for q in rows16),canonical_local_audit_acceptances=A['accepted_local_rows'],canonical_local_audit_rejections=A['rejected_local_rows'],mesh_pairs=A['mesh_pairs'],original_183_current_failures=45),accepted_physical_product_equilibria=0,SOFA_runs=0,physical_mass_kg=None,physical_inertia_kg_m2=None,global_energy_qualified=False,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,official_golden_audit=ref(V/'primaryP1_release78/summary.json'),executions=executions,execution_count=len(executions),analysis_child_seconds=sum(q['elapsed_s'] for q in executions),all_owned_children_reaped=True,RUNNING_tasks=0,hardware_status='NOT_MEASURED',whole_system_release=False,next_task_id=NEXT,next_mechanism=nextmechanism,limitations=['WorldXtractiononactualfinitepadsisadeclareddeadloadcontrast,NOT actualcontactnormaldemand orreal100ggrasp. Contactareacannotbeassumeduniformpressure.','RigidTerminal/idealRootMotorcutsandtypicalmoduliremainconditional;actual90bodycompliantsupport/pretension/source-minimum/strength/protection/dutynotcertified.','Alloriginal22gatesandmesh1percent/time.1percent/globalstoredenergy/material/tolerance/final3Fingerremain. NoStage3.']))
state=read(B/'PRIMARY_PRODUCT.json');state.update(status='PRIMARY_P1_FINITEPAD_DRIVE_CONTRAST_ALL22_UNQUALIFIED',latest_cycle78_result=ref(summary),system_gate_state=ref(G),next_mechanism=nextmechanism,current_physics_status='NOT_QUALIFIED',whole_system_release=False,newly_qualified_system_gate_ids=[])
put(B/'PRIMARY_PRODUCT.json',state);put(B/'CURRENT_CANDIDATE.json',dict(state,primary_state=ref(B/'PRIMARY_PRODUCT.json')))
release=read(B/'CANDIDATE_RELEASE_STATUS.json');release.update(system_gate_state=ref(G),gates=gates,qualified_stage2_gate_count=0,latest_actual_product_validation=ref(summary),official_gate_audit=ref(V/'primaryP1_release78/summary.json'));put(B/'CANDIDATE_RELEASE_STATUS.json',release)
queue=read(B/'INTEGRATED_TASKS.json');selected=next(t for t in queue['tasks'] if t['id']==TASK);selected.update(status='VALIDATION_ADVANCED_UNQUALIFIED',result=ref(summary),last_run_utc='2026-11-28',consecutive_runs=1,next=NEXT,reason='Newactualfinitepadloadmechanismvalidatedconditionally;physicalcone/BRep/seam/KKT/meshFAILs preserved.')
nt=dict(selected);nt.update(id=NEXT,status='READY',priority=-2503,hypothesis=nextmechanism,concrete_first_step=nextmechanism,result=None,reason=None,next=None,last_run_utc=None,consecutive_runs=0,parent_result=ref(summary),primary_state=ref(B/'PRIMARY_PRODUCT.json'),known_blockers=['All22UNQUALIFIED;physicalproductequilibria0','ActualfinitepadworldXmu.4conefails20..60deg;objectgap/normal/verticalfriction/gravityclosureunknown','ActualBRep/seamKKT/meshFAILspreserved;noeligiblefullstrokephysicaldesignload','ExistingRootpreload/constitutive/supportbound,duty/protectedpeakandsource-minimumunqualified'])
assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(nt);assert not any(t.get('status')=='RUNNING' for t in queue['tasks']);queue.update(latest_cycle78_summary=ref(summary));put(B/'INTEGRATED_TASKS.json',queue)
put(B/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=nt,running_task_records=[],resume_command=nextmechanism,warning='OnecoherentP1standard77a,alloriginalfailurespreserved,NoStage3.'))
text=f'''# Same P1: actual finite Terminal pads and contact-drive validation — cycle78, 2026-11-28

Starting Git HEAD `{HEAD}` matches the authorization. Selected task `{TASK}`.
ONE primary remains **primaryP1_standard77a**, 90 parts: 72 product and 18 fixture,
separate from failed AO. Exact definition: `{C}`. **Changed CAD this cycle: none.**
Category is ACTUAL_PRODUCT_VALIDATION; no new-solid or DESIGN_CHANGE credit.
All 90 STEP references, assemblies, BOM, class8 Root nuts and U-Mount are retained.
The 3-Finger, replaceable cartridge, distal PET sliding and future jamming interfaces
remain. Official RevAA is unchanged. Prior states are archived exactly in `{O}`.

Implemented a new physical load mapping on the actual product. STEP face inspection
found two exterior Terminal pads at x=40 mm, y=±4.5 mm, z=-91.5 mm, each 10 mm².
The initial assumption of one central x40 face failed and is preserved. Their combined
area-centroid replaces the virtual terminal-bottom load port. Uniform world-X traction
on the two finite faces has this exact resultant for the rigid Terminal reduction;
it is not an actual pressure distribution or an object-contact certificate.

The reused separate 77 mm Rail / 86.2 mm PET finite-arc model now solves deformation
and tension under prescribed cable displacement through the full 24.0671209057 mm
stroke. It does not prescribe Finger curvature. At commands 0,10,...,60 degrees,
n8 tensions are {[round(q['tension_N'],9) for q in rows8]} N; n16 tensions are
{[round(q['tension_N'],9) for q in rows16]} N. Numerical force criterion stays 1e-8 N:
n8 has {read(N8)['conditional_reduced_equilibria']}/7 conditional reduced equilibria;
n16 has {read(N16)['conditional_reduced_equilibria']}/7. These are not physical
90-body operating equilibria. Original 45/183 current-screen failures are retained.

World-X force 0.8172208333 N is explicitly the legacy 100g/3/.4 contrast, NOT a new
normal-force demand or vertical holding balance. As the pads rotate, compression is
N*cos(theta), tangent magnitude N*abs(sin(theta)). The assumed mu=.4 cone fails
{sum(not q['mu04_contact_cone_pass'] for q in rows8)}/7 n8 and
{sum(not q['mu04_contact_cone_pass'] for q in rows16)}/7 n16 cases, at commands20..60.
Exit0 of the n8 numerical producer does not make those physical branches valid.
Actual object pose, gap, current normal, friction/gravity equilibrium, duty and
protected peak are not solved.

Canonical independent audit `{AP}` rejects **{A['rejected_local_rows']}/14** local
states and accepts {A['accepted_local_rows']}/14. It checks complex-step energy and
port derivatives, original contact Jacobians, actual deformed PET/Rail/Terminal BRep
intersections, and both support-on-body cut wrenches reconstructed from source points.
All 7 n8/n16 pairs fail at least one unchanged 1% metric; invalid states cannot certify
convergence. Raw contact-point displacement is compared without fitted alignment.
Normal-load and tendon-load removal are explicit numerical negative controls.
The independent whole-body source-force/moment balances are finite and near roundoff;
this algebraic balance is not physical compliant contact or global energy closure.

Failures are immutable: missing OCP/skfem imports; central-face selection assertions;
KKT, seam derivative, actual BRep and mesh failures; mu=.4 traction-cone failures;
and the unchanged golden release rejection. The original virtual-bottom producer
mixed Root support-on-Finger with wire-on-Motor signs in one loop diagnostic, and
the first audit omitted a seam-Jacobian acceptance check. Original outputs are kept.
Separate canonical audits correct the conventions and include all rejection checks;
no force is fitted to cancel a residual and no failed state is relabelled PASS.
The virtual-bottom0-degree PET/Terminal overlap0.1079839189 mm³ is preserved too.

New system gates qualified: **0**. All22 remain UNQUALIFIED:
{', '.join(ids)}.
Actual physical product equilibria0; physical mass/inertia null; hardware NOT_MEASURED.
Root preload/prying/constitutive upper bounds, Mount/fixture mesh failures, external
host, material minima, process/tolerance, 1% mesh, .1% time, global stored energy,
protected peak and final same-revision3-Finger release remain open. **No Stage3.**

Executed {len(executions)} bounded4GiB/420s analysis children, total
{sum(q['elapsed_s'] for q in executions):.6f}s. Exit codes in execution-directory order:
{[q['exit_code'] for q in executions]}. Timeouts {sum(q['timeout'] for q in executions)};
STOP events {sum(q['STOP'] for q in executions)}. All children reaped; RUNNING tasks0.
Exact commands, logs, outputs and failures: `{summary}`. Source pins match.
Manager/security/save/guard/gate/criteria/SDK remain unchanged. No Git add/commit/push,
history rewrite/deletion, subagents/recursive workers, purchase/hardware/credentials
or provider selection. Workspace and child Git boundaries remain intact.

Concrete NEXT `{NEXT}`: {nextmechanism}

Save request: `runtime/goal_authorized_20261127_7/save_request78.json`.
Supervisor alone verifies and saves exact bytes. This cycle advances actual product
validation and preserves rejected loads; it does not release the product.

---

'''
(B/'CHECKPOINT.md').write_text(text+(O/'prior_CHECKPOINT.md').read_text())
for p in commons:p.write_text(f'# Cycle78 same P1 finite-pad drive validation — all22 unqualified\n\nActual90partprimaryP1_standard77a retained;noCADchange. Newactualtwo10mm2TerminalpadloadmappingandfullstrokefiniteFingerdrivecontrast;mu.4contactcone/BRep/seam/KKT/meshFAILspreserved. Noactualphysicalproductequilibrium;NoStage3. Canonical `{summary}`. Next `{NEXT}`:explicitfiniteobjectcontactnormal/gap/friction/gravityontheactualpads,thenvalidRoot/Motorcutsandcompliantstandardjoint/drive/protection. See `product_prototype/stage12_integrated/CHECKPOINT.md` and`NEXT_TASK.json`.\n\n---\n\n'+p.read_text())
print(json.dumps(dict(status='CYCLE78_RECORDED_ALL22_UNQUALIFIED',summary=ref(summary),executions=len(executions),next=NEXT)))
