"""Actual guard solid, mass geometry, material connection and support bound.
No source allowable, physical mass, strength or whole assembly release claim.
"""
import sys,json,shutil
from pathlib import Path
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,common,box,solid_count,volume
from OCP.BRepCheck import BRepCheck_Analyzer
from primary_motor_bearing_wrenches import faces
from primary_anchor_contact38 import surface_moment

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());old=json.loads((REPO/d['parent']['path']).read_text())
 assert all(sha(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values())
 front=read(REPO/d['part_references']['F0_TERMINAL_FRONT']['path']);ancestor=read(REPO/old['part_references']['F0_TERMINAL_FRONT']['path']);sections=[];face_rows=[]
 for f in faces(front,0,28):
  a,c,cov=surface_moment(f)
  if abs(c[0]-28)<1e-7:face_rows.append(dict(area_mm2=float(a),centroid_mm=c.tolist(),bounds_mm=bounds(f)))
 for y in [-5.5,3.5]:
  h=.001;slab=box(39.9995,y,-94,h,2,3);area=common(front,slab)/h;old_area=common(ancestor,box(40,y,-94,h,2,3))/h
  sections.append(dict(y_mm=y,normal_section_X_mm=40,actual_guard_section_mm2=area,original_land_section_mm2=old_area,geometric_connection=True,physical_pressure=None,nominal_rectangular_Iy_mm4=2*3**3/12,source_allowable_MPa=None))
 support=[]
 for k,r in d['part_references'].items():
  if not k.startswith(('F0_TERMINAL','F0_SWIVEL','F0_TIP_FACTORY')) or k=='F0_TERMINAL_FRONT':continue
  b=bounds(read(REPO/r['path']));dx=b[0]-28;dz=b[2]+104
  support.append(dict(part_ID=k,STEP=r,actual_rest_bounds_mm=b,delta_min_X_mm=dx,delta_min_Z_mm=dz,all_positive_rotation_0_to_90deg_behind_guard=bool(dx>=-1e-7 and dz>=-1e-7),conservative_minimum_X_clearance_mm=float(min(dx,dz))))
 checks=dict(actual_front_valid_single=bool(BRepCheck_Analyzer(front).IsValid() and solid_count(front)==1),two_actual_contact_faces=len(face_rows)==2 and all(abs(q['area_mm2']-26)<1e-7 for q in face_rows),both_6mm2_original_land_connections=all(abs(q['actual_guard_section_mm2']-6)<1e-6 and abs(q['original_land_section_mm2']-6)<1e-6 for q in sections),rigid_terminal_swivel_shielded_0to90=all(q['all_positive_rotation_0_to_90deg_behind_guard'] for q in support),unchanged89partSTEP=sum(d['part_references'][k]==r for k,r in old['part_references'].items())==89)
 dump(out/'summary.json',dict(status='ACTUAL_GUARD_GEOMETRY_AND_SUPPORT_BOUND_LOCAL_PASS_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_GUARD_GEOMETRY_OR_SUPPORT_BOUND_FAIL',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),dependencies=[ref(Path(p)) for p in [S1/'scripts/incremental_stage1.py',ROOT/'scripts/primary_anchor_contact38.py',ROOT/'scripts/primary_motor_bearing_wrenches.py']],checks=checks,contact_faces=face_rows,material_sections=sections,support_bound=support,support_bound_derivation='Common rigid translation cancels. For any point in each savedBRep restbounds, xrot - guard_lowcorner_xrot >= (xmin-28)cos(theta)+(zmin+104)sin(theta). Nonnegativecoefficients proveguardlowcorner is at leastasfar inwardforALLtheta in[0,pi/2]. ThisprovesonlyrigidTerminal/swivel shielding,not wholeFinger/object/fixtureclearance.',added_geometric_volume_mm3=volume(front)-volume(ancestor),physical_mass_kg=None,physical_inertia_kg_m2=None,accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['6mm2 attachments and12mmcantilevers need actualnotch/root/compliance/strength/source-minimum/manufacturing qualification; no materialrating or stressmargin claimed.','Negative tiprotation is outside the supportbound and remains rejected;noedgepressure/contactfrictioncertificate.','OriginalCartridge/PETchannel/frontfastenersretained;sampledassembly audit separate.','Fixedfixture/Root/material/1percentmesh/.1percenttime/globalenergy/protectedpeak/final3Finger remainopen.']))
 print(json.dumps(dict(checks=checks,faces=face_rows,sections=sections)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1],sys.argv[2]))
