# Current ONE P1 standard-guide integrated specimen — cycle113

Starting actual Git `5ca8f2e8df9ebb3e01fd85ff283689494890e567`. Selected queue task `goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113`.
ONE primary is now `primaryP1_guide113e`: **107 actual parts,89 product/18 fixture**,
separate from failed AO. Reviewable nominal product/fixture STEP and BOM are in
`cad/exports/primaryP1_guide113e/`; exact candidate SHA256 `93401534938aed4f82b554fb4f613bf9e190e62b22c7ac7aabd5a53808208d31`.
Current same-source loaded product/fixture: `primaryP1_guideloaded113c`.
All107 source STEP identities verified. Preserve original102part direct parent,
all old golden/physics/reports and all failed alternatives. Cartridge/Root,
distal PET slide,3Finger and futurejamming interfaces retained; final3Finger is
not qualified. **No Stage3; official release INTEGRATED_NOT_QUALIFIED** (24 unchanged errors).

Actual implemented CAD: an integral double-cheek dogleg guide fork in the REAL
productMount, source UM000047 standard ball-bearing pulley, DIN912 M4x35 axle,
DIN125 M4 washers and DIN985 M4 locknut. Nominal swivel orientation and cable
route updated. Fork is one solid with Mount, not a coupon or unsupported pin.
All new solids valid; changed-part nominal exact pairs and9 finite wheel/axle
assembly samples clear. PriorB/C/D layout and source/implementation failures
are immutable. The new finished cable is explicitly **126.930688850249mm**;
old124.046174842747mm and old zero-command calibration are not transferred.
Source nominal B22.5 (minimum22.2) meets42*.52=21.84mm diameter screen only.
R.6 groove/profile, bore/races, delivered fit,150N catalogue dynamic rating,
inner-race/axial clamp, drag, fatigue and real installed capacity remain open.

Directroute closure first: refined actual spatial wire passed ORIGINAL1e-9mm
length (2.11585415855e-10mm) and1e-6 default-volume tests. No shortened
wire/fittedlength/enlargedgroove/tolerance change. Cached bounds plus8 owned
blocks completed **493 exact required queries**, including wholewire/object.
Real intersections: nipple0.0626644182mm3 and object1.4487796513mm3. REJECTED.
Three uncached113 blocks TIMEOUT420s preserved, as are prior112 timeouts.
Original6mm-free-bending-inside-nipple representation is not source-valid;
new geometric wire keeps6mm embedded straight and real outlet. Finitebending
outlet/retention and sourceEA/EI remain unqualified, not replaced by idealstring.

New route was actually recoupled to the existing64element rod/14carrier as an
EXPLICIT frictionless MASSLESS STRING contrast. BranchA algebra closes but
contact/domain fails; B maxfev900 fails. Correct freeRail branchC gives
T=2.40297004615N, normal=1.27697519489N, force=1.44794521937e-11N,
carrier residual=1.18724929433e-14Nmm, but dense actualPET/Rail gap
**-4.59147891341e-05m FAIL** near material .07747225m. Active island is
.082641719975m. Two-island D maxfev900, force5.97866368258N/negative
multiplier FAIL. No force/gap/domain criterion relaxed; no failure reward.
Current actual loaded CAD intersections: [{'a': 'F0_SKIN', 'b': 'F0_RAIL_L', 'common_mm3': 0.6218710715357333}, {'a': 'F0_SKIN', 'b': 'F0_RAIL_R', 'common_mm3': 0.6218710715357342}, {'a': 'F0_TIP_FACTORY_NIPPLE', 'b': 'F0_TENDON_WIRE', 'common_mm3': 3.227701675436939e-08}].
Old object/nipple interference is cleared in new held-pose route, but these
new PET/Rail failures prevent operating-demand or complete assembly PASS.
No idealstring zero moment or null energy certifies real finite cable/global energy.

Real nominal4.8bore/4shaft radialtakeup was tested, not hidden by fixing centre.
Under held failed reference pose plus catalogue nominal pulley gravity, centre
settles to [18.648980884413263, 1.1352201715519546e-11, -6.191795673811233]; nominal contact/alignment and required
local CAD clear. SAME-command finishedlength error **-0.170129793002mm**;
holding that pose/length instead needs rotor delta
-0.0151226482668rad. That changes command,
so it is REJECTED as a same-command equilibrium, not a calibrated load or stroke.
Actual new107part material-owned mass ledger: conditional product
0.606208742798kg, fixture 5.75800194761kg;
delivered mass/COM/inertia remain null. No fitted density or certified rope interpolation.

Before guide redesign, actual whole spatial cable/all3 endmoments and all102
conditional masses were transferred through Root/Drive/Mount/Ground resultant
cuts with maximum error 4.80326889374e-12Nmm.
This is necessary bookkeeping, not elastic support strength. Actual Front/Back
FEM force closes but stick error 5.05878434889e-08mm and finite wrench
0.00334169752802Nmm FAIL. Objective continuation still fails
contact/cone/internal-pair torque; no partial local energy identity is global PASS.
These102part results are not transferred to new107part operating loads.

**Newly qualified0; ALL22 UNQUALIFIED:** bearing_ratings_reactions, cad_model_match, changed_stage1_revalidation, continuous_load_path, coupling_capacity, finger_structure, housing_shoulder_retention, idler_load_drag, motor_alignment_reactions, motor_running_torque_speed, numerical_convergence, overload_protection, physical_mass_inertia, pin_drum_strength, qualified_worst_case, root_palm_strength, shaft_strength, stage3_handoff, static_dynamic_consistency, tendon_force_stroke, tendon_stiffness_strength, terminal_retention.
Per-gate actual updates: `primary_cycle113_record/system_gate_updates.json`.
Full new results/CAD hashes/executions/failures: `primary_cycle113_record/summary.json`.
32 bounded analysis children,4GiB/420s each;3 timeouts and1 prelaunch
source-generation failure preserved. All owned children reaped; owned children0,
RUNNING tasks0. Pins/physical criteria unchanged; no SDK/security/manager/gate edits,
subagents, recursive sessions, purchases, hardware, credentials, provider selection,
Gitadd/commit/push/history rewrite/deletion. Supervisor exact save pending.

Concrete next queue task `goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114`:
Continue ONE actual107part primaryP1_guide113e (89product/18fixture), separate from failedAO and archived102part directroute. Keep its actual source hashes, integral double-cheek dogleg fork in productMount, UM000047 guide, M4x35 axle/washer/locknut, unchanged cartridge/Root/distalPETslide/3Finger/futurejamming interfaces, and declared126.93068885024937mm finished cable. Do not transfer old124.046mm or old112finitecable equilibrium. The current fixed-guide idealstring branch C has T2.40297004615N/N1.27697519489N and force1.447945e-11N but physical densePET/Rail gap-4.5914789e-5m near material .07747225m: FAIL. Its active freeRail island is .082641719975m; two-island D maxfev900/force5.97866N/nonpositive reactions FAIL. Reuse existing material-owned arc/contact equations and continuation to solve those actual two freeRail contact islands with all original domain/gap/positive-force checks, not rigidTerminal extrapolation or hidden exclusions. Couple nominal0.4mm guide bore/shaft radial takeup (and real axial/race/preload support) with fixed original50-command payout and the same finished length: held-pose takeup requires extra rotor-0.01512264827rad and produces same-command length error-0.1701297930mm, so centre-fixed loads are not actual operating demand. Reintroduce current spatial finitebending cable mechanics at the REAL nipple outlet with6mm embedded straight wire, both actual cylinder contacts (drum11.25 and guide11.5 centre radii), full endpoint forces/all3moments, gravity, and source-backed finiteEA/EI/finishedswage/profile/retention; no new general solver or artificial departure couple. UM000047 Bmin22.2 passes the42*.52 diameter screen only; grooveR.6 versus construction-specific profile advice, bearing150N dynamic rating, delivered bore/shaft/race and drag remain unqualified. Then run exact same-pose107part/wholewire/PET/Rail/object/rotor/tools and true3DFrame/Root/Mount/fixture reactions/strength. Keep all original1percent mesh/.1percent time/globalenergy/Stage1/final3Finger/all22 gates and protection requirements. NoStage3.

---
Historical checkpoint preserved below; cycle113 is the actual current candidate.

# Cycle106 service recovery — actual interrupted evidence retained

HEAD at recovery: d7ecc916676348bb937a5a6c15533e7dd16dd4cc. Live remote branch was independently confirmed
equal to this commit; no fetch/reset/branch replacement/push. Primary remains
primaryP1_endfloat103a,102parts/84product18fixture, all102STEP and assembly/BOM
hashes checked. Security sources and criteria unchanged. All22UNQUALIFIED.
10bounded existing children actually executed; statuses/fields/logs, both
successful local checks and FAILs preserved. No old experiment regenerated.
Saved7DOF verification rerun read-only in unique recovery tag: localPASS only.
Actual smoothcone/fullnut corners FAIL; fullFrame residual remains~1.1e-6,
localforce/energy mesh32%/54%FAIL and original25.3%/22.9%FAIL retained.
Source model-capacity error is not an observed quota/context-limit error.
No completeproduct equilibrium, globalenergy, protectedpeak or hardwarePASS.

NEXT exact task: goal_primary_endfloat103a_objective_bolt_rail_counterbody_and_unilateral_frame_feedback106
Resume SAME106 on actual102part endfloat103a (84product/18fixture). Interrupted106 already implemented objective finite cone/hexnut/Rail ports, frozenFrame7DOF unilateral bolt and framefeedback. Reuse saved results, NOT rerun. Local7DOF KKT/complex spatialJacobian passes but independentactual smoothcone/wholehexpolygon gaps FAIL (cone approx-3.4e-5 to-5e-5mm); centroidonly constraints are insufficient. WholeFrame feedback45/20iterations leaves force~1.1e-6 vsoriginal1e-8; do NOT increase iterations. Correct actualsurface/contactactive-set/counterbodywork and Railpose feedback with actualphysical rows and unchanged thresholds, not residualforce/couple/pointtie. Frozenbolt meshforce32percent/energy54percentFAIL, originalFrameenergy25.3percent/motion22.9percentFAIL remain. Diagnose physical load/patch/BC differences before mesh. Each cycle MUST connect actual product load/assembly/drive/strength/manufacturability to22gates; no generic solver framework. Manufacture84productparts, source ratings/finishedcable/peak/duty/material/final3Finger remain independent tasks. NoStage3 until actual same-revision independent release.

User authorizes Stage3/4/5 only AFTER independent actual Stage1/2 release.
Current worker remains Stage1/2; no recursive managers/worker Git writes.
Existing until-release manager is unchanged and stops on its audited target;
future-stage authorization does not bypass its release or security boundary.
Resume same runtime with --execute --until-release --resume --per-run-seconds3600.
All previous sessions/time preserved, no total count/time cap, no model/account/
billing switch. STOP and actual external service failures remain authoritative.
Actual execution authority is runtime/status.json, never this prose.

## Historical (preserved)

# Product engineering reset and capacity recovery — 2026-11-28

Official baseline remains RevAA; current primary is primaryP1_shoulder73a,
83 actual parts, NOT approved. All22 Stage2 gates remain UNQUALIFIED.
The prior CANDIDATE_RELEASE_STATUS pointing to open9 is archived exactly and
replaced by candidate-hash/gate-hash matched NOT QUALIFIED status, not a PASS.

run75 reported Selected model is at capacity (not a quota or context error).
Partial thread75 CAD and completed nominal product screen are preserved, NOT
adopted. Bolt-contact and thread-audit outputs have no execution/final summary;
their exact termination codes are unknown, never relabelled PASS or timeout.
No old results, criteria, manager/source pins or SDK changed.

Actual disjoint CAD/BOM/geometric inventory is in product_fixture_inventory76b.
Product, fixture and the mixed BENCH_SUPPORT are explicitly separated as three
sets. Physical masses stay unknown without valid materials; no triple bench
as Palm. Extracted views alone do not create a working product Mount.
Initial inventory76a failed its unchanged1e-5mm3 volume comparison using OCC
default integration. Same source part/compound recomputation with adaptive
integration identified quadrature discrepancy; inventory76b uses1e-10 adaptive
integration on BOTH sides, keeps the original threshold and reimports all
three STEP assemblies. Failed76a source/partial STEP remain preserved.

NEXT: source-backed standard Root fastener/locknut/positive shoulder and
compact product Mount, actual finite CAD/assembly. Do not machine angle-matched
Keepers unless standard justified alternatives genuinely fail. Use standard
bolt axial/shear/bending/proof/engagement/locking methods within their scope;
no invented fixity, material minima or equivalence. In independent tracks
resolve fullstroke normal demand/motor current/speed/duty and actual protected
peak including jam inertia/stiffness/delay/overshoot. Existing45/183 current
FAILs, mu.2 failures and all mesh1%/time.1% criteria remain unchanged.

System safety/gates/Supervisor unchanged. Same runtime --resume, Worker3600s,
analysis420s/4GiB, service8GiB/CPU200%, STOP respected. No total session/time
limit, no billing/model/account fallback, no infinite capacity retries. Actual
service/Worker status is runtime status.json, NOT this document. No Stage3.

## Historical record (preserved)

# Latest actual P1 positive fixture continuation — 2026-11-27, Supervisor save pending

Actual starting HEAD ca4f0b206f1e43477e17033fb1830fe7814d6119.
Selected exact queue ID goal_primary_positive_ground_fixture. Same ONE P1 now
primaryP1_fixture13,78actual parts: Motor -> stock1996hub/fourM3 -> Drum ->
whole factory cable -> Terminal/AX Rail/PET -> Root/RF -> OPEN_FRAME -> original
fourM5 -> Ground -> integral shear key/separate fourM5x35/nuts -> finite TEST_BASE.
Failed AO/adopted AA/original3Finger/cartridge/jamming remain immutable.

Actual changed CAD: Ground external wings/key; separate machined bridge Base;
four real socket4AF M5x35 bolt solids and four8AF/4.7mm ISO4032 nut solids.
Final Ground uses fixture12 STEP; final Base uses fixture13 STEP with fourR1
blind corner reliefs for nominal2mm-endmill underside machining. Full78part
ASSEMBLY.step/BOM and identity3CSV bind every part/hash. Fixture11/12are preserved
within-product iterations. They are not unrelated replacement candidates.
Standard dimensions from primary Accu/PTS pages,not downloaded vendor CAD or
material certificates. No purchases/hardware. Full thread/flank/core/engagement,
preload/locking and manufacturing tolerance/process remain UNQUALIFIED.

Actual78single valid solids,190final Boolean pairs/no volume interference;
independent aggregate78part geometric identity and selected STL closure/volume
pass bounded checks. Original-module81assembly samples/296comparisons plus
fixture52samples/79comparisons and10fixture tools/RFdriver approaches clear.
One actual prior32element conditional-demand cable/rotor pose was rerun,not four.
No continuous CCD,real thread tightening/full3Finger Stage1 or physical assembly.

Key x faces30mm2 each,y18mm2 each; seat2399.542044268mm2,roof gap.2mm.
Independent actual-volume contact derivatives at.001/.002mm confirm key areas.
Pressure*finite-area integration and six rigid virtual motions reconstruct
Ground/bolt/Base action-reaction and full force/couple without hidden support.
Port-only FX=.408610416667N,MY=-.039234099172Nm is feasible without friction at
THIS outer joint. Full-face reference key pressure.0136203472MPa and bolt loads
.219697680/.231403043N are feasible demands,NOT actual compliant distribution,
capacity,preload,minimum guaranteed reactions or complete product loading.
Explicit opposite Base external wrench remains a physical grip/anchor requirement.

FAIL preserved: off-axis fixture11whole-face wrench infeasible; divided fields
required78.19/52.13N opposing key compression. Key moved y=-10->0 in fixture12.
Wrong original assertion that bolt omission must fail this load was exposed:
a snug key can transmit its planar couple. Correct independent functions:
key omission fails shear; bolt omission fails an explicit added1N separating
control. Added control is not a measured operating demand. Final port-only
1->2reaction divisions4.5041273%,2->4 2.0102069% FAIL unchanged1%criterion.
Do not continue LP-only mesh retries or call these elastic stress convergence.
A.02mm actual pocket-gap contrast loses initial shear contact; exact nominal
fit is not a guaranteed manufacturing fit. All previous failures remain.

NEW WEIGHT LIMITATION: earlier applied port demand omitted fixture selfweight.
Actual Ground volume47653.109860mm3,Base104604.490477mm3. Ground material intent
conflicts: original contract says steel candidate; producer11proposed6061-T6.
No material silently assigned. New scope model marks actual material/allowable
unknown and records both density sensitivities. At Groundrho2700/7850kg/m3,
Base2700,conditional Ground weights1.261756898/3.668441353N and Base2.769712992N.
Six actual finite-face weighted states equilibrate; total bolt bounds equal
Ground weight for these cases. Required external Base FZ4.031469890/6.438154345N,
MX=-.035184753/-.055664670Nm,MY=-.058850821/-.118049912Nm andFX=-.408610417N.
Original module/hardware weights,physical orientation/lab grip and guaranteed
density bounds remain UNKNOWN. Constant total bounds across weighted meshes
are not pressure/stress/motion convergence and do not cure port-only FAILs.

All22system gates remain UNQUALIFIED in models/primary_system_gate_state6.json.
Newly qualified whole-system gates: NONE. Bounded missing outer CAD load path,
uniform-face yaw issue and nominal pocket corner manufacturability progressed.
Read-only unchanged actual release7 is INTEGRATED_NOT_QUALIFIED,24errors(exit2).
SOFA/FEM runs0,no dt/global-energy/strength/payload/protector/Stage3 release.
Root/Motor traction mesh,Frame52.7693%FEM/Rail1.30247%stress mesh,45/183current
screens,material minima/friction/real motor-case/full3Finger failures retained.

Concrete NEXT exact ID goal_primary_keyed_joint_compliance: continue THIS P1.
First reconcile Ground material and include full product gravity/mass in load
ports. Then actual compliant Ground/key/Base/axial bolt/head/nut/thread response,
fit/gap/preload contrasts and justified thread core/flank/engagement connectors.
Carry both actual paired Root/Motor forces AND couples through finite Frame/
Ground,with actual Base external grip/anchor definition. Solve active contact,
key-root/plate deformation and stress/motion1%mesh; no major-cylinder ties or
fixation of existing sharedM5. Full3Finger/friction/protection/global energy stay
blocked. Do not qualify current LP feasibility or typical density as strength.

Main result: validation/integrated/primary_cycle5/summary.json.
Additional actual weight: validation/integrated/primaryP1_fixture_gravity1/summary.json.
Final handoff: validation/integrated/primaryP1_cycle5_closeout/summary.json.

17analysis children reaped,55.301242child-seconds,0timeouts;each4GiB/420s.
STOP absent,no RUNNING tasks or owned analysis children. Source pins unchanged.
No Git add/commit/push/history rewrite,SDK,manager/security/save/guard/gate edits,
purchase/hardware/credentials/provider selection/subagents/recursive launches.
All earlier evidence and original user untracked data preserved. Supervisor
exact save request: runtime/goal_authorized_20261127_7/save_request4.json.
Save PENDING; no new commit claimed. Hardware NOT MEASURED,Stage3 unauthorized.

---

# Latest primary P1 engineering — 2026-11-27, pending Supervisor save

Started at actual HEAD4a59642146745ea0793dae8e8809215e3425acbf. Selected queue
ID goal_primary_module. ONE primary is now implemented in
cad/exports/primaryP1_open9/summary.json,69actual parts with STEP assembly,
per-part references and nominal BOM. PRIMARY_PRODUCT.json is the restart state;
CURRENT_CANDIDATE.json points to it. Failed AO254 and adopted AA304 remain
preserved. This is a separate minimum Stage2 module, NOT integrated release.
Actual cycle result: validation/integrated/primary_cycle1/summary.json.

Actual CAD changes: open C-frame with root shelf and service window; split
rectangular1101 motor cradle; four-M5 finite Ground plate; source1996 hub/fourM3
and real2mm drum mounting web; AX wide Rail tabs; new Root-back mounting tabs
with RF axes moved59->64mm; original distal PET sliding and root-only pins.
Reused factory-nipple open pocket/removable cap is reflected to top of spool,
with clockwise11.25mm-radius C1 winding. No special Idler/rivet or fictional
physical limiter. Original3Finger/cartridge/jamming CAD is preserved. Current
origin-centered F0 motor CANNOT be simply120degree-duplicated: same-revision
3Finger layout/100mm target and optional dock reinstatement remain unqualified.

Final actual checks: all69reimported single valid solids; aggregate STEP69part
volume/centroid/inertia signatures independently match; no nominal volume
interference.81ordered finite insertion/fastener samples,278actual Boolean
comparisons and two nominal RF driver approaches clear.13full constant-length
cable/rotor poses0..60deg clear; wire solids valid and single-layer. These are
sampled nominal checks, NOT CCD, tolerances, thread tightening or full Stage1.
Independent closed-STL/volume, complex-step vs geometric virtual work, saved
load reproduction and perturbed-tension rejection pass bounded scopes.

Correct C1 stroke24.0671209057mm.183conditional100g-shared-three-Finger rows
(mu .2/.4/.8, typical prescribed-curvature stiffness) require .9284975495..
4.5036984622N and .0104455974...0506666077Nm.45rows FAIL general.4A current
recommendation; ideal linear speed screen alone passes. These are conditional
requirements, NOT actual finite Finger/grasp equilibrium, minimum material
allowables, a continuous motor rating, protected peak or capacity. Scalar
prescribed energy identity is NOT whole-system stored-energy closure.

Actual entire frame P1 tetrahedra4/2/1.5mm:19,562/77,367/124,820elements,
unit vertical compliance1.8690886372e-8/3.5979033873e-8/3.9573572682e-8m/N.
Independent saved affine energy/force/moment/residual and perturbation tests
pass. Mesh convergence FAIL: base-to-finest52.769272%,middle9.083180% vs1%.
Uniform+Z load uses inscribed subsets of actual RF nut footprints; supports
are four actual M5 contact patches with an explicit rigid/preloaded/stuck
connection assumption. Ground plate/bolt compliance, actual full root wrench,
motor counterpart, material minima and contact/preload remain unsolved. This
is a conditional actual-frame component reference, NOT system strength.

Failures preserved in original unique tags and failure_index.json: initial
spool-wire .543062mm3 and cap-wall16.2mm3 interference; invalid groove BRep;
serialization exit1 with original zero-byte partial loads.json; RF installation/
tool collisions with original transverse clamp screws; disconnected drum
adapter; wrong winding's .284850relative virtual-work and1.57821% wire-volume
FAIL; wrong half-turn nipple .835920mm3 overlap. Old31.221389mm stroke and
associated counterclockwise load results are INVALID as physical requirements.
Final9 corrects geometry/winding; no historical PASS/FAIL was overwritten.

Candidate readiness remains INTEGRATED_NOT_QUALIFIED(25errors); unchanged
baseline integrated gate exits2(24errors). ALL22system gate IDs remain
UNQUALIFIED, each with concrete reason in models/primary_system_gate_state1.json.
No gate/criteria/manager/security/save source changes; ledger pins verified.
SOFA runs0, no Stage3/purchase/hardware/SDK/provider selection/subagents/Git
write.27recorded engineering children completed/reaped,216.294child-seconds,
4GiB/420s each, no timeout; queue has no RUNNING tasks, no owned child remains.
STOP absent. Supervisor exact local save PENDING; no git add/commit attempted.

Concrete next ID: goal_primary_operating_window. Continue THIS P1: extract
actual root/terminal pin/slide ports; reuse existing finite/extensible/contact
kernels for separate Rail/PET finite-load continuation plus object-normal and
correct C1 cable virtual work, then recover actual terminal/root reactions.
Preserve frame mesh FAIL, motor current FAIL and material/connector/protection
unknowns. Do not return to AO height/order scans, adopt coupon loads as demand,
upsize motor before demand, or mark all geometry/system gates PASS.
Save request: runtime/goal_authorized_20261127_7/save_request0.json.

# Batch5 cycle3 — root-only positive capture, pending supervisor save

Started at bc8d375ace3b9bc11ef9a5deff464eb3f435885f. No git add/commit
attempted; supervisor local save PENDING, no new commit SHA claimed.
Actual result: validation/finger/AO_root_cycle1/summary.json.

RevAO_root2 is the compatible254part AN descendant; AL D-drive, AM axial
capture and AN Palm adapter retained. Two diameter2mm integral back-clamp
pins per Finger enter diameter2.1mm PET/Rail holes and blind front sockets
at local y=+/-10,z=1. Each Rail gets one pin, PET two. Existing clamp bolts
retain normal assembly; their threads/separation/load capacity remain unknown.
Root-only changes: no distal second axial fixation; distal actual BRep equals
parent below z=-7. This is geometry preservation, NOT loaded sliding proof.
Actual changed STEP/STL, full assembly/BOM and input/source hashes recorded.

AO1 at y=+/-7 FAIL preserved: pins miss actual Rail material (removed volume
zero), so12Rail signed stop tests fail. Its nominal Rail section inventory is
invalid and must not be used. Full installed-assembly lateral insertion also
FAILS against terminal/cassette/bolts/nuts. No old failure was overwritten.
Actual local material intersection diagnostic supports moving pins to+/-10.
AO2 exact changed/retained interference passes1e-8mm3; independent reimport,
valid single solids/closed STLs, all18signed stops at.049/.051mm, actual hole
removed-volume checks and distal shape equality pass (70checks total).
Ordered root SUBASSEMBLY samples pass before distal hardware/mounting; they
do NOT resolve AO1 full assembly-path FAIL or establish continuous/tool paths.

Rail finite1um slice net area at pin center is0.180000016mm2, outer ligament
.45mm. Nominal mean net stress5.55556MPa per1N and bearing2.5MPa per1N are
unit-resultant geometry inventories, NOT loaded contact stress/strain or safe
capacity. PET equal-pin-load contrast gives.833333MPa bearing per1N; actual
sharing unknown. Actual load, strain, allowables and capacity remain null.
Next root work: notch/bearing/creep/strain and actual pin/clamp/bolt/Palm load
path with material basis and mesh1%, plus complete ordered assembly. No
preload/friction fitted, no original source/CAD/BOM or tolerances relaxed.

Bounded children exit0/2/0/0/0/2 (build/verify/location/build2/verify2/adopted
audit),4GiB/420s/one-thread; two missing-OCP import probes exit1 preserved,
existing /tmp/regrip_stage1_ocp reused without install. No SOFA run.
Adopted-baseline audit stays INTEGRATED_NOT_QUALIFIED (24errors); actual AO
candidate existing Stage2 gate also rejects identity (25readiness errors,
23Stage2 errors including22unqualified criteria). No full same-revision
Stage1 proof, system energy, overload cap or hardware certificate.

CURRENT_CANDIDATE now AO254, unadopted; official AA preserved. All batch5
implementation targets now compatible AO. Next READY: batch5_physical_load_limiter;
root and drive loaded follow-ups remain READY after actual geometry work.
No RUNNING queue records or owned live analysis children. All unrelated
untracked data preserved. No criteria/SDK/manager/Stage3 modifications.
Exact runtime/authorized_20261126_5/save_request3.json awaits supervisor
validation/local save. Older continuation paragraphs below are historical.

# Integrated Stage1 / Stage2 — not qualified

## Latest actual product candidate — 2026-11-26

`CURRENT_CANDIDATE.json`: **RevAJ,250 finite parts**, actual full STEP/BOM and
changed STL, unadopted. Fixed-ground spindle/shared pilot, lightened Palm and
M3 integral-shoulder Idler were actually implemented and checked. See
`reports/PRODUCT_SYSTEM_PROGRESS_20261126.md` and `CANDIDATE_RELEASE_STATUS.json`.
No maximum protected load or full Stage1/Stage2 release is claimed. Official
`CURRENT_BASELINE.json` remains the preserved RevAA304-part baseline.

Prior automatic6-call budget is exhausted; service3 is inactive/dead/MainPID0.
No new manager was started or budget renewed. Current changes were executed
in the interactive session. Next READY selection is not automatic execution.

## Earlier baseline record (preserved)

Adopted reference remains RevAA; RevAB is an unadopted six-part candidate.
RevAC and RevAD are also unadopted. RevAD has actual304part STEP and local
geometry/BOM/aperture evidence, not a full Stage1 or Stage2 release.
`CURRENT_BASELINE.json` links all304 actual parts and unit-density geometry,
not invented physical mass. No new revision is approved by mixing their results.

New jam-energy control shows why a steady clutch torque alone does not limit
transient tension. See `validation/overload/jam_energy2/summary.json`.
The initial implementation failure is preserved under jam_energy1.

No Stage3, Native grasp, purchase, hardware operation or push. Bounded external
runner authorized; check service regrip-stage12-20261126-3 and its runtime
status for actual activity. Do not start an overlapping worker.
Use fresh result tags. All existing Stage1/Stage2 evidence remains unchanged.

Current integrated audit: validation/integrated/release3/summary.json,
INTEGRATED_NOT_QUALIFIED. See CHECKPOINT.md for completed bounded contact,
fixture and provenance work and exact interrupted64-element static state.
No process is RUNNING. READY tasks remain; next execution uses integrated_status.
