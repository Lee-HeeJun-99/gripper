"""Actual finite spool obstacle behind whole cable contact-model limitation."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from primary_module_design import tr
from primary_drum_contact112c import CP,TASK
from primary_islands92c import stop
from incremental_stage1 import read,volume,bounds,export
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());rows=[]
for tag in ['primaryP1_drumwire112_72slip','primaryP1_smoothwire112c']:
 src=ROOT/'cad/exports'/tag;b=json.loads((src/'summary.json').read_text());rr=np.array(b['rotor_R']);C=np.array([0.,0,20.]);wire=read(REPO/b['complete_wire']['path']);source=D['part_references']['F0_SPOOL'];spool=tr(read(REPO/source['path']),rr,C-rr@C);hit=BRepAlgoAPI_Common(wire,spool).Shape();v=volume(hit);row=dict(wire=ref(src/'summary.json'),source_actual_spool=source,rotor_R=rr.tolist(),common_mm3=v,unchanged_intersection_limit_mm3=1e-8,clear=v<=1e-8)
 if v>1e-8:
  export(hit,out/(tag+'_INTERSECTION'));local=tr(hit,rr.T,C-rr.T@C);row.update(intersection_CAD=ref(out/(tag+'_INTERSECTION.step')),world_bounds_mm=bounds(hit),spool_local_bounds_mm=bounds(local),infinite_cylinder_is_not_complete_actual_spool_contact=True)
 rows.append(row)
dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_SPOOL_WHOLE_WIRE_OBSTACLE_CHECK_NOT_CYLINDER_ONLY_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),rows=rows,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Exact completewire/spool common on actualrotorpose. No sourceCADtrim or floorchange performed, failedintersectionremains.','The infinitefloorcylinder used by mechanics does not include realfinitegroove/pocketwalls. BRep interpolation/conditionalwiregeometry also unqualified, so intersection alone is not proof of a uniquephysicalcause.','Need sameP1 finite groove/contact ownership and source-backed termination/strength, not a fictitiousclamp/couple or removal of actualfloor.']))
print(json.dumps(rows),flush=True)
