"""Actual new integral bar/source R.35 tool finish-envelope checks, not CAM release."""
import sys,json,shutil,math
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,fuse,common,export,volume,solid_count
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
from OCP.gp import gp_Pnt
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN,TopAbs_OUT
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_crossbar96d/definition.json';d=json.loads(cp.read_text());part=REPO/d['part_references']['F0_TERMINAL_FRONT']['path'];assert ref(part)==d['part_references']['F0_TERMINAL_FRONT'];s=read(part);sp=S1/'config/RECEIVER_CUTTER_SOURCE.json';source=json.loads(sp.read_text());assert source['radius_mm']==.35 and source['neck_diameter_mm']==.66 and source['under_neck_length_mm']==4 and source['shank_diameter_mm']==4;rows=[];tools=[]
 for y in [0.,-5.,5.,-5.55,5.55]:
  for angle in [0.,.2735,math.pi/2,math.pi,3*math.pi/2]:
   stop();normal=np.array([math.cos(angle),0,math.sin(angle)]);p=np.array([48.5,y,-84.5])+.5*normal;inside=BRepClass3d_SolidClassifier(s,gp_Pnt(*(p-1e-5*normal)),1e-8).State()==TopAbs_IN;outside=BRepClass3d_SolidClassifier(s,gp_Pnt(*(p+1e-5*normal)),1e-8).State()==TopAbs_OUT
   if not(inside and outside):rows.append(dict(Y_mm=y,angle_rad=angle,actual_surface=False,skip_reason='Not actual exposed cylindrical surface; no manufactured-surface claim'));continue
   center=p+.35*normal;ball=BRepPrimAPI_MakeSphere(gp_Pnt(*center),.35).Shape();neck=cyl(.33,tuple(center+.15*normal),3.5,tuple(normal));shank=cyl(2.,tuple(center+3.65*normal),41.,tuple(normal));tool=fuse(fuse(ball,neck),shank);hits={k:common(s,t) for k,t in [('ball',ball),('neck',neck),('shank',shank)]};rows.append(dict(Y_mm=y,angle_rad=angle,actual_surface=True,contact_point_mm=p.tolist(),tool_axis=normal.tolist(),intersection_mm3=hits,clear=all(v<=1e-8 for v in hits.values()),valid_tool=bool(BRepCheck_Analyzer(tool).IsValid() and solid_count(tool)==1)))
   if (y==0 and abs(angle-.2735)<1e-8) or (y==5.55 and abs(angle-math.pi)<1e-8):
    label='CENTER' if y==0 else 'NEAR_ROOT';export(tool,out/label);tools.append(ref(out/(label+'.step')))
 failures=[q for q in rows if q.get('actual_surface') and not q['clear']];ballfail=[q for q in failures if q['intersection_mm3']['ball']>1e-8];dump(out/'rows.json',rows)
 dump(out/'summary.json',dict(status='ACTUAL_P1_CONTINUOUS_BAR_SELECTED_SOURCE_CUTTER_APPROACH_SCREEN_NOT_CAM_RELEASE',task_id=d['task_id'],candidate_reference=ref(cp),producer=ref(out/'producer.py'),part=ref(part),source=ref(sp),rows=ref(out/'rows.json'),tools=tools,actual_surface_poses=sum(q['actual_surface'] for q in rows),failed_poses=len(failures),sphere_gouge_poses=len(ballfail),all_sampled_tool_approaches_clear=not failures,checks=dict(actual_candidate_and_tool_source=True,only_exposed_surface_tested=True,all_source_tool_solids_valid=all(q.get('valid_tool',True) for q in rows)),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Source MRB230R.35 dimensions reused; sphere/neck/shank transitions are explicit conservative envelopes, no manufacturer 3D tool/holder/runout/tolerance or actual shop capability.','Independent radial indexed approaches at25actual surface poses, not continuous CAM/fullassembly or an assertion all manufacturing processes are impossible. Part machined separately, no artificial product load clamp.','Ball gouge near actualbar/earroot specifically rejects this R.35 finish contact and sharpjoin; resolve real rootblend/radius or source-backed alternative process, then newCAD/mesh/clearance before Stage1credit. Holder/longreach not assumed.']))
 print(json.dumps(dict(actual_surface_poses=sum(q['actual_surface'] for q in rows),failures=len(failures),sphere_gouges=len(ballfail),examples=failures[:3])),flush=True);return 0 if not failures else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
