"""Exact cycle103 product continuation receipt; no Git writes or release promotion."""
import json,copy,shutil,subprocess,hashlib
from baseline_registry import ROOT,REPO,ref,sha,dump
rt=ROOT/'runtime/goal_authorized_20261127_7';cp=rt/'checkpoint_before103.json';baseline=json.loads(cp.read_text());HEAD='292bc79692338f046c867f765d3edced80621beb';assert baseline['HEAD']==HEAD==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert not(ROOT/'runtime/STOP').exists() and not(rt/'STOP').exists();pins=json.loads((rt/'ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items());assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
b=ROOT/'validation/integrated';out=b/'primary_cycle103_record';out.mkdir();shutil.copyfile(__file__,out/'producer.py');prior={}
for name in ['CHECKPOINT.md','NEXT_TASK.json','INTEGRATED_TASKS.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:
 p=ROOT/name;dest=out/('prior_'+name);shutil.copyfile(p,dest);gitbytes=subprocess.check_output(['git','show',HEAD+':'+str(p.relative_to(REPO))]);assert hashlib.sha256(gitbytes).hexdigest()==sha(dest);prior[name]=ref(dest)
dump(out/'prior_state_receipt.json',dict(HEAD=HEAD,original_manager_checkpoint=ref(cp),prior_files=prior,all_prior_copies_match_starting_Git=True,preexisting_names_preserved=all((REPO/p).is_file() for p in baseline['preexisting_untracked']),preexisting_hash_baseline_scope='Original manager checkpoint names only; no invented preexisting hash comparison. No preexisting user file edited or removed.'))
task=json.loads((ROOT/'NEXT_TASK.json').read_text())['next'];TASK=task['id'];assert TASK=='goal_primary_relief97a_finite_wire_exit_and_vector_carrier_feedback103';NEXT='goal_primary_endfloat103a_finite_outlet_consistency_and_spatial_carrier_feedback104';cpnew=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json';D=json.loads(cpnew.read_text());candidate=ref(cpnew);state=json.loads((ROOT/'PRIMARY_PRODUCT.json').read_text());gates=state['remaining_gates'];assert len(gates)==22
expaths=[b/f'primary103_exec{i:02}/execution.json' for i in range(1,16)];execs=[json.loads(p.read_text()) for p in expaths];assert all(e['reaped'] and not e['timeout'] and not e['STOP'] for e in execs);assert all(e['exit_code'] in [0,2] for e in execs)
tags=['primaryP1_mass103a','primaryP1_materialgravity103a','primaryP1_endfloataudit103a','primaryP1_endfloataudit103b','primaryP1_freeswivel103a','primaryP1_vectorlands103a','primaryP1_freeaudit103a','primaryP1_freeloadchain103a','primaryP1_tiltcad103a','primaryP1_freewire103a','primaryP1_tiltcomplete103a','primaryP1_currentgeometry103a','primaryP1_outlet103a','primaryP1_shoulderoracle103a'];results={t:json.loads((b/t/'summary.json').read_text()) for t in tags};refs=[ref(cpnew.parent/'summary.json')]+[ref(b/t/'summary.json') for t in tags];loaded=[ref(p) for t in tags for p in sorted((b/t).iterdir()) if p.suffix in ['.step','.stl']];a=results['primaryP1_freeswivel103a'];audit=results['primaryP1_freeaudit103a'];tilt=results['primaryP1_tiltcad103a'];full=results['primaryP1_tiltcomplete103a'];wire=results['primaryP1_freewire103a'];outlet=results['primaryP1_outlet103a'];drive=results['primaryP1_freeloadchain103a'];shoulder=results['primaryP1_shoulderoracle103a'];mass=results['primaryP1_materialgravity103a'];assert all(D['checks'].values()) and all(a['checks'].values()) and all(audit['checks'].values()) and all(tilt['checks'].values());assert not wire['checks']['full_wire_clear'] and not full['checks']['actual_discrete_all_included_BRep_clear'];minimum_shoulder=min(g['nearest_shoulder_distance_mm'] for r in shoulder['shoulder_measurements'] for g in r['plane_owned_shoulders']);assert minimum_shoulder>=.05-1e-12
mechanism='Continue ONE102part P1 endfloat103a (84product/18fixture), preserving all four changed custom sleeve/spacer ends, unmachined relocated standard axle/nut, full Front lands, original Motor-to-Ground chain and cartridge/3Finger/jamming extension. FIRST reconcile actual finite nipple/wholewire intersection using independent rigid-local-coordinate exact geometry and endpoint integrals: current parallel/tilted BRep40 FAIL 2.88018e-8/2.88043e-8mm3 vs independent equal-radius outlet wedge2.33670e-9mm3 below unchanged1e-8 threshold. Do not convert analytical disagreement to assemblyPASS or enlarge bore/clip wire/change threshold. Actual boreR.25 ends at E; zero nominal radial throat clearance and freehinge misalignment.009645rad require source-owned finished-clamp/bend/strandhysteresis and linear mass bounds. 42d sheave-life recommendation is not EI or local-end law. Use these bounds for finite endpoint force/moment/length/energy pullback with the existing rod, not an arbitrary circularbend or imposed cablealignment. Then couple finiteY radialtranslations/twoaxialtilts and axial settling/endfloat to existing product 3D Frame/contact models: current frozenvector tilt is only geometric and yields cableFy=-1.39080e-8N with unclosed spatial equilibrium. Preserve 30released/40and50active branches and all denseRailgaps; no continuousstroke claim from discreteposes. Original Root/Motorhost/Mount retainedpreload/compliance/sourceprotectedpeak, all sourceallowables, mesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 remain. NoStage3.'
failures=[
 'Preserved103exec03/05: nominal all-feature .05mm clearance oracle fails because closest Front/axle sidefeatures have .0235384061671mm. The actual .05mm design is AXIAL shoulder endfloat, not global minimum spacing; no physical Boolean threshold changed.',
 'Preserved103exec15: plane-owned exact-equality oracle also fails because OUT-to-Front y5.5 distance is .111803398875mm (radial.1/axial.05), greater than .05. All measured nominal axial shoulder distances are >=.05 within1e-12; no hardware capacity/tolerance qualification follows.',
 'Actual complete finite wire40 FAIL: parallel2.880179982111364e-8 and tilted2.880433300453585e-8mm3 nipple overlaps exceed unchanged1e-8. All raw results/exit2 preserved. Independent rod and rigid-only tiltPASS cannot override this.',
 'Independent exact local equal-radius endpoint-wedge integral2.3367046464184132e-9mm3 is positive but BELOW1e-8 and disagrees with actual BRep common. Its planned above-threshold confirmation FAILS (exec14 exit2). Numerical geometry disagreement remains unresolved, not a fake rejection confirmation or assemblyPASS.',
 'Tilted complete check is frozenrod/endfloat103a geometry; only WIRE/nipple hit found. Tilted cableFy=-1.3907955303057903e-8N is measured, NOT balanced; full3Dcontact/rod/freehinge/axialsettling/elasticpressure not coupled.',
 'New nominal endfloat .1mm and OUT independent .15mm totalgap preserve positive capture geometry, not retainedpreload, threadcapacity, tolerance stack, fullassembly/CCD or axial retention strength.',
 'Physical density/COM/inertia, delivered terminal/cable EI/hysteresis/linear mass, protectedpeak/duty/sourceallowables, Root/Motorhostclamp, bodymesh/history/time/globalenergy/Stage1/final3Finger remain unqualified. 30/50parentbranches are historical97, not new103fullstroke evidence.'
]
updates={g:dict(status='UNQUALIFIED',newly_satisfied=False,evidence=[ref(out/'prior_state_receipt.json')],remaining='Original same-revision physical/source/strength/load/assembly criterion remains. No local geometry/equilibrium result qualifies this system gate.') for g in gates}
for g in ['cad_model_match','terminal_retention','housing_shoulder_retention','shaft_strength','bearing_ratings_reactions']:
 updates[g].update(evidence=[ref(cpnew.parent/'summary.json'),ref(b/'primaryP1_tiltcad103a/summary.json'),ref(b/'primaryP1_shoulderoracle103a/summary.json')],remaining='Actual four custom spacer/sleeve changes, untouched Front lands and unmachined standard axle/nut relocation remove prior6tiltedrigid overlaps. Nominal radial support/capture retained; source tolerances, axialsettling, thread/shoulder/bearingpressure/preload/strength unqualified. CompletewireFAIL persists.')
for g in ['continuous_load_path','root_palm_strength','motor_alignment_reactions','motor_running_torque_speed']:
 updates[g].update(evidence=[ref(b/'primaryP1_freeswivel103a/summary.json'),ref(b/'primaryP1_freeloadchain103a/summary.json')],remaining='Fresh conditional masses/freehinge40 and necessary cablepair/Root/drive/Mount/fixturecuts close; M3axialmaxima unbounded without retainedpreload/compliance. Actualprotectedpeak/duty/sourceallowables and complete3Dload/elasticFrame/groundcapacity unresolved.')
for g in ['tendon_force_stroke','tendon_stiffness_strength','qualified_worst_case','static_dynamic_consistency','numerical_convergence']:
 updates[g].update(evidence=[ref(b/'primaryP1_freeaudit103a/summary.json'),ref(b/'primaryP1_tiltcomplete103a/summary.json'),ref(b/'primaryP1_outlet103a/summary.json')],remaining='40localrod only; actualcompletewireFAIL and independent endpoint integral/BRep disagree at original1e-8 threshold. Finitebend/strand/termination law, cablegravity, vector/axialfeedback, fullstroke/CCD, dynamic/mesh1percent/time.1percent/history/globalenergy remain unresolved.')
updates['physical_mass_inertia'].update(evidence=[ref(b/'primaryP1_mass103a/summary.json'),ref(b/'primaryP1_materialgravity103a/summary.json')],remaining='Fresh all102STEP volume/centroid/inertia partitions and conditionalnominaldensity ledger updated; actual physicalmaterial/COM/inertia including supplierinternalvoid/cable remain unknown.')
updates['changed_stage1_revalidation'].update(evidence=[ref(cpnew.parent/'summary.json'),ref(b/'primaryP1_endfloataudit103a/summary.json')],remaining='New sleeve/spacer endfaces need source-backed machining/tolerance/assembly/tool/axial-retention revalidation. 9discrete axle insertion witnesses only; wholeStage1 not requalified.')
dump(out/'system_gate_updates.json',updates)
oldgate=REPO/state['system_gate_state']['path'];gate=copy.deepcopy(json.loads(oldgate.read_text()));gate.update(status='ACTUAL_P1_ENDFLOAT103_ALL22_UNQUALIFIED',candidate=candidate,predecessor=ref(oldgate),criteria_unchanged=True,newly_qualified_system_gates=[],whole_system_release=False)
for g in gate['gates']:g.update(status='UNQUALIFIED',reason=updates[g['id']]['remaining'],evidence=updates[g['id']]['evidence'])
gatepath=ROOT/'models/primary_system_gate_state103_endfloat.json';dump(gatepath,gate)
summary=dict(status='ACTUAL_P1_CUSTOM_ENDFLOAT_DESIGN_REMOVES_SIX_TILTED_RIGID_COLLISIONS_WIRE_FAIL_ALL22_UNQUALIFIED',task_id=TASK,candidate_reference=candidate,parent_candidate=D['parent'],producer=ref(out/'producer.py'),prior_state=ref(out/'prior_state_receipt.json'),research_results=refs,executions=[ref(p) for p in expaths],owned_child_seconds=sum(e['elapsed_s'] for e in execs),owned_children_reaped=True,running_tasks=0,source_pins_unchanged=True,actual_nominal_CAD_changed_files=D['changed_CAD_files'],actual_custom_manufacturing_parts=[r for r in D['changed'] if r['kind']=='CUSTOM_SPACER_END_FACE_MACHINING'],actual_unmachined_standard_part_relocations=[r for r in D['changed'] if r['kind']=='UNMACHINED_STANDARD_PART_LOCATION'],actual_loaded_CAD=loaded,parts=102,product_parts=84,fixture_parts=18,removed_custom_material_mm3=sum(r.get('removed_volume_mm3',0) for r in D['changed']),conditional_product_mass_kg=mass['conditional_product_mass_kg'],actual_physical_mass_kg=None,Front_full_radial_lands_unchanged=True,sleeve_inner_land_Y_mm=[-3.45,3.45],minimum_measured_nominal_axial_shoulder_gap_mm=minimum_shoulder,nominal_closest_Front_axle_sidefeature_gap_mm=shoulder['shoulder_measurements'][0]['global_nearest_distance_mm'],prior_six_tilted_rigid_intersections=6,current_exact_tilted_rigid_intersections=len(tilt['intersections']),local40=dict(tension_N=a['tendon_N'],normal_N=a['normal_N'],force_N=a['force_N'],independent_force_N=audit['independent_force_N'],gravity_pullback_error=audit['gravity_error_generalized'],cable_moment_Nm=a['cable_swivel_moment_Nm'],gravity_moment_Nm=a['gravity_swivel_moment_Nm'],wire_axis_angle_rad=a['wire_axis_misalignment_rad']),tilted_complete_wire_metrics=full['wire_metrics'],tilted_complete_intersections=full['intersections'],independent_endpoint_overlap_mm3=outlet['exact_straight_wire_endpoint_overlap_mm3'],independent_endpoint_overlap_above_original_threshold=False,drive40=drive['drive'],Root40_applied_N_Nmm=drive['Root_applied_N_Nmm'],solved_local_mechanisms=['Four actual custom spacer/sleeve endface changes preserve radial dimensions. Existing source-standard fastener envelopes relocated unmachined;96actualSTEPs incl Front/root/drive/ground unchanged.','Rebuilt102part assembly and separate84product/18fixture exports/BOM. Fresh massledger and40rod/freehinge/normal gravity equilibrium, independentwork/BRep.','Current finiteY12variable normalcontrast,6.9mmsleeveland and actualnewtiltedhardware: prior6Frontcarrier intersections absent. WholePET/Rail/object/finitewire/rotor contrast exposes remainingwirehit.'],failures=failures,all_original_criteria_unchanged=True,legacy_inherited_fields_excluded=['Parent candidate proofscalars/insertion/tools/standardstacks/retention/physics arrays','Inherited row gravity_source and conditional_active_branch_accepted; actual103sourcequad/ledger and currentchecks are authoritative','Copied source_review date is historicalmetadata; Pololu1101/1996 and CarlStahl primary pages actually re-opened this cycle; newoutletsummary records scope','Newtiltedcad103 limitations saying nominalunchanged mean no additional manufacturingchange inside that contrast; its actualcandidate is changedendfloat103a'],system_gate_updates=ref(out/'system_gate_updates.json'),system_gate_state=ref(gatepath),newly_qualified_system_gate_ids=[],remaining_system_gate_ids=gates,whole_system_release=False,accepted_physical_product_equilibria=0,next_task_id=NEXT,next_mechanism=mechanism)
dump(out/'summary.json',summary);sref=ref(out/'summary.json')
state.update(status=summary['status'],revision=D['revision'],candidate=candidate,candidate_reference=candidate,definition=candidate,adopted_reference=candidate,actual_part_references=D['part_references'],exports=D['exports'],separate_exports=D['exports'],assembly=D['assembly'],BOM=D['BOM'],actual_changed_CAD=D['changed_CAD_files'],current_cycle_actual_CAD_changed_files=D['changed_CAD_files'],CAD_this_cycle='DESIGN_CHANGE: four custom spacers/sleeve endfaces plus two unmachined standardfastener posechanges; new102part assembly. 96actualSTEPs unchanged. Not release.',historical_previous_state=ref(out/'prior_PRIMARY_PRODUCT.json'),historical_previous_evidence=state['current_evidence'],current_evidence=refs+[sref],current_geometry_contract=ref(ROOT/'models/primary_endfloat103_current_geometry.json'),system_gate_state=ref(gatepath),selected_task_id=TASK,next_task_id=NEXT,next_mechanism=mechanism,latest_cycle103=sref,current_cycle_gate_updates=ref(out/'system_gate_updates.json'),current_loaded_CAD=loaded,current_cycle_loaded_CAD=loaded,physical_model='ONE102part P1endfloat103a Motor-Drum-Tendon-Finger-Root-productMount-fixture-externalplate. Four customendfaces changed, existing standardaxle/nut relocatedunmachined. FullFrontlands/radialclearances/cartridge/PETslide/3Finger/jamming retained. No release.',load_BC='Current103conditional materialmass and partialselfgravity/freehinge40/localnormalcontacts, independentforce/virtualwork; actualtiltedfrozenrod allhardware/PET/Rail/object/wire screen FAILSwire. ExistingidealRoot/rigidTerminal/equal100g3way/mu.4/typicalmaterials remain conditional. 3Daxialsettling/elasticFrame/preload/sourceallowables/physicalselfweight/fullstroke unresolved.',current_physics_status='Local40planarrod equilibrium only. Newfinitewire40 and tiltedcompleteassemblyFAIL; independentoutlet integral/BRep discrepancy unresolved. No completephysicalequilibrium or energyclosure.',newly_qualified_system_gate_ids=[],accepted_physical_product_equilibria=0,whole_system_release=False)
for name in ['PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json']:dump(ROOT/name,state)
new=copy.deepcopy(task);new.update(id=NEXT,status='READY',priority=-3004,hypothesis=mechanism,concrete_first_step=mechanism,parent_candidate=candidate,target_candidate=candidate,target_revision=D['revision'],parent_result=sref,primary_state=ref(ROOT/'PRIMARY_PRODUCT.json'),result=None,next=None,reason=None,last_run_utc=None,consecutive_runs=0,known_blockers=failures)
queue=json.loads((ROOT/'INTEGRATED_TASKS.json').read_text());selected=[t for t in queue['tasks'] if t['id']==TASK];assert len(selected)==1;selected[0].update(status='DESIGN_CHANGE_COMPLETED_UNQUALIFIED',result=sref,reason='Actualfourcustomendfaces and unmachinedstandardplacements rebuilt sameP1; six tiltedrigidintersections removed. Freshmass/rod/work/loadchain and completeposechecks. WireFAIL/geometrydisagreement and spatialcoupling remain. No systemgates qualified.',next=NEXT);assert not any(t['id']==NEXT for t in queue['tasks']);queue['tasks'].append(new);queue.update(latest_cycle=103,latest_cycle103=sref,current_primary=candidate,current_candidate=candidate,whole_system_release=False);assert not any(t['status']=='RUNNING' for t in queue['tasks']);dump(ROOT/'INTEGRATED_TASKS.json',queue);dump(ROOT/'NEXT_TASK.json',dict(status='READY_ALL22_UNQUALIFIED',revision=D['revision'],next=new,running_task_records=[],resume_command=mechanism,warning='Allfailures immutable; noStage3.'))
text=f'''# Actual P1 endfloat product CAD and complete tilted assembly — cycle103

Starting actual Git `{HEAD}`; selected `{TASK}`. ONE primary now
**primaryP1_endfloat103a**, continuation of relief97a,102parts/84product/18fixture,
separate from failed AO. Motor→Drum→Tendon→Finger→Root→productMount→fixture→externalplate,
standarddrive/fasteners, cartridge/distalPETsliding/3Finger/jamming extension preserved.
Candidate `{candidate['path']}` SHA256 `{candidate['SHA256']}`.

DESIGN_CHANGE: FOUR actual custom parts changed: F0_SWIVEL_SPACER_L/R endface
.05mm, SLEEVE twoendfaces .05mm (now6.9mm), OUT twoendfaces .05mm (now.4mm).
Standard axle/nut relocated -.05/+.05mm, UNMACHINED.96actualSTEPs incl fullFront
bearinglands2/1.5mm,radialdiameters,Root,Motor/Drum,Mount/Ground unchanged.
12newpartSTEP/STL files plus full102assembly/separateproduct/fixtureSTEP/BOM rebuilt.
Removed material{summary['removed_custom_material_mm3']:.12g}mm3; physicalmass unknown.
Nominalhead/nut endfloat.1mm and OUT independenttotalgap.15mm preserve positivecapture,
NOT retainedclamp/preload/axialstrength/tolerancePASS. Sourcefastener geometry reused;
no sourcepropertyclass,finishedthreadengagement or allowable invented.

All102validsingle and nominalwholeassembly intersections0. Independentmasspartition
volume/centroid/inertia checks pass. Conditionalproductmass{mass['conditional_product_mass_kg']:.12g}kg,
NOT actualmass. Partialskin/rail/Terminal and changedcarrier gravity fed into existing
nonlinearrod/freehinge at40: T={a['tendon_N']:.12g}N,N={a['normal_N']:.12g}N,
force{a['force_N']:.6g}N; independentcomplexstep force{audit['independent_force_N']:.6g}N.
FreshRoot applied `{drive['Root_applied_N_Nmm']}` N/Nmm;
drive torque{drive['drive']['torque_Nm']:.12g}Nm, archivedtypicalcurrent
{drive['drive']['archived_typical_current_A']:.12g}A/rpm{drive['drive']['archived_typical_speed_rpm']:.12g}.
NecessaryRoot/drive/Mount/fixturecuts close; M3axialmaxima remainunbounded,
not capacity/protectedpeak/dutyPASS.

FiniteYnormalcontrast recomputed fornew6.9mmsleeve. Exacttiltednewhardware has
**0 previous6Front-carrier intersections**. This is frozenrod geometry, NOT coupled
3Dcarrier/contactequilibrium. Completeactualtiltedhardware+PET/Railenvelopes+object+
wholewire/rotor checked together: only remaininghit WIRE/nipple
{full['intersections'][0]['common_mm3']:.12g}mm3 > unchanged1e-8 => FAIL, exit2 preserved.
Parallel40wholewire alsoFAIL{wire['wire_hits'][0]['common_mm3']:.12g}mm3.
TiltedexitY={full['wire_metrics']['actual_exit_mm'][1]:.12g}mm,
cableFy={full['wire_metrics']['lateral_cable_force_N']:.12g}N is measured, NOT balanced.
Discreteinsertion9poses clear, not continuousassembly/tools/CCD/fullstroke.
Parent30release/50active results stay historical97, not new103certification.

Preserved measurement failures: exec03/05 falsely applied .05mm nominalAXIAL
clearance to allfeatures; actualnearest axle/Front sidegap.0235384061671mm.
Exec15 isolates correctplanes: allactualshouldergaps >=.05mm; its exactequality
oracleFAILS because OUT-to-y5.5 is sqrt(.1^2+.05^2)=.111803398875mm, not .05.
These originalfalsepredicates/rawoutputs remain; no physicalgate/tolerance changed.
Head/Frontplane y-5.5 actualgap.05mm independentlymeasured. No nominalinterference.

Actual nippleboreR.25 endsatE (identity1.49e-11mm); wirenominalR.25 giveszero radialthroat
clearance. Freehingeangle mismatch{a['wire_axis_misalignment_rad']:.12g}rad.
Independent exactequalradiusendpointwedge integral
{outlet['exact_straight_wire_endpoint_overlap_mm3']:.12g}mm3 ispositive but BELOW1e-8,
and disagreeswith actualBRep. Exec14 above-thresholdconfirmationFAIL preserved;
this doesNOT confirmBRep magnitude or override itsFAIL. Rigidlocalgeometry/precision
consistency remains required. No arbitrarybend, clippedwire, enlargedbore or fittedEI.
PrimaryPololu1101/1996 massspecs and CarlStahl42d sheaverecommendation re-opened;
sheaverecommendation isNOT localterminalbend/strandhysteresis law. A/B/Calternatives
and actualmissingparameters in primaryP1_outlet103a/summary.json.

All15analysischildren4GiB/420s reaped; total{summary['owned_child_seconds']:.6f}s,
0timeout/STOP; queueRUNNING0. NoSOFA run or actualhardware claimed.
Sourcepins unchanged; no gitadd/commit/push/subagents/SDK/criteria/guard edits.
Newlyqualifiedsystemgates0; all22UNQUALIFIED: {', '.join(gates)}.
Gate-specificevidence/blockers: primary_cycle103_record/system_gate_updates.json;
currentgateledger models/primary_system_gate_state103_endfloat.json.
Bodymesh1percent/time.1percent/history/globalenergy/sourceallowables/protectedpeak/
retainedpreload/Stage1/final3Finger remain. NoStage3.

Concrete NEXT `{NEXT}`: {mechanism}

---

'''
p=ROOT/'CHECKPOINT.md';p.write_text(text+p.read_text());print(json.dumps(dict(summary=sref,candidate=candidate,child_seconds=summary['owned_child_seconds'],children=len(execs),remaining_gates=len(gates),newpartsolids=len(D['changed_CAD_files']))))
