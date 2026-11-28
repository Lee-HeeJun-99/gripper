"""Independent exact STEP face-overlap oracle for moving mesh domains.
Circle polygon refinement is not a substitute for material boundary convergence.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
import primary_material_nut98 as material
planes=material.planes;evaluate=material.evaluate
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate
from primary_anchor_contact38 import common_faces,surface_moment

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());back=read(REPO/D['part_references']['F0_TERMINAL_BACK']['path']);rows=[]
 for srctag in ['primaryP1_reliefframe97_h1c25','primaryP1_reliefframe97_h05c25']:
  src=ROOT/'validation/integrated'/srctag/'summary.json';d=json.loads(src.read_text());f=np.load(REPO/d['field']['path']);X=f['points_1_mm'];tri=f['boundary_triangles_1'];tri=tri[np.all(abs(X[tri,0]-54)<1e-7,axis=1)];material.PREPARED=material.prepare(X,tri,material.circles(back));bolts=json.loads((REPO/d['bolt_ports']['path']).read_text())
  for bolt in bolts:
   y=bolt['y_mm'];nut=read(REPO/bolt['actual_nut_STEP']['path']);outer,hole=planes(bolt['hull_YZ_mm'],y,256,'circumscribed')
   for shift in [0.,.05,.5,2.]:
    stop();faces=common_faces(translate(nut,0,shift,0),back,0,54.);exact=sum(surface_moment(face)[0] for face in faces);v,g,area,ag,num=evaluate(X-[0,shift,0],tri,outer,hole);rows.append(dict(source=ref(src),body_mesh_mm=d['h_mm'],y_mm=y,owner_shift_Y_mm=shift,exact_STEP_shared_area_mm2=exact,mesh_domain_area_mm2=area,relative_area_error=(area-exact)/exact if exact>0 else None))
 dump(out/'exact_overlap_comparison.json',rows);checks=dict(reference_exact_overlap=all(abs(q['relative_area_error'])<.01 for q in rows if q['owner_shift_Y_mm']==0),all_moving_domains_under_original_1percent=all(abs(q['relative_area_error'])<.01 for q in rows));dump(out/'summary.json',dict(status='ACTUAL_P1_MOVING_NUT_EXACT_STEP_OVERLAP_ORACLE_NOT_RELEASE',task_id='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),comparison=ref(out/'exact_overlap_comparison.json'),checks=checks,max_relative_area_error=max(abs(q['relative_area_error']) for q in rows),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Exact nominal actualBack/nutBRep area under prescribed ownerYmotion independently checks clipped meshdomains; not deformedBRep or solvedcontacttrajectory.','Actual Back1.7materialcircle is now independently clipped before movingnut1.5bore. Any mismatch remainsFAIL and must be resolved with actualmaterialboundaryrepresentation, not changing1percent.','No wholeFrontBackbodymesh/time/forceequilibrium/physicalpressure/retainedclamp/globalenergy/strength qualification.']));print(json.dumps(dict(checks=checks,maxerror=max(abs(q['relative_area_error']) for q in rows),rows=rows)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
