"""Independent fixed material gap virtual-work derivative on actual P1 seed.
Original physical geometry and residual thresholds remain; no release inference.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_guide_finite_rod114 import old,m,t,CP,stop
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');source=ROOT/'validation/integrated'/sys.argv[2]/'cases.json';r=json.loads(source.read_text())[0];v=np.array(r['state']);n=r['mesh'];D=json.loads(CP.read_text());assert all(ref(REPO[a['path']])==a for a in D['part_references'].values());rng=np.random.default_rng(115);records=[]
for station in [.0765,.07747225,.0785,.0805,.08264172,.0845,.0859]:
 g,J,ds,sr=old.interface(v,n,station)
 for k in range(3):
  d=rng.normal(size=len(v));d/=np.linalg.norm(d);h=1e-6
  numeric=(old.interface(v+h*d,n,station)[0]-old.interface(v-h*d,n,station)[0])/(2*h);analytic=J@d
  records.append(dict(material_station_m=station,rail_projection_m=float(sr),gap_m=g,direction=k,analytic_gap_variation_m=float(analytic),central_gap_variation_m=float(numeric),error_m=float(abs(numeric-analytic))))
maximum=max(a['error_m'] for a in records);dump(out/'summary.json',dict(status='ACTUAL107PART_FIXED_MATERIAL_CONTACT_PULLBACK_AUDIT_NOT_RELEASE',task_id='goal_primary_guide113e_finite_cable_material_owned_contact_interval_and_full_load_path115',candidate_reference=ref(CP),source=ref(source),producer=ref(out/'producer.py'),source_identities_verified=107,derivative_records=records,maximum_directional_error_m=maximum,checks=dict(all107source_identity=True,paired_fixed_material_pullback=maximum<1e-9),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Paired local gap derivative at actual source geometry only; does not certify contact solution, cell or Beam convergence, physical rope or global energy.']))
print(json.dumps(dict(maximum_directional_error_m=maximum,checks=maximum<1e-9)),flush=True)
