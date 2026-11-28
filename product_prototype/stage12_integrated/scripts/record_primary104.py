"""Actual cycle104 receipt and one coherent P1 continuation. No Git writes."""
import json,shutil,subprocess,hashlib,copy
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_carrier_potential104 import CP,TASK
rt=ROOT/'runtime/goal_authorized_20261127_7';manager=rt/'checkpoint_before104.json';baseline=json.loads(manager.read_text());HEAD='fcda105a751b6a20e4106d714c90794edb77d5c1';assert baseline['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists();assert all(sha(REPO/p)==h for p,h in json.loads((rt/'ledger.json').read_text())['source_pins'].items());assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
b=ROOT/'validation/integrated';out=b/'primary_cycle104_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
for path in [ROOT/x for x in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']]+[REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md']:
 dest=out/('prior_'+str(path.relative_to(REPO)).replace('/','__'));shutil.copyfile(path,dest);raw=subprocess.check_output(['git','show',HEAD+':'+str(path.relative_to(REPO))]);assert hashlib.sha256(raw).hexdigest()==sha(dest);prior[str(path.relative_to(REPO))]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=HEAD,original_manager_checkpoint=ref(manager),prior_files=prior,all_prior_copies_match_starting_Git=True,preexisting_names_preserved=all((REPO/p).is_file() for p in baseline['preexisting_untracked']),scope='Manager original names baseline only; no invented historical file hashes. Existing user files untouched.'))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];assert task['id']==TASK
D=json.loads(CP.read_text());candidate=ref(CP);assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];assert len(gates)==22
tags=['primaryP1_outletlocal104a','primaryP1_outletlocal104b','primaryP1_outletlocal104c','primaryP1_outletlocal104d','primaryP1_carrierpotential104a','primaryP1_carrierpotential104b','primaryP1_carrierrod104a','primaryP1_carriercad104a','primaryP1_carrierframe104_h1c25','primaryP1_carrierframe104_h05c25','primaryP1_carrierrodaudit104a','primaryP1_carrierloadchain104a','primaryP1_carrierframeaudit104a'];results={tag:json.loads((b/tag/'summary.json').read_text()) for tag in tags};refs=[ref(b/tag/'summary.json') for tag in tags];expaths=[b/f'primary104_exec{i:02}/execution.json' for i in range(1,14)];execs=[json.loads(p.read_text()) for p in expaths];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs);assert [e['exit_code'] for e in execs]==[2,0,0,1,0,0,0,0,0,0,0,0,0]
rod=results['primaryP1_carrierrod104a'];cad=results['primaryP1_carriercad104a'];audit=results['primaryP1_carrierrodaudit104a'];frame=results['primaryP1_carrierframeaudit104a'];drive=results['primaryP1_carrierloadchain104a'];local=results['primaryP1_outletlocal104d'];loaded=[ref(p) for tag in tags for p in sorted((b/tag).iterdir()) if p.suffix in ['.step','.stl']];assert all(rod['checks'].values()) and all(cad['checks'].values()) and all(audit['checks'].values()) and all(frame['checks'].values());assert not frame['mesh_pairs'][0]['original_onepercent_pass'] and not frame['finite_deformed_wrench_pass']
NEXT='goal_primary_endfloat103a_objective_frame_contact_feedback_and_finished_terminal_bounds105'
mechanism='Continue ONE102part P1 endfloat103a (84product/18fixture), unchanged manufactured solids, four103custom endfaces, unmachined standard axle/nut, Motor-to-Ground and cartridge/distalPETslide/3Finger/jamming extension. Use fresh coupled40 planarrod+14DOFcarrier KKT and actual6wrench Front/Back fields as the start, not old centered cable-only load. FIRST identify finite-deformed force/moment pullback error on actual Front/Back contact/bolt/capturedRail ports: h1/h.5 finitewrench .00141362/.00196176Nmm FAIL1e-8, and energy25.2986percent/displacement22.8603percent mesh FAIL1percent with c.25 held. Reuse existing objective geometry/contact/elasticity models to update actual deformed port positions and iterate physical counterbody/rod/Frame feedback; preserve force/work consistency, all unilateral rows, physical support distribution and failure fields. Do not repair residuals with invented loads or call linear localwork globalenergy. Then independently certify actual taperedPET/Guard contacts and finiteYshaft contact, separate shaftpressure/axialstack modes from minimax necessaryload allocation. Finished cable/nipple .5mm nominal zero-throat clearance and .009645rad misalignment still lack source-owned delivereddiameter/strainfreeclamp/EI/hysteresis/linear mass bounds; local scalar wedge below1e-8 and new40 BRep clearance do not establish admissible cablebend or reclassify103wireFAIL. Old30released/50active remain historical, not104fullstroke. RetainedRoot/Motorhost/Mountpreload/compliance, protectedpeak/duty/sourceallowables, bodymesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 remain. NoStage3.'
failures=[
 'exec01 exit2 preserved: independent section integration missed a narrow positive-v sliver; repaired by analytic nonzero integration limits and stable difference-of-squares integrand, not changed geometry or physical tolerance. Original producer/result/log retained.',
 'exec04 exit1 preserved: actual potential/state/summary completed, then final print attempted numpy bool JSON. Print serialization repaired in newexec05/result104b; original execution remains failure.',
 'Local exact straightlead/defaultBRep world/local/ideal ~2.33663/2.33720/2.33702e-9mm3, two independent integral orders2.33670464642/2.33670464733e-9mm3. Savedwholewire and reversedlead give1.93488/2.02839e-9mm3: Boolean/STEP/seam sensitivity quantified, NOT original1032.88e-8FAIL reclassified. Positive geometric wedge and sourcebendlaw gap remain.',
 'Fresh coupled40 wholeassembly discrete BRep clears468queries at original1e-8mm3. Conditional rigidcarrier/PETRailenvelopes/object/fullwire only, not continuousstroke, delivered tolerances, finishedcable equilibrium or elasticFrame-deformed assembly.',
 'Actual6wrench positive borepressure is a necessary representation, not actual unilateralshaftpressure or a capacity upperbound. FullFrontBack local/reference force and work checks pass, but finite-deformed wrench FAIL .00141361977/.00196175785Nmm vs1e-8; no force correction added.',
 'Bodymesh1->.5mm with same.25contact size FAILS original1percent: energy25.2985517percent, maximumdisplacement22.8603241percent, rightbolt1.80747612percent. Leftbolt.832134percent alone is not convergence. No independent time/history/globalenergy PASS.',
 'Planarrod+14DOFcarrier coupled, then one-way spatialcarrier6wrench->wholeFrame. ElasticFramecounterbody/rod iteration, full3Drod, separateaxialstack/shaftcontact and Frameown/cablegravity remain unresolved. Conditional densities/typicalmaterials/equal100g3way/mu.4/idealRoot/rigidTerminal are not physicalcertification.',
 'RootM3 maximum axial forces remain unbounded with unknown retainedpreload. Installedsourceallowables, protectedpeak/duty, wholephysicalmass/inertia, Stage1 and final3Finger release remain unqualified.'
]
updates={g:dict(status='UNQUALIFIED',newly_satisfied=False,evidence=[ref(out/'prior_state_receipt.json')],remaining='Original same-revision physical/source/material/load/assembly/capacity criterion remains; no transfer of bounded local validation to system release.') for g in gates}
def update(names,evidence,reason):
 for g in names:updates[g].update(evidence=[ref(b/t/'summary.json') for t in evidence],remaining=reason)
update(['cad_model_match','changed_stage1_revalidation','housing_shoulder_retention','terminal_retention'],['primaryP1_carriercad104a','primaryP1_outletlocal104d'],'New40spatialcarrier/planarrod discretewholeassembly468queries clear at unchanged1e-8; newloadedsolids exported. Manufacturing solids unchanged103a. Continuousstroke, deliveredterminal/cable/tolerance, axialretention and fullStage1/final3Finger unqualified; old103wireFAIL retained.')
update(['bearing_ratings_reactions','shaft_strength','idler_load_drag','coupling_capacity'],['primaryP1_carrierrod104a','primaryP1_carrierframe104_h1c25','primaryP1_carrierframe104_h05c25'],'14DOFcarrierKKT and actual spatial6wrench transmitted to actualFront bore with positive pressure. Endpointsmalltilt/onecommonaxialmode and minimaxpressure are contrasts, not actualshaftpressure/strength/friction/sourcebearingrating.')
update(['finger_structure','numerical_convergence','static_dynamic_consistency','qualified_worst_case'],['primaryP1_carrierrodaudit104a','primaryP1_carrierframeaudit104a'],'Independentplanarrod force1.72411e-13N. WholeFrame localchecks pass but finite-deformedwrench and1percentbodymesh FAIL. One-wayfeedback only; no full3Dforceclosure, fullstroke/dynamics/history/time.1percent/globalenergy certificate.')
update(['tendon_force_stroke','tendon_stiffness_strength'],['primaryP1_carrierrod104a','primaryP1_outletlocal104d'],'Fresh40T2.54390533846N/N1.48824103726N conditionally solves rod/carrier/cablelength. NominalwireR.25/throatR.25, finitebend/clamp/delivereddiameter/EI/hysteresis/linear mass unknown; no fullstroke or physicalstiffness/strength.')
update(['continuous_load_path','root_palm_strength','pin_drum_strength','motor_alignment_reactions','motor_running_torque_speed','overload_protection'],['primaryP1_carrierloadchain104a'],'Freshspatialcarrier gravity+actualcable+rod loads propagate necessaryRoot/drive/Mount/fixture cuts. Torque.02861893506Nm; typicalcurrent/speed not installedduty/protectedpeak. Rootconnectorforces unbounded; contact/preload/allowables/capacity remain null.')
update(['physical_mass_inertia'],['primaryP1_carrierpotential104b','primaryP1_carrierrod104a'],'ActualSTEP conditionalmass/centroid reused and gravity+carrier firstYmoments included. Deliveredwholemass/COM/inertia, cable and wholeFrame gravity remain unqualified.')
update(['stage3_handoff'],['primaryP1_carrierframeaudit104a','primaryP1_carriercad104a'],'All22systemgates unqualified. New40conditionalnumerical/geometry evidence does not authorizeStage3/hardware. Finalsame-revision3Finger still required.')
dump(out/'system_gate_updates.json',updates);gatefile=ROOT/'models/primary_system_gate_state104_carrier.json';dump(gatefile,dict(status='ACTUAL_P1_COUPLED_CARRIER_FRAME104_ALL22_UNQUALIFIED',candidate=candidate,predecessor=ref(ROOT/'models/primary_system_gate_state103_endfloat.json'),criteria=ref(ROOT.parent/'stage2_load_transfer/models/analytical/criteria.json'),criteria_unchanged=True,newly_qualified_system_gates=[],gates=[dict(id=g,status='UNQUALIFIED',reason=updates[g]['remaining'],evidence=updates[g]['evidence']) for g in gates],whole_system_release=False))
summary=dict(status='ACTUAL_P1_COUPLED_SPATIAL_CARRIER_PLANAR_ROD_REAL_FRAME_LOAD_AND_ASSEMBLY_VALIDATION_SYSTEM_UNQUALIFIED',category='ACTUAL_PRODUCT_VALIDATION',task_id=TASK,candidate_reference=candidate,producer=ref(out/'producer.py'),starting_HEAD=HEAD,parts=102,product_parts=84,test_fixture_parts=18,nominal_manufacturing_CAD_changed=[],actual_loaded_CAD=loaded,actual_results=refs,execution_records=[ref(p) for p in expaths],owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,owned_children_remaining=0,running_tasks=0,failed_child_exit_codes=[e['exit_code'] for e in execs if e['exit_code']!=0],timeouts=0,STOP=False,coupled_rod_force_N=rod['force_N'],independent_rod_force_N=audit['independent_force_N'],tendon_N=rod['tendon_N'],normal_N=rod['normal_N'],carrier_KKT_residual_Nmm=rod['carrier_residual_Nmm'],common_axial_translation_mm=rod['common_axial_translation_mm'],lateral_cable_force_N=rod['lateral_cable_force_N'],whole_discrete_BRep_queries=cad['exact_queries'],whole_discrete_BRep_hits=cad['intersections'],Frame_mesh_pair=frame['mesh_pairs'][0],finite_deformed_Frame_wrench_errors_N_Nmm=frame['finite_deformed_wrench_errors_N_Nmm'],drive=drive['drive'],Root_applied_N_Nmm=drive['Root_applied_N_Nmm'],failures=failures,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,gate_updates=ref(out/'system_gate_updates.json'),system_gate_state=ref(gatefile),next_task_id=NEXT,next_mechanism=mechanism,whole_system_release=False,accepted_complete_product_equilibria=0,hardware_status='HARDWARE_NOT_MEASURED',Stage3_authorized=False,local_save='PENDING_SUPERVISOR_EXACT_BYTES_NO_WORKER_GIT_WRITES')
dump(out/'summary.json',summary);sref=ref(out/'summary.json')
state.update(status='ACTUAL_P1_COUPLED_SPATIAL_CARRIER_PLANAR_ROD_FRONTBACK_FRAME_VALIDATED_WITH_MESH_FINITE_WRENCH_FAILURES_ALL22_UNQUALIFIED',selected_task_id=TASK,next_task_id=NEXT,next_mechanism=mechanism,current_physics_status='Fresh coupled40spatialcarrierKKT+planarrod, actualwholeassembly/wholewire clears468queries. Full6wrench to actualFrontBack at h1/h.5 independently audited. Bodymesh and finite-deformedwrench FAIL; no full3DFrame/rodfeedback or systemPASS.',load_BC='104conditional density-owned partialselfgravity plus14DOFcarrier/planarrod contact, followed by actual6wrench one-wayFramecontactelasticity. Equal100g3way/mu.4/typicalmaterials/idealRoot/rigidTerminal; Frameown/cablegravity, installedpreload/sourceprotectedpeak and fullspatialcoupling unresolved.',CAD_this_cycle='Nominal manufacturingCAD unchanged. New solvedloadedcarrier/Terminal/wholewire/object and localoutlet solids; actualreference remains103a.',current_cycle_actual_CAD_changed_files=[],current_cycle_loaded_CAD=loaded,current_loaded_CAD=loaded,current_evidence=refs,current_geometry_contract=ref(b/'primaryP1_carriercad104a/summary.json'),system_gate_state=ref(gatefile),current_cycle_gate_updates=ref(out/'system_gate_updates.json'),latest_cycle104=sref,newly_qualified_system_gate_ids=[],accepted_physical_product_equilibria=0,whole_system_release=False,integrated_release_adopted=False)
dump(ROOT/'PRIMARY_PRODUCT.json',state);dump(ROOT/'CURRENT_CANDIDATE.json',state)
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=next(q for q in queue['tasks'] if q['id']==TASK);selected.update(status='ACTUAL_PRODUCT_VALIDATION_COMPLETED_UNQUALIFIED',result=sref,execution_summary=dict(analysis_children=13,reaped=True,nonzero_exit_codes=[2,1],whole_system_release=False),remaining_system_gate_ids=gates)
newtask=copy.deepcopy(task);newtask.update(id=NEXT,status='READY',priority=-3005,hypothesis=mechanism,concrete_first_step=mechanism,parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),target_candidate=candidate,parent_candidate=candidate,target_revision=D['revision']);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(newtask);queue.update(latest_cycle104=sref,current_candidate=candidate,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in queue['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',queue)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=newtask,running_task_records=0,resume_command='Read actualGit, AGENTS.md, CHECKPOINT.md, PRIMARY_PRODUCT.json and this exact selected task; continue coherent P1; never launch manager/subagents.',warning='NoStage3. Original103wire/104process/Framefinitewrench/bodymesh FAILs preserved. Supervisor exactsave pending; no worker Gitadd/commit.'))
text=f'''# Actual P1 coupled spatial carrier, real Front/Back and full assembly — cycle104

Started actual Git `{HEAD}`; selected `{TASK}`.
ONE primary **primaryP1_endfloat103a**,102parts/84product/18fixture, separate from
failed AO. Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate,
source-backed standard drive/fasteners, cartridge/distalPETslide/3Finger/jamming retained.
Candidate `{candidate['path']}` SHA256 `{candidate['SHA256']}`.
ACTUAL_PRODUCT_VALIDATION: manufacturing CAD changed **NONE**. New actual solved
carrier/Terminal/wholewire/object and localoutlet STEP/STLs: {len(loaded)}files;
exact paths/hashes in primary_cycle104_record/summary.json. No idealcoupon substitution.

14DOFcarrier (three nested groups, each2radialtranslations+2tilts, free swivelangle,
one common axialsettling) KKT coupled to existing nonlinear planarrod/contact.
All denseRailinequalities retained; original third contact stays released.
40degrees T={rod['tendon_N']:.12g}N,N={rod['normal_N']:.12g}N;
force={rod['force_N']:.6g}N, independentarc/complexstep={audit['independent_force_N']:.6g}N;
carrierKKT={rod['carrier_residual_Nmm']:.6g}Nmm,
axialsettling={rod['common_axial_translation_mm']:.12g}mm,
cableFy={rod['lateral_cable_force_N']:.6g}N. No imposedalignment/counterforce.
Conditional densities/typicalmaterials/equal100g3way/mu.4/idealRoot/rigidTerminal remain.

Actualnew40tiltedhardware+PET/Railenvelopes+object+wholewire/rotor **468queries,0hits**
at unchanged1e-8mm3. Valid solids and constantwirevolume pass. This one discretepose
is NOT continuousstroke/CCD, deliveredclamp/bend equilibrium, tolerance or elastic
deformedassembly release. Earlier30/50branches historical, not104certification.

Actualspatialcarrier/gravity6wrench now reaches actualunchangedFront bore through
positive surfacepressure and wholeFront/BackfloatingcontactFEM, at h1/h.5,c.25.
Independentnodalport6wrench error<=4.61853e-14Nmm; local elements/gap/cones/bolt/work pass.
FEM bodymesh FAIL original1percent: energy25.2985517%,displacement22.8603241%,
rightbolt1.80747612% (left.832134% alone notPASS).
Finite-deformedwrench FAIL {frame['finite_deformed_wrench_errors_N_Nmm']}Nmm vs1e-8;
no residual correction. Sourcepressureminimax is ONE necessary distribution,
not actualshaftpressure or capacityupperbound. One-wayFrame response, no
elasticFrame/rod/contactcounterbody iteration, full3Drod or Frameown/cablegravity.

FreshRoot applied `{drive['Root_applied_N_Nmm']}` N/Nmm; drumtorque
{drive['drive']['torque_Nm']:.12g}Nm, archivedtypicalcurrent
{drive['drive']['archived_typical_current_A']:.12g}A/rpm{drive['drive']['archived_typical_speed_rpm']:.12g}.
NecessaryRoot/drive/Mount/fixturecuts close; M3axialmaxima unbounded with unknownpreload.
No installedduty/protectedpeak/sourceallowable/strength qualification.

Localoutlet twoindependent integrationorders2.33670464642/2.33670464733e-9mm3 agree;
actualworld/local/idealstraightleadBRep~2.337e-9. Savedwholewire/reversedlead
1.93488/2.02839e-9 reveal STEP/seam/Booleanprecision sensitivity.
Original103parallel/tilted2.88e-8mm3 FAILs remain immutable, NOT reclassified.
Positive equalradiuswedge, nominalzero radialthroatclearance and .009645rad mismatch
still require source-owned finishedclamp/delivereddiameter/EI/hysteresis/linearmass;
42d sheave-life recommendation is not localterminal law. No arbitrarybend/clip/borechange.
Exec01 missednarrowquadraturesliver(exit2),exec04 finalnumpyboolprint(exit1 after saved
metrics) preserved with source/log/result; correctednewresults separate.

All13analysis children4GiB/420s reaped; cumulative {summary['owned_child_seconds']:.6f}s,
0timeout/STOP,queueRUNNING0. NoSOFA/hardware/purchase/subagents/recursivelaunch/SDK.
Pins/criteria/gates/manager/security/save sources unchanged; no gitadd/commit/push.
Newlyqualifiedsystemgates0; all22UNQUALIFIED: {', '.join(gates)}.
Gate-specificnew evidence/blockers: primary_cycle104_record/system_gate_updates.json
and models/primary_system_gate_state104_carrier.json. Mesh1%/time.1%/history/globalenergy/
sourceallowables/protectedpeak/retainedpreload/Stage1/final3Finger remain. NoStage3.

Concrete NEXT `{NEXT}`: {mechanism}
Supervisor exact verified-byte save PENDING; no newcommit claimed.

---

'''
p=ROOT/'CHECKPOINT.md';p.write_text(text+p.read_text())
for name in ['INTEGRATED_CURRENT_STATUS.md','INTEGRATED_NEXT_TASKS.md']:
 p=REPO/'reports'/name;p.write_text(text+p.read_text())
print(json.dumps(dict(summary=sref,candidate=candidate,new_results=len(refs),loaded_CAD_files=len(loaded),children=len(execs),child_seconds=summary['owned_child_seconds'],newly_qualified_gates=0,remaining_gates=len(gates))))
