"""Finite actual bolt BRep closest boundary with signed solid membership.
Handle cone-rim transitions against all actual collar/hex/socket faces, no
unbounded analytic cone continuation or invented compensating reactions.
"""
import sys,json,shutil
import numpy as np
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from build_stage1 import compound
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_IN
from OCP.TopoDS import TopoDS
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt

def boundary(shape):
 faces=[];it=TopExp_Explorer(shape,TopAbs_FACE)
 while it.More():faces.append(TopoDS.Face_s(it.Current()));it.Next()
 return compound(faces)

def closest(shape,shell,x):
 stop();p=gp_Pnt(*map(float,x));v=BRepBuilderAPI_MakeVertex(p).Vertex();d=BRepExtrema_DistShapeShape(v,shell);assert d.IsDone() and d.NbSolution()>0;q=d.PointOnShape2(1);qp=np.array([q.X(),q.Y(),q.Z()]);dist=float(d.Value());cl=BRepClass3d_SolidClassifier(shape,p,1e-10);sign=-1. if cl.State()==TopAbs_IN else 1.;normal=sign*(x-qp)/dist if dist>1e-10 else np.zeros(3);return sign*dist,normal,qp,str(d.SupportTypeShape2(1)),d.NbSolution()

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());cp=REPO/d['candidate_reference']['path'];cad=json.loads(cp.read_text());traces=json.loads((REPO/d['traces']['path']).read_text());rows=[q for q in traces if q['kind']=='cone'];results=[];rng=np.random.default_rng(982);origin=np.array([50.4,0,-97.5]);maxerror=0.;tested=0
 for y in [-9.5,9.5]:
  name='F0_TERMINAL_FLUSH_BOLT_'+str(y);refpart=cad['part_references'][name];assert ref(REPO/refpart['path'])==refpart;shape=read(REPO/refpart['path']);shell=boundary(shape);group=[q for q in rows if q['owner_center_y_mm']==y];outside=[q for q in group if not q['boundary_inside']];inside=[q for q in group if q['boundary_inside']];selected=outside+inside[::max(1,len(inside)//8)]
  for q in selected:
   x=np.array(q['point_mm']);gap,normal,near,support,num=closest(shape,shell,x);dx=rng.normal(size=3)*.05;dt=rng.normal(size=3)*.05;dr=rng.normal(size=3)*.002;F=normal;OF=-F;OM=-np.cross(x-origin,F);analytic=float(F@dx+OF@dt+OM@dr);err=None;steps=[]
   # Exclude unresolved proximity to zero/tied topology; retain every row.
   if abs(gap)>1e-7 and num==1:
    h=min(1e-4,abs(gap)/max(np.linalg.norm(dx-dt)+np.linalg.norm(x-origin)*np.linalg.norm(dr),1e-9)/8)
    def val(a):
     R=Rotation.from_rotvec(a*dr).as_matrix();xx=(x+a*dx-origin-a*dt)@R+origin;return closest(shape,shell,xx)[0]
    central=[(val(h/2**j)-val(-h/2**j))/(2*h/2**j) for j in range(3)];r4=[(4*central[j+1]-central[j])/3 for j in range(2)];estimate=(16*r4[1]-r4[0])/15;err=abs(estimate-analytic);maxerror=max(maxerror,err);tested+=1;steps=central
   results.append(dict(part=name,point_mm=x.tolist(),unbounded_cone_domain_inside=q['boundary_inside'],exact_signed_distance_mm=gap,closest_actual_boundary_mm=near.tolist(),support_type=support,equal_closest_solutions=num,material_gradient=normal.tolist(),owner_translation_gradient=OF.tolist(),owner_rotation_gradient=OM.tolist(),analytic=analytic,central=steps,virtual_work_error=err,penetration=bool(gap<-1e-9)))
 dump(out/'actual_head_traces.json',results);checks=dict(all_outside_analytic_cone_rows_requeried=sum(not q['unbounded_cone_domain_inside'] for q in results)==sum(not q['boundary_inside'] for q in rows),unique_finite_closestpoint_virtual_work=tested>0 and maxerror<1e-8,actual_bolt_no_penetration=all(not q['penetration'] for q in results));dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_BOLT_BREP_RIM_TRANSITIONS_NOT_EQUILIBRIUM',task_id='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98',candidate_reference=d['candidate_reference'],source=ref(src),producer=ref(out/'producer.py'),traces=ref(out/'actual_head_traces.json'),checks={k:bool(v) for k,v in checks.items()},queried_rows=len(results),outside_cone_rows=sum(not q['unbounded_cone_domain_inside'] for q in results),unique_virtual_work_tests=tested,max_virtual_work_error=maxerror,penetrating_rows=sum(q['penetration'] for q in results),signed_gap_range_mm=[min(q['exact_signed_distance_mm'] for q in results),max(q['exact_signed_distance_mm'] for q in results)],newly_qualified_system_gate_ids=[],new_equilibrium_solved=False,whole_system_release=False,limitations=['Actualfullboltboundary includes finitecone/collar/socket/shank. Signedsolidmembership andclosestpoint queriedfresh for currentmaterial+owner motion. Outsidecone is not silently released if anotheractualsurface is nearer.','Derivative assertion only for resolvednonzero/uniquesolutionrows awayfromtopology events. Exacttie/zero-distance cases retained without gradientcertification.','Signedpenetration is diagnostic on oldunsolvedlinearfield; no penalty stiffness/traction or pressure multiplier invented. No activeequilibrium/history/strength/globalenergy or22gatePASS.']));print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},rows=len(results),tested=tested,error=maxerror,penetration=sum(q['penetration'] for q in results))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
