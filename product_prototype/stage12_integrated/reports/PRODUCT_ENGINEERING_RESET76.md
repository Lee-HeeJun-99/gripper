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
