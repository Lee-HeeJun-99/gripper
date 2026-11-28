"""Actual changed P1 Terminal fastener approaches and finite nominal 2AF drive corridor.
No thread-helical operation, commercial handle sweep or tolerance certification.
"""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds,overlap,common,export
from mechanisms_stage1 import hex_x
from OCP.BRepCheck import BRepCheck_Analyzer
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in D['part_references'].values());S={k:read(REPO/q['path']) for k,q in D['part_references'].items()};rows=[];tools=[]
def hits(shape,omit):
 bb=bounds(shape);ans=[]
 for name,part in S.items():
  assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
  if name in omit:continue
  if overlap(bb,bounds(part)):
   v=common(shape,part)
   if v>1e-8:ans.append(dict(part_ID=name,common_mm3=v))
 return ans
for y in [-9.5,9.5]:
 for kind,direction in [('BOLT',-1),('NUT',1)]:
  name=f'F0_TERMINAL_FLUSH_{kind}_{y}'
  for dx in [20,5,1,.2,0]:rows.append(dict(part_ID=name,translation_mm=[direction*dx,0,0],scope='Axial envelope approach to nominal installed seat; nut thread operation not modeled',interferences=hits(translate(S[name],direction*dx,0,0),[name])))
 tool=hex_x(2.,18.,30.1,y,-88);export(tool,out/('HEX_2AF_'+str(y)));tools.append(dict(Y_mm=y,AF_mm=2.,end_X_mm=48.1,length_mm=30.1,source_socket_contract=ref(S1/'scripts/mechanisms_stage1.py'),STEP=ref(out/('HEX_2AF_'+str(y)+'.step')),valid=bool(BRepCheck_Analyzer(tool).IsValid())))
 for dx in [20,5,1,.2,0]:rows.append(dict(part_ID='NOMINAL_2AF_STRAIGHT_DRIVER_'+str(y),translation_mm=[-dx,0,0],scope='Finite straight shaft-to-existing-socket coupling only; full commercial key/handle absent',interferences=hits(translate(tool,-dx,0,0),[])))
checks=dict(all_actual_part_hashes=True,nominal_fastener_approach_clear=all(not r['interferences'] for r in rows if not r['part_ID'].startswith('NOMINAL')),nominal_2AF_finite_corridor_clear=all(not r['interferences'] for r in rows if r['part_ID'].startswith('NOMINAL')),finite_tool_valid=all(r['valid'] for r in tools))
dump(out/'summary.json',dict(status='ACTUAL_P1_RIBBED_TERMINAL_HARDWARE_APPROACH_AND_NOMINAL_2AF_CORRIDOR_NOT_FULL_ASSEMBLY_RELEASE',task_id='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),rows=rows,tools=tools,checks=checks,sampled_poses=len(rows),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual source-dimensional installed M3x12 countersunk and thin-nut CAD envelopes, not explicit helical flanks/runout or thread engagement forces. Axial approach is packaging evidence only.','2AF finite30.1mm straight probe matches existing socket contract; zero nominal fit allowance, no guaranteed tolerance/torque capacity or source-backed complete commercial key/handle.','Discrete approaches supplement10splitTerminal insertion poses; no continuousCCD/fullassembly/Stage1/cutterradius/preload/locking certification.']))
print(json.dumps(dict(checks=checks,sampled_poses=len(rows),hits=[r for r in rows if r['interferences']])),flush=True);sys.exit(0 if all(checks.values()) else 2)
