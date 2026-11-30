# Current ONE P1 material-owned contact interval product — cycle115

Actual Git `bd796cab4da998d6cc0450ae44b1a538b2f907ad`; no Git add/commit.
Selected `goal_primary_guide113e_finite_cable_material_owned_contact_interval_and_full_load_path115`. ONE primary remains **primaryP1_guide113e**,107parts
(89product/18fixture), separate from failedAO and archived directroute102.
Candidate SHA256 `93401534938aed4f82b554fb4f613bf9e190e62b22c7ac7aabd5a53808208d31`. Actual integral Mount fork,
UM000047, original50degree command and126.93068885024937mm finished cable
retained. Cartridge/Root, distal PET slide,3Finger/jamming extension preserved.
Nominal machined CAD unchanged; actual new wire/product/fixture solids below.

Implemented current fixed-material midpoint interval active set, replacing
freely drifting probes while retaining rounded Guard/corner, actual gravity,
spatial finite cable/both cylinders/all3 endpoint moments and radial guide.
12cell branch115g explicitly removed negative forces and invalid Rail-end
reactions, then closes force 2.5398504891e-14N, carrier
1.13797860024e-15Nmm and cable 0m.
T=2.41480357684N,N=1.2849911731N. Valid active freeface domains
and positive forces are necessary checks, NOT complete physical equilibrium.
Original dense gap **-3.86649011876e-05m FAIL**; interior-domain audit
minimum -4.24127488194e-06m. Boundary plane witnesses and
Euclidean diagnostics are both retained; no silent endpoint exclusion/PASS.
24cell branch115h and fresh-J115i timeout/115ievalb reevaluation remain separate, with checks and failures in
`primary_cycle115_record/summary.json`; no normalcell/Beam/time convergence credit.

Actual new CAD: `cad/exports/primaryP1_guideintervalwire115g/COMPLETE_WIRE.step`
and `validation/integrated/primaryP1_guideintervalloaded115g/ACTUAL_PRODUCT.step`
plus separate TEST_FIXTURE.step. Full6mm embedded straight tail and real outlet;
wire length error 4.57021087641e-11mm, relative volume error
5.05893051894e-08. All107 source identities
verified; 255 exact same-pose required queries.
Actual intersections: [{'a': 'F0_SKIN', 'b': 'F0_RAIL_L', 'common_mm3': 0.0647608453390878}, {'a': 'F0_SKIN', 'b': 'F0_RAIL_R', 'common_mm3': 0.06476084533908669}]. Assembly FAIL retained.
All107 conditional mass/full cable wrench cuts close to
2.67164068646e-12N/Nmm. Conditional drum-only torque
0.0273749192093Nm excludes grounded guide.
No operating-demand, elastic Root/Mount/fixture support strength, source rope
EA/EI/swage/profile/race/preload/drag/protection/current/speed or globalenergy PASS.
21 independent contact directional derivatives maxerror
3.51655083362e-11m; local gap pullback only.

Failures preserved:2 bounded420s timeouts (first after saved iterate, fresh-J after saved evaluations); source-path typo;
2 NumPy-int serialization failures and one archive-domain assertion failure (mismatched recovery source was blocked). Archived failed-output states were
re-evaluated with UNKNOWN/false solver status; new root runs alone report their
own status. Negative normal active sets and cached-J failures preserved. Local gap rows fullrank; no redundant-row deletion or solver success inferred from a small force norm. The
unused115c Q*R matrix is rejected; actual continuation uses raw-marked Q.T*R
and independent exact nonlinear checks. No fake PASS or failure performance credit.

Newly qualified0; **ALL22 UNQUALIFIED**. Per-gate evidence and all remaining IDs:
`primary_cycle115_record/system_gate_updates.json`. Unchanged official release
`INTEGRATED_NOT_QUALIFIED`, 24errors. NoStage3.
25 bounded analysis children,4GiB/420s,max4 concurrent;
2timeouts; all reaped, owned children0,RUNNING tasks0.
Pins/manager/security/save/guard/gates/SDK and original criteria unchanged.
No subagents/recursive launches/purchase/hardware/credentials/paid-provider
selection/Git staging/commit/push/history rewrite/deletion. Supervisor save pending.

Concrete next `goal_primary_guide113e_finite_Rail_endpoint_contact_geometry_and_interval_rank116`:
Continue ONE actual107part primaryP1_guide113e,89product/18fixture, same50degree command,126.93068885024937mm cable, UM000047/integralMount fork, real6mm embedded nipple tail and full3 endpoint moments. No failedAO or old102part geometry transfer. Current12cell material-owned interval branch115g resolves valid freeface active cells with positive forces and exact rod/carrier/guide equations but original dense endpoint-plane gap -38.664901um, INTERIOR dense gap -4.241275um and actual PET/Rail intersections .064760845mm3 each remain FAIL;24cell115h fails active gaps; fresh-J115i TIMEOUT420s and115ievalb is an UNKNOWN/false-solver saved-state reevaluation, not convergence. FIRST derive a finite Rail-end/cap contact gap and paired virtual-work pullback from the actual same-pose Rail/Terminal STEP source geometry, including endpoint/sidewall domains, not an infinite normal plane at a clamped closest projection. Keep the original signed-plane diagnostic and1e-9m threshold visible; show independent signed-solid outside/inside distances and negative controls on preserved actual intersections before any geometry correction can replace a diagnostic. Retain actual roundedGuard/corner, gravity and finite cable/radialguide equations. The independent115h gap-row audit is fullrank (relative smallest singular value .0031227967934), so do not delete rows as redundant. At24cells continue from115ievalb only as an UNSOLVED seed and inspect full coupled KKT linearization/nonlinear active-gap mismatch and zero-multiplier violated rows against actual Beam element/material boundaries; use the existing interval active set with explicit redundant/domain/negative-force exchanges and fresh exact-residual verification, not a new general solver or fitted contact relief. Record each bounded state. Then repeat actual107part/wholewire/PET/Rail/object/tools/rotor same-pose CAD and source-owned Root/Drive/Mount/Ground loads. Normalcell convergence is distinct from Beam1percent and time.1percent. Actual7x7 EA/EI/fill/swage/profile/fatigue, installedrace/preload/drag, full3D support strength, protectedpeak/current/speed/duty and globalenergy remain unqualified. No accepted operating-demand or Stage3 from partial closure.

Preserved prior source is hashed in `primary_cycle115_record/source_receipt.json`.


## 2026-11-30 cycle 118

Separate candidate `primaryP1_minmodule118b`: actual 89-product / 18-fixture / 107-solid Motor-to-Ground Stage2 specimen, new finite RootFront with M3-clearance holes and RootBack pocket. Rebuilt product/fixture/specimen STEP and split BOMs. RootFront volume 1979.257306 mm³; nominal changed-pair intersections 0; sampled side approach clear at 40/20/10/2/0 mm. Historical failed AO assembly not imported; cartridge, PET slide, 3-Finger extension and jamming interface retained.

Conditional 107-part six-axis cuts close to 2.67164068646e-12 N/Nmm using the saved 115g contact field; cable-only motor torque 0.02737491921 Nm. This is bookkeeping, not a fresh contact equilibrium or support strength. STEP volume roundtrip FAIL at unchanged <1e-9: product 6.338883501e-7, fixture 5.816603864e-9, complete 1.796649882e-7; audit exit2. The old −38.664901 µm dense gap, −4.241275 µm interior gap, 0.064760845339 mm³/side Skin-Rail overlap, and prior 24-cell/fresh-J failures remain.

All22 gates UNQUALIFIED; physical mass/inertia unknown; no accepted physical equilibrium, system release or Stage3. All seven bounded analysis runs are recorded with exit codes and reaped children in the cycle118 checkpoint. Next: `goal_primary_module_step_fidelity_and_root_m3_shoulder_load_distribution119`, first localize STEP volume drift without relaxing the threshold, then compute finite source-backed M3/shoulder load sharing. Full evidence: `stage12_integrated/validation/integrated/primary_cycle118_record/summary.json`.
