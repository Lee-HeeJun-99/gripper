"""Actual rounded P1 material-gap witnesses, retained without threshold relaxation."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import m,t,interface,captured_interface,stop
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/sys.argv[2]/'cases.json';row=json.loads(src.read_text())[0];n=row['mesh'];v=np.array(row['state']);m.EXTRA_POINTS=row['extra_contact_stations_m'];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None,100);order=sorted((i for i,l in enumerate(labels) if l[0]=='interface'),key=lambda i:g[i]);witness=[]
for i in order[:20]:
 stop();s=labels[i][1];a=interface(v,n,s);b=captured_interface(v,n,s);witness.append(dict(station_m=s,gap_m=float(g[i]),free_Rail_station_m=a[3],free_stationarity=a[2],capture_station_m=b[3],capture_gap_m=b[0],capture_stationarity=b[2]))
dump(out/'summary.json',dict(status='ACTUAL_P1_ROUNDED_GUARD_BRANCH_MATERIAL_GAP_FAIL_WITNESSES',task_id='goal_primary_gusset92a_finite_contact_land_CAD_and_objective_load_path96',candidate_reference=ref(ROOT/'cad/exports/primaryP1_roundland96a/definition.json'),producer=ref(out/'producer.py'),source=ref(src),witnesses=witness,gap_criterion_m=-1e-9,minimum_interface_gap_m=float(g[order[0]]),gap_pass=bool(g[order[0]]>=-1e-9),newly_qualified_system_gate_ids=[],whole_system_release=False));print(json.dumps(witness[:4]),flush=True)
