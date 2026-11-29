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

