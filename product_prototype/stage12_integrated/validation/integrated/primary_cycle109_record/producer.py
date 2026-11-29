"""Save current actual P1 key-bearing engineering without promoting scoped checks."""
import json,shutil,subprocess,ast
from pathlib import Path
from baseline_registry import ROOT,REPO,S1,S2,ref,sha,dump
HEAD='9b53214b7f24fa36417de9ade6517cce78c4843b'
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
NEXT='goal_primary_keyseat109a_finished_cable_nipple_interface_and_retained_terminal110'
CP=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json';V=ROOT/'validation/integrated';rt=ROOT/'runtime/goal_authorized_20261127_7'
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD
assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists()
pins=json.loads((rt/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items())
out=V/'primary_cycle109_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py')
statepaths=[ROOT/x for x in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','CURRENT_CANDIDATE.json','PRIMARY_PRODUCT.json','AUTONOMOUS_RESUME.md']]+[REPO/x for x in ['reports/INTEGRATED_CURRENT_STATUS.md','reports/INTEGRATED_NEXT_TASKS.md','product_prototype/reports/CHECKPOINT.md','product_prototype/reports/AUTONOMOUS_RESUME.md']]
receipts=[]
for p in statepaths:
 q=out/('prior_'+str(p.relative_to(REPO)).replace('/','__'));shutil.copyfile(p,q);receipts.append(dict(original=ref(p),preserved=ref(q)))
dump(out/'prior_state_receipt.json',receipts)
oldnext=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];assert oldnext['id']==TASK;ids=oldnext['system_gate_ids'];assert len(ids)==22
cad=json.loads(CP.read_text());assert all(cad['checks'].values()) and all(ref(REPO/r['path'])==r for r in cad['part_references'].values());assert len(cad['changed'])==2 and cad['unchanged_part_STEP_count']==100
executions=sorted(V.glob('primary109_exec*/execution.json'));plans=sorted(V.glob('primary109_exec*/plan.json'));assert len(executions)==len(plans);ex=[json.loads(p.read_text()) for p in executions];assert all(e['reaped'] for e in ex)
# Actual imported source receipts: static local import graph, no compiled-code claim.
modules={};pending=[REPO/json.loads(p.read_text())['command'][1] for p in executions]
while pending:
 p=pending.pop()
 if p in modules:continue
 modules[p]=ref(p)
 try:tree=ast.parse(p.read_text())
 except (ValueError,SyntaxError,UnicodeError):continue
 names=[]
 for node in ast.walk(tree):
  if isinstance(node,ast.Import):names.extend(a.name.split('.')[0] for a in node.names)
  elif isinstance(node,ast.ImportFrom) and node.module:names.append(node.module.split('.')[0])
 for name in names:
  for base in [ROOT/'scripts',S1/'scripts',S2/'scripts']:
   dep=base/(name+'.py')
   if dep.is_file():pending.append(dep);break
dump(out/'source_receipt.json',dict(method='Static local Python module import graph plus executed top-level scripts; dynamic/imported native library transitive closure NOT asserted.',sources=list(modules.values()),source_pins=pins,producer_dependency_list_correction='Copied carrier109 producer retains historical108 filenames in its descriptive dependencies list. Actual imports are109 and are fingerprinted here and in source files; descriptive list is incomplete provenance, never compiled evidence. No old output edited.'))
def result(name):return json.loads((V/name/'summary.json').read_text())
required=['primaryP1_mass109a','primaryP1_materialgravity109a','primaryP1_terminalassembly109a','primaryP1_keyframe109_h1c25','primaryP1_keyframe109_h05c25','primaryP1_keyframeaudit109a','primaryP1_keygeometry109a','primaryP1_keygeometry109b','primaryP1_keyframe109b_h1c25','primaryP1_keyframe109b_h05c25','primaryP1_keyframeaudit109b','primaryP1_keygeometry109c','primaryP1_releaseaudit109a','primaryP1_wirenippleaudit109a']
required += [f'primaryP1_{s}109_{deg}{suffix}' for deg in [30,40,50] for s,suffix in [('carriercad','b'),('carrierrod',''),('currentgeometry',''),('rodaudit',''),('loadchain',''),('carriercad','c')]]
results=[ref(CP.parent/'summary.json')]+[ref(V/n/'summary.json') for n in required]
for n in required:assert (V/n/'summary.json').is_file()
poses=[]
for deg in [30,40,50]:
 rod=result(f'primaryP1_carrierrod109_{deg}');audit=result(f'primaryP1_rodaudit109_{deg}');assembly=result(f'primaryP1_carriercad109_{deg}c');load=result(f'primaryP1_loadchain109_{deg}')
 assert all(rod['checks'].values()) and all(audit['checks'].values()) and all(load['checks'].values())
 assert all(assembly['checks'].values()) if deg!=40 else (not assembly['checks']['actual_discrete_all_included_BRep_clear'] and len(assembly['intersections'])==1)
 poses.append(dict(command_deg=deg,rod=ref(V/f'primaryP1_carrierrod109_{deg}/summary.json'),independent_rod=ref(V/f'primaryP1_rodaudit109_{deg}/summary.json'),canonical_geometry=ref(V/f'primaryP1_currentgeometry109_{deg}/summary.json'),rigid_loaded_assembly=ref(V/f'primaryP1_carriercad109_{deg}c/summary.json'),necessary_loadchain=ref(V/f'primaryP1_loadchain109_{deg}/summary.json'),tendon_N=rod['tendon_N'],normal_N=rod['normal_N'],independent_force_N=audit['independent_force_N'],exact_BRep_queries=assembly['exact_queries'],interference_count=len(assembly['intersections']),drive=load['drive'],Root_applied_N_Nmm=load['Root_applied_N_Nmm'],scope='Fresh actual changed-mass planar rod/14DOFcarrier, independently checked; discrete rigid hardware/PET/Rail/wire/object BRep only. Not finite-elastic assembly/continuousstroke/physical ratings.'))
mesh=result('primaryP1_keyframeaudit109b');key=result('primaryP1_keygeometry109c');mass=result('primaryP1_materialgravity109a');frame=result('primaryP1_keyframe109b_h1c25')
assert not mesh['checks']['independent_local_elements'] and all(key['checks'].values()) and not mesh['mesh_pairs'][0]['original_onepercent_pass'] and not mesh['finite_deformed_wrench_pass']
loaded=[r for deg in [30,40,50] for r in result(f'primaryP1_carriercad109_{deg}c')['actual_loaded_CAD']]
mechanism='ONE102part P1 keyseat109a: integral rounded Front keys and finite Back blind pockets replace absent lateral/roll load mode, .05mm lateral/.1mm end clearance;100sourceSTEPs retained. Full102nominalassembly/insertion/tools clear; freshchangedmass30/50 wholehardware poses clear but40WIRE/nipple common2.87857e-8mm3 FAIL1e-8. Actual BackZgravity carried by two real key faces after finite clearance takeup; independent complete18reference rows/elementforce/gap pass; freshfine stick/work FAIL. Original1percentmesh and finite-deformed wrench FAIL; no physical equilibrium or system gate promotion.'
nextmechanism='Continue ONE primaryP1_keyseat109a. First implement an actual source-backed finished cable/nipple mating interface and lead at fresh10940pose: current WIRE/F0_TIP_FACTORY_NIPPLE common2.87857e-8mm3 FAILS original1e-8. Independent STEP reimport gives2.03845e-9mm3 below SAME1e-8 threshold, so Boolean/representation sensitivity is unresolved, not a certified physical collision or PASS. Reconstruct true cable/endface/nipple geometry and cable ownership; source barrel/crimp/finishedcable radius, outlet clearance and minimum bend radius must support the tension path. Do not shorten cable into a fictitious gap, omit the pair, relax1e-8 or reuse108pose PASS. Preserve current terminalkeys,100sourceparts and all109failures, create actual changed cable/nipple solids only when supported, then revalidate all102parts and fresh changedmass30/40/50 plus continuousstroke. Implement source-dimensional standard DIN985M3 terminal locknuts using archived Root standard-part source review and M3x12 flatcaps only IF full nylon engagement/tip projection and true tool/insertion/loaded-wire clearance permit; otherwise choose justified source length and update actual solids/BOM/mass. Preserve real rounded keys/pockets and finite .05/.1mm clearances, cartridge/distalPETslide/3Finger/jamming. Plain terminal nuts are still not retained. Carry measured .05mm Back settling into finite flat-head/nut bearing and key/Frame contact using existing objectiveFrame/counterbody models and actual ring/hex surfaces; do not reuse old conical seats, nominal axial shear ties, fitted countercouples or a generic solver campaign. Independently verify all18rows, finite-deformed wrench1e-8, gap1e-9, sourcebolt/core/bending/engagement and loaded actual hardware. Current key load concentrates at split entrance: retain full rounded corner/end contacts and check positive wall/ligament/tool bounds before stress/capacity claims. Then source-rated protectedpeak/current/speed/duty and continuousstroke/retention on this SAME specimen; no operating-current-as-cap claim. Preserve mesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 blockers and every failed result. NoStage3.'
failures=[
 'Initial actual40CAD execution04 used nonexistent primaryP1_vectorlands104_40/carrier.json; exited1. Original producer/plan/log retained. Correct source108canonical carrier then tested in new b tags; fresh109mass poses separately tested in c tags.',
 'Read-only first shape inspection lacked skfem path and exited1 without mutation; corrected environment used existing /tmp dependency distributions.',
 'All local reference18rows now close with actual key bearing; finite-deformed wrench still FAIL at both meshes. Do not retag linear reference equilibrium as physical finite equilibrium.',
 'Original1percent mesh FAIL (energy, boltenergy/rightbolt); maximum total motion dominated by .05mm gap takeup, not proof of elastic convergence. No finer or time trial certified.',
 'Planar key bearing uses actual surfaces but omits roundedcorner/end contact; two entrance-edge concentrated reactions, nonconverged stress. Full deformed sliding/finite counterface/rod feedback absent.',
 'First keyframe109a uses original108rod/carrier one-way load. Fresh changedmass109rod canonical geometry and new109bFrame/independent audit are authoritative for current scoped load. Both original contrasts preserved.',
 'Carrier109 copied descriptive dependencies arrays retain108 names despite actual109 imports. New static source_receipt fingerprints actual local import graph; no compiled identity assertion or old record rewrite.',
 'Fresh109fineFrame h.5 keeps full18force and normal checks but stick3.53964e-6mm and localhalfwork FAIL. OSQP solved/dual5.87234e-7 is not physical contact success; no iteration increase or tolerance relaxation. Earlier108load fine localPASS cannot be transferred.',
 'Fresh10940wholewire/nipple original producer common2.878571181273996e-8mm3 FAIL1e-8. Independent STEP reimport/adaptive quadrature common2.03845e-9mm3 below SAME threshold; representation/Boolean sensitivity unresolved, not certified physical defect or PASS. Exit misalignment.00962351rad, finishedcable/EI unqualified. Both results preserved, no criterion/pair/physicalgap change.',
 'Plain terminal nuts/preload/sourceallowables/finishedcable/EI/peak/duty/actualmass/finiteFrame/time/history/globalenergy/Stage1/final3Finger remain unqualified; historical103-108failures preserved.'
]
focus={
 'cad_model_match':'Actual2newFrontBack solids/4STEPSTL,100sourceSTEPs retained. Full102nominal and fresh30/50rigid poses clear; fresh40WIRE/nipple overlap2.87857e-8mm3 FAIL1e-8. Not full elastic/tolerance/continuousstroke/final3Finger match.',
 'changed_stage1_revalidation':'Actual newbillet key/pocket: cornerR.25/.30,toolD.6,lateral.05,end.1,minpadligament.35/rearwall2.6mm nominal. Process/tolerance/minimum/material/tooldeflection and Stage1 release remain.',
 'continuous_load_path':'Missing BackZforce and roll columns are physically supplied by actual finitekey surfaces; independent18reference/elementforce verified; h1workpass but freshfine stick/workFAIL. Finite-deformed wrench stillFAIL, no complete physical equilibrium.',
 'coupling_capacity':'Actual finitehead/hexnut axial footprint verified; bolt spin/lateral stiffness0 and preload0contrast. Finite head/nut settling/bending/thread/capacity not certified.',
 'housing_shoulder_retention':'Positive key registration and rigid .05mmsettling actualallpartclear. Plain terminal nuts not captive/locking; no retainedclamp/nylon/thread certification.',
 'finger_structure':'Fresh changedmass30released/40active/50active planarrod-carrier localforce and independent virtualwork pass. Key entrance-edge force concentration, typicalmaterial/idealRoot and mesh/finiteFrame fail block strength.',
 'physical_mass_inertia':f'Actual102STEP partition and fresh conditional materialquadrature verified; conditionalproduct{mass["conditional_product_mass_kg"]:.12g}kg/fixture{mass["conditional_fixture_mass_kg"]:.12g}kg. Deliveredmass/COM/inertia null, not certified.',
 'numerical_convergence':f'New actual keyFrame h1/.5,c.25 pair original1percent FAIL {mesh["mesh_pairs"]}. Finitewrench {mesh["finite_deformed_wrench_errors_N_Nmm"]}FAIL1e-8; time.1percent/history/globalenergy absent.',
 'motor_running_torque_speed':'Fresh3pose actual necessary drive torque/current/rpm computed in poses; archivedtypical interpolation only, no continuousrating/duty or protectedpeak.',
 'motor_alignment_reactions':'Fresh actualRoot/drive/productMount/fixtureGround necessary6wrench cuts close. Rigidroot/rail idealization and actualjoint contact/distributions unqualified.',
 'root_palm_strength':'Source-backed standardRoot/Mount architecture retained and actual three-pose necessary loads computed. Boltdistribution/preload/hoststiffness/allowable/strain/continuousloaded assembly not qualified.',
 'overload_protection':'Fresh operating torque/current are not source-rated peak/delay/cutoff/jamenergy protection. No purchase/hardware or fictitious cap.',
 'terminal_retention':'Actual key/pocket .05settling receives Backgravity; nominal .4mm2 planarsupport each. Plainnuts/finishedcable/nipple/boltthread/finiteheadbearing/sourcecapacity remain.',
 'tendon_force_stroke':'Fresh changedmass30/40/50forces checked; actual40wholewire/nipple overlap FAIL,30/50clear. Continuousstroke/physicalcable/frame feedback and worstcase uncertainty not qualified.'}
oldgate=ROOT/'models/primary_system_gate_state108_flatseat.json';gate=json.loads(oldgate.read_text());gate.update(status='ACTUAL_P1_KEY_BEARING_REFERENCE_LOADPATH_SCOPED_CHECKS_40WIRE_FINITE_MESH_FAIL_ALL22_UNQUALIFIED',candidate=ref(CP),predecessor=ref(oldgate),newly_qualified_system_gates=[],criteria_unchanged=True,whole_system_release=False)
updates=[]
for q in gate['gates']:
 gid=q['id'];q.update(status='UNQUALIFIED',newly_satisfied=False,evidence=results,cycle109=focus.get(gid,'Fresh actualCAD/mass/3pose necessaryload evidence is scoped; inherited sourcecapacity/fullsystem/Stage1/mesh/time/history/globalenergy coverage remains incomplete.'),original_criteria_unchanged=True);updates.append(dict(id=gid,status='UNQUALIFIED',newly_satisfied=False,progress=q['cycle109']))
gatepath=ROOT/'models/primary_system_gate_state109_keyseat.json';dump(gatepath,gate);dump(out/'system_gate_updates.json',dict(candidate_reference=ref(CP),gates=updates,newly_qualified=[],remaining=ids,whole_system_release=False))
summary=dict(status='ACTUAL_PRIMARY_KEY_BEARING_DESIGN_LOADPATH_SCOPE_CHECKED_40WIRE_FINITE_MESH_FAIL_ALL22_UNQUALIFIED',task_id=TASK,HEAD=HEAD,candidate_reference=ref(CP),primary_revision=cad['revision'],parts=102,product_parts=84,fixture_parts=18,mechanism=mechanism,actual_changed_CAD=cad['changed_CAD_files'],actual_changed_part_IDs=[r['part_ID'] for r in cad['changed']],changed_geometry_solids=2,unchanged_source_STEPs=100,nominal_exact_queries=cad['exact_pair_queries'],nominal_interference_count=len(cad['interferences']),source_review=cad['source_review'],key_geometry=cad['key_geometry'],Front_new_billet_material_delta_mm3=cad['front_billet_material_delta_mm3'],Back_new_billet_removed_mm3=cad['Back_billet_removed_mm3'],poses=poses,conditional_product_mass_kg=mass['conditional_product_mass_kg'],conditional_fixture_mass_kg=mass['conditional_fixture_mass_kg'],physical_mass_kg=None,Frame_mesh_pairs=mesh['mesh_pairs'],finite_deformed_wrench_errors_N_Nmm=mesh['finite_deformed_wrench_errors_N_Nmm'],actual_Back_key_bearing=key,actual_ownweight_element_force_error_N=frame['maximum_independent_force_N'],actual_ownweight_full_resultant_error_N_Nmm=frame['maximum_rigid_resultant_error_N_Nmm_scaled'],results=results,new_loaded_CAD=loaded,failures=failures,executions=[ref(p) for p in executions],execution_count=len(ex),child_seconds=sum(e['elapsed_s'] for e in ex),exit_codes=[e['exit_code'] for e in ex],all_children_reaped=True,owned_children_reaped=True,owned_children_remaining=0,maximum_concurrent_analysis_children=4,timeout_count=sum(e['timeout'] for e in ex),STOP_count=sum(e['STOP'] for e in ex),running_tasks=0,source_pins_unchanged=True,criteria_unchanged=True,physical_preload_N=None,protected_peak_N=None,global_energy_closure=False,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],remaining_system_gate_ids=ids,whole_system_release=False,stage3_authorized=False,hardware_status='HARDWARE_NOT_MEASURED',next_task_id=NEXT,next_mechanism=nextmechanism,strategy_change=True,supervisor_save_status='PENDING_EXACT_BYTE_SUPERVISOR_SAVE')
dump(out/'summary.json',summary);dump(out/'failure_review.json',dict(failures=failures,alternatives=[dict(id='A',mechanism='Source-backed finishedcable/nipple interface and retained standard terminal; finite flatseat/key contact at measured .05mmsettling',selected=True,blockers='Source nylon engagement/toolaccess/retainedpreload/bending and finiteFrame/mesh/globalenergy not yet qualified; concrete nextproduct implementation.'),dict(id='B',mechanism='Rely on ordinary nut clamp friction',selected=False,blockers='Actual installedpreload/mu/locking unknown; cannot invent retainedclamp to close gates.'),dict(id='C',mechanism='Nominal screw shank shear tie or eliminate key clearance',selected=False,blockers='Existing screw/bore nominal.2mm clearance; fictitious zero-gap shear tie inadmissible. Real keys require finiteclearance/process qualification.')]))
state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());state.update(status=gate['status'],revision=cad['revision'],candidate=ref(CP),candidate_reference=ref(CP),definition=ref(CP),actual_part_references=cad['part_references'],assembly=cad['assembly'],BOM=cad['BOM'],exports=cad['exports'],selected_task_id=TASK,next_task_id=NEXT,current_evidence=ref(out/'summary.json'),system_gate_state=ref(gatepath),current_cycle_gate_updates=ref(out/'system_gate_updates.json'),current_cycle_actual_CAD_changed_files=cad['changed_CAD_files'],current_cycle_loaded_CAD=loaded,conditional_product_mass_kg=mass['conditional_product_mass_kg'],conditional_fixture_mass_kg=mass['conditional_fixture_mass_kg'],current_physics_status=mechanism,next_mechanism=nextmechanism,newly_qualified_system_gate_ids=[],remaining_gates=ids,accepted_physical_product_equilibria=0,whole_system_release=False,stage3_authorized=False,prior_state_receipt=ref(out/'prior_state_receipt.json'),latest_cycle109=ref(out/'summary.json'))
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,state)
nexttask=dict(oldnext);nexttask.update(id=NEXT,priority=-3010,status='READY',hypothesis=nextmechanism,concrete_first_step=nextmechanism,parent_candidate=ref(CP),target_candidate=ref(CP),target_revision=cad['revision'],primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),parent_result=ref(out/'summary.json'),known_blockers=failures,last_run_utc=None,consecutive_runs=0,result=None,reason=None,next=None)
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[q for q in queue['tasks'] if q['id']==TASK];assert len(selected)==1;selected[0].update(status='DESIGN_IMPLEMENTED_ACTUAL_PRODUCT_VALIDATED_UNQUALIFIED',result=str((out/'summary.json').relative_to(ROOT)),reason='Finite key-backed reference18force path verified; fresh40wire/nipple, fine stick/work, finite-deformed equilibrium and mesh1percent FAIL. No22gate qualified.',next=NEXT,consecutive_runs=1);assert not any(q['status']=='RUNNING' for q in queue['tasks']);queue['tasks'].append(nexttask);queue.update(current_primary=ref(ROOT/'PRIMARY_PRODUCT.json'),current_candidate=ref(CP),latest_cycle=109,latest_cycle109=ref(out/'summary.json'),whole_system_release=False);dump(ROOT/'INTEGRATED_TASKS.json',queue)
dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=cad['revision'],next=nexttask,running_task_records=[],resume_command=nextmechanism,warning='NoStage3/no recursive launches/Git writes; Supervisor alone saves exact bytes; original evidence immutable.'))
text=f'''# Actual P1 positive-key CAD and Back selfweight transfer — cycle109

Actual Git `{HEAD}`; selected exact `{TASK}`.
ONE primary `{cad['revision']}`,102parts/84product18fixture, separate from failedAO.
Motor→Drum→Tendon→Finger→Root→productMount→fixture→Ground; cartridge/distalPETslide,
3Finger and future jamming extension preserved. Candidate `{str(CP.relative_to(REPO))}`
SHA256 `{sha(CP)}`. Actual102sourceSTEP identities checked; originalCAD/results preserved.

DESIGN_CHANGE:2newsolids/4STEPSTL Front integral rounded keys and Back blind pockets
on actual two2x2mm top splitpads Y+/-12.5,Z-85,X50.5. Key1x1.2mm,R.25,
engagement.8mm; pocket1.1x1.3mm,R.30,axialdepth.9mm,toolD.6nominal.
Explicit lateralclearance.05mm/side,endclearance.1mm,minpadligament.35mm,
Backrearwall2.6mm. Newbillet CNC intent, not retrofit filling or tolerance/process release.
Source-dimensional ISO4762M3x12 caps and ALL100otherSTEPs unchanged; no shear tie,
retainedpreload/friction/locking claim. Actual changedCAD/hashes in cycle109summary.

All102valid singlesolids, {cad['exact_pair_queries']}nominalpairqueries0hits;8keyedBackwithdrawal
poses,16bareTerminal approaches,28fastenerwithdrawals and4requiredtoolenvelopes clear.
Fresh conditional changedmass30/40/50rod-carrier branches independently verified;
T={[p['tendon_N'] for p in poses]}N,normal={[p['normal_N'] for p in poses]}N.
Independentforceerrors={[p['independent_force_N'] for p in poses]}N.
Fresh109loadedwholehardware/PET/Rail/object/completewire exactqueries
{[p['exact_BRep_queries'] for p in poses]},counts={[p["interference_count"] for p in poses]}: fresh40 WIRE/nipple2.87857e-8mm3 FAIL
original1e-8;30/50clear. Original108load bposes clear only their own scope.
Independent STEP reimport/adaptive intersection=2.03845e-9mm3 below SAME1e-8;
representation/Boolean sensitivity is unresolved, not a certified physicalcollision or PASS.
Actual outlet misalignment.00962351rad and finishedcable/EI remain unqualified.
These are DISCRETE rigid loaded
poses, not full continuousstroke/elasticFrame/tolerance/final3Finger release.
Root/drive/productMount/fixtureGround necessary6wrench cuts computed; conditional
operatingtorque/current/rpm are in actual poses, NOT guaranteedprotectedpeak/dutyratings.
Conditionalproduct/fixturemass={mass['conditional_product_mass_kg']:.12g}/{mass['conditional_fixture_mass_kg']:.12g}kg;
physicaldeliveredmass/COM/inertia/materialminima remain null, not0.

Actual wholeFrontBack fresh tetra includes conditional2700kg/m3 consistent bodygravity.
Finite keyplanar rows carry BackZgravity (h1 keyforce {key['key_force_on_Back_N']}N).
Full18referenceequations/independentelementforce/gap/nonnegative/cone pass
at h1and.5,c.25 using ORIGINAL1e-8force/1e-9gap criteria. h1stick/work pass;
fresh109fine h.5stick/work FAIL (stick3.53964e-6mm); original108load fine localchecks
pass only their own scope. OSQP status solved is NOT sufficient for contact success. Missing108Backforce path
is physically supplied, not balanced with counterloads or dropped equations.
Independent actualsolid points/paired .05gap/virtualwork verified. Exact rigidBack
translationZ-.05mm contacts twoactual.4mm2upperkey faces and clears ALLotherparts.
This rigidclearancetakeupCAD is separate from computed deformedFrame assembly.
Positive keyforces concentrate at X50.5 entranceedges; roundedcorner/endcontact,
finite sliding, elasticcounterbodies/rod feedback, sourcecapacity and convergedstress absent.

Mesh original1percent FAIL: {mesh['mesh_pairs']}.
Finite-deformedwrench errors {mesh['finite_deformed_wrench_errors_N_Nmm']}N/Nmm
FAIL1e-8. Totalmotion nearly.05mm is dominated by clearance takeup; its smallmeshchange
does NOT certify elastic convergence. Nonzero-clearance localhalfwork correctly includes
-lambda*g0/2, derived from contactvirtualwork; it is NOT globalstoredenergy closure.
Reference/localchecks do NOT constitute accepted physical finiteequilibrium.

All failures retained: erroneous initialCADlandpath exec04 exited1; copiedsource/log/plan
preserved, newbtagscorrectedinput and newctagsfresh109massposes. Original firstkeyFrame
uses108onewayload; authoritative new109bFrame usesfresh109changedmasscanonicalstate.
Copiedrodproducer descriptive dependencyarrays retainhistorical108names; actual109imports
are fingerprinted in source_receipt.json staticgraph (not compiled/transitive-nativeproof).
Historical103-108failures immutable. {len(ex)}analysischildren,4GiB/420s each,
{sum(e['elapsed_s'] for e in ex):.6f}s cumulativechildwall;exits{[e['exit_code'] for e in ex]},
timeouts{sum(e['timeout'] for e in ex)},STOP{sum(e['STOP'] for e in ex)};allreaped,ownedchildren0,queueRUNNING0.
NoSOFA/hardware/purchase/credentials/paidprovider/SDK/subagents/recursive/gitadd/commit/push.
Pinnedmanager/security/save/guard/gates/criteria unchanged. Supervisor exactbytesave PENDING.

0newlyqualified; ALL22UNQUALIFIED: {', '.join(ids)}.
Gate-specific actualprogress/blockers: `primary_cycle109_record/system_gate_updates.json`.
Unchanged independent officialreleaseaudit remains NOTQUALIFIED. NoStage3.

Concrete NEXT `{NEXT}`:
{nextmechanism}
'''
oldtext=(ROOT/'CHECKPOINT.md').read_text();(ROOT/'CHECKPOINT.md').write_text(text+'\n---\n\nHistorical checkpoint below is preserved; cycle109 above takes precedence.\n\n'+oldtext)
for p in [ROOT/'AUTONOMOUS_RESUME.md',REPO/'reports/INTEGRATED_CURRENT_STATUS.md',REPO/'reports/INTEGRATED_NEXT_TASKS.md',REPO/'product_prototype/reports/CHECKPOINT.md',REPO/'product_prototype/reports/AUTONOMOUS_RESUME.md']:p.write_text(text)
print(json.dumps(dict(candidate=ref(CP),summary=ref(out/'summary.json'),actualchangedsolids=2,executions=len(ex),all22unqualified=True,children=0,running=0)))
