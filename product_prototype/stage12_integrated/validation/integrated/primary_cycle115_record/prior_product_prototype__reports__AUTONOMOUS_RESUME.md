# Current ONE P1 finite-cable guide product — cycle114

Actual starting/current Git `f65f018b96ae831c0450e0e48d88df4d121d0b21`; no worker Gitadd/commit.
Selected queue `goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114`. ONE primary remains **primaryP1_guide113e**,107parts
(89product/18fixture), separate from failedAO and archived directroute102.
Nominal candidate SHA256 `93401534938aed4f82b554fb4f613bf9e190e62b22c7ac7aabd5a53808208d31`. Cartridge/Root, distal PET
axial slide,3Finger and futurejamming extension retained. NoStage3.

Actual new reviewable CAD: `cad/exports/primaryP1_guidefinitewire114d/` has the
current coupled finite cable,6mm straight embedded nipple tail, real outlet,
R11.25drum/R11.5guide centreline and full spatial free/contact/bridge/lead path.
One valid continuous wire solid; original length error 4.56594761999e-11mm,
original volume relative error 4.91262648339e-08.
Same-pose107source-verified product/fixture STEP and loaded derivations are in
`validation/integrated/primaryP1_guidefiniteloaded114a/`. These are actual product
CAD/physics checks, not an ideal coupon, new unrelated nominal candidate or SOFA trial.
Nominal machined parts unchanged; all old/failed CAD and source bytes preserved.

New implemented mechanism: reuse existing nonlinear rod/carrier and isotropic
spatial cable equations with BOTH real cylinder contacts, gravity, all3 endpoint
moments, actual nipple outlet and6mm embedded STRAIGHT wire. No artificial free
cable departure couple. Nominal .4mm bore/shaft radial takeup solved with original
50-command and declared126.93068885024937mm finishedlength; no payout retuning.
Current finite solve T=2.40914273126N,N=1.28267361559N,
force residual 3.32996646982e-15N, carrier 5.52197176873e-14Nmm,
length error 5.55111512313e-17m; guide centre [18.648664124541796, 0.0, -6.191214807522891]mm.
All local cylinder pressures/edge normals/gaps and all3 cable wrench checks pass.
**BUT physical PET/Rail dense gap -4.49244363781e-05m FAIL**;
actual same-pose BRep intersections: [{'a': 'F0_SKIN', 'b': 'F0_RAIL_L', 'common_mm3': 0.605775188977912}, {'a': 'F0_SKIN', 'b': 'F0_RAIL_R', 'common_mm3': 0.6057751889779114}].
Thus no accepted physical product equilibrium or actual operating-demand bound.
InextensibleEA, independentstrandEI4.422147938Nmm2 and grossmass remain explicit
conditional sensitivities, not source-backed actual7x7 EA/EI/strength/retention.
Axial/race/preload/drag/full3DFrame/Root/Mount/fixture support still unqualified.

Independent18fresh BVP perturbations over9 translations/rotations compare
separately integrated LOCAL cable bending+gravity energy with full end/guide/
rotor portwork: maxerror 1.79197147399e-09;
omitting moments gives 0.0342114826108.
This is NOT global product energy. All107 conditional mass owners and all6
Root/Drive/Mount/Ground resultant cuts close to 2.84217094304e-12Nmm.
Correct cable-only drum motor torque 0.0273112355317Nm
excludes grounded guide wrench; prior114c combined-torque label explicitly
rejected in `primary_cycle114_record/failure_review.json`, original preserved.
No elastic support distribution/strength/protected peak/speed/current proof.

Failures preserved: two-contact homotopies stagnate (even.01 fraction), released
upper contact returns to the upper stationary branch, bounded lower search
force 0.0889996978479N/gap -0.00275977375603m FAIL.
Fixed-command finite cable held at idealstring pose diverges/nonfinite and JSON
rejected it. Held-tension finite BVP converges only with extra rotor
0.000418451024211rad; not the current coupled solution.
One syntax and one argument-binding failure preserved, corrected only in new
source/output tags. Both fused-piece and continuous-spine wire methods ran;
no CAD/criteria fitting or original evidence overwrite.

Newly qualified0; **ALL22 UNQUALIFIED**: bearing_ratings_reactions, cad_model_match, changed_stage1_revalidation, continuous_load_path, coupling_capacity, finger_structure, housing_shoulder_retention, idler_load_drag, motor_alignment_reactions, motor_running_torque_speed, numerical_convergence, overload_protection, physical_mass_inertia, pin_drum_strength, qualified_worst_case, root_palm_strength, shaft_strength, stage3_handoff, static_dynamic_consistency, tendon_force_stroke, tendon_stiffness_strength, terminal_retention.
Original mesh1percent/time.1percent/contact/history/globalenergy/Stage1/final3Finger
criteria unchanged. Official unchanged release `INTEGRATED_NOT_QUALIFIED`,
24errors. Per-gate evidence: `primary_cycle114_record/system_gate_updates.json`.
Full execution/CAD/source/results: `primary_cycle114_record/summary.json`.
21 bounded analysis children,4GiB/420s each, max4concurrent,0timeouts;
all reaped, owned children0,RUNNING tasks0. Pins/security/manager/gates/SDK unchanged.
No subagents/recursive sessions/purchase/hardware/credentials/provider selection/
push/history rewrite/deletion/staging/commit. Supervisor exact save pending.

Concrete next `goal_primary_guide113e_finite_cable_material_owned_contact_interval_and_full_load_path115`:
Continue ONE actual107part primaryP1_guide113e,89product/18fixture, same126.93068885024937mm cable, UM000047 and actual integral Mount fork, separate from failedAO. Carry current finitecable primaryP1_guidefiniterod114a, primaryP1_guidefinitewire114d, primaryP1_guidefiniteloaded114a and corrected primaryP1_guideloadchain114d source hashes; do not transfer idealstring or held-tension/free-command poses. Current original50-command spatial inextensible finitebending cable/14DOFcarrier/planar64elementrod/radialguide solve closes T2.409142731263N,N1.282673615594N,force3.32997e-15N,length5.55e-17m and positive cylinder pressures, but dense actual PET/Rail gap-44.924436um and actual two Rail intersections .60577519mm3 FAIL. Free-station two-contact homotopies stagnate; contact switch returns to upper stationary branch; bounded lower branch also fails. Next replace only those drifting contact probes with the ALREADY EXISTING fixed-material-midpoint interval/active-set mechanism from primary_interval92c.py over measured violating lower/upper regions, adapting its paired gap/Jacobian to the CURRENT rounded Guard/corner, actual gravity and finite cable/radialguide equations; do not copy old sharp Guard, old102part/old finishedlength or older pulley geometry. Seed from CURRENT finite state and exchange negative multipliers/violating intervals explicitly, retain full independent physical dense gaps/domains/nonnegative forces and original1e-8N/1e-9m checks; integrate normal-cell convergence separately from64element Beam/contact mesh1percent and time.1percent. Preserve finite cylinder all3 endpoint moments,6mm straight embedded wire and real outlet; no artificial departure couple, nullenergy=0 or new general solver. Record each bounded trial state before exhaustion; then same-pose actual107part/wholewire/PET/Rail/object/rotor/tools and true3DFrame/Root/Mount/fixture reactions/strength. Conditional EI4.422147938Nmm2, inextensibleEA and grossmass are sensitivities: actual7x7 EA/EI/fill/swage/profile/fatigue/race/preload/drag/allowables/protectedpeak remain unqualified. Correct cable-only drum motor torque .02731123553Nm excludes grounded guide torque. No operating-demand/energy/Stage1/final3Finger/all22 qualification from partial closure; noStage3.


---
Preserved prior state is source-hashed in product_prototype/stage12_integrated/validation/integrated/primary_cycle114_record/prior_product_prototype__reports__AUTONOMOUS_RESUME.md.
