"""Source R.35 indexed tool orientation alternatives at actual P1 exposed bar."""
import sys,json,shutil,math
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,fuse,common,export,solid_count
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
from OCP.gp import gp_Pnt
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';d=json.loads(cp.read_text());part=REPO/d['part_references']['F0_TERMINAL_FRONT']['path'];assert ref(part)==d['part_references']['F0_TERMINAL_FRONT'];s=read(part);source=S1/'config/RECEIVER_CUTTER_SOURCE.json';a=json.loads(source.read_text());assert a['radius_mm']==.35 and a['neck_diameter_mm']==.66 and a['under_neck_length_mm']==4 and a['shank_diameter_mm']==4
 src=ROOT/'validation/integrated/primaryP1_relieftool97/rows.json'
 from OCP.BRepClass3d import BRepClass3d_SolidClassifier
 from OCP.TopAbs import TopAbs_IN,TopAbs_OUT
 rows=[];skipped=[]
 for y in [-5.55,5.55]:
  for phi in [0.,.2735,math.pi/2,math.pi,3*math.pi/2]:
   radial=np.array([math.cos(phi),0,math.sin(phi)])
   for meridian in [math.pi/3,2*math.pi/3,math.pi,4*math.pi/3,5*math.pi/3]:
    normal=-math.cos(meridian)*radial-np.array([0,math.sin(meridian),0]);p=np.array([48.5,y,-84.5])+(.85+.35*math.cos(meridian))*radial+np.array([0,.35*math.sin(meridian),0]);inside=BRepClass3d_SolidClassifier(s,gp_Pnt(*(p-1e-5*normal)),1e-8).State()==TopAbs_IN;outside=BRepClass3d_SolidClassifier(s,gp_Pnt(*(p+1e-5*normal)),1e-8).State()==TopAbs_OUT
    row=dict(actual_surface=inside and outside,clear=False,Y_mm=y,angle_rad=phi,meridian_rad=meridian,contact_point_mm=p.tolist(),tool_axis=normal.tolist())
    (rows if row['actual_surface'] else skipped).append(row)
 dump(out/'actual_surface_inputs.json',rows);dump(out/'nonexposed_inputs.json',skipped);result=[];attempts=[];tools=[]
 for index,row in enumerate(rows):
  stop()
  if not row['actual_surface']:continue
  if row['clear']:result.append(dict(pose=index,clear=True,source_radial_pose=True,selected_axis=row['tool_axis']));continue
  p=np.array(row['contact_point_mm']);normal=np.array(row['tool_axis']);t0=np.cross(normal,[0.,1.,0.]);t0=t0/np.linalg.norm(t0);t1=np.cross(normal,t0);center=p+.35*normal;ball=BRepPrimAPI_MakeSphere(gp_Pnt(*center),.35).Shape();ballhit=common(s,ball);selected=None
  for angle in [0,30,45,60]:
   for tangent in [(a*t0+b*t1)/np.sqrt(2) for a,b in [(1,1),(1,-1),(-1,1),(-1,-1)]]+[t0,-t0,t1,-t1]:
    stop();axis=math.cos(math.radians(angle))*normal+math.sin(math.radians(angle))*tangent;neck=cyl(.33,tuple(center+.15*axis),3.5,tuple(axis));shank=cyl(2.,tuple(center+3.65*axis),41.,tuple(axis));nh=common(s,neck);sh=common(s,shank);q=dict(pose=index,tilt_deg=angle,axis=axis.tolist(),intersection_mm3=dict(ball=ballhit,neck=nh,shank=sh),clear=max(ballhit,nh,sh)<=1e-8);attempts.append(q)
    if q['clear']:
     tool=fuse(fuse(ball,neck),shank);q['valid_single_tool']=bool(BRepCheck_Analyzer(tool).IsValid() and solid_count(tool)==1);export(tool,out/('TOOL_'+str(index)));tools.append(ref(out/('TOOL_'+str(index)+'.step')));selected=q;break
   if selected:break
  result.append(dict(pose=index,Y_mm=row['Y_mm'],angle_rad=row['angle_rad'],clear=selected is not None,selected=selected))
 dump(out/'attempts.json',attempts);dump(out/'poses.json',result);failed=[q for q in result if not q['clear']];dump(out/'summary.json',dict(status='ACTUAL_P1_INDEXED_SOURCE_TOOL_ORIENTATION_ALTERNATIVES_NOT_CAM_RELEASE',task_id=d['task_id'],candidate_reference=ref(cp),producer=ref(out/'producer.py'),source=ref(source),part=ref(part),radial_result=ref(src),attempts=ref(out/'attempts.json'),poses=ref(out/'poses.json'),tools=tools,actual_surface_poses=len(result),failed_poses=len(failed),checks=dict(all_actual_runout_samples_have_clear_orientation=len(result)>0 and not failed,source_dimensions_checked=True),whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Discrete source-sized conservative ball/neck/shank envelopes; no continuous sweep/holder/runout/actual CAM or machining certification.','Tool tilt changes axis only, spherical cutting contact center stays on actual R.5 support normal. Every attempted failure preserved.','Actual torus surfaces selected by two-sided solid classifier, original bar covered separately; finite samples are not full surface/CAM certification.']))
 print(json.dumps(dict(poses=len(result),failures=failed,selected=[q for q in result if q.get('selected')])),flush=True);return 2 if failed else 0
if __name__=='__main__':sys.exit(main(sys.argv[1]))
