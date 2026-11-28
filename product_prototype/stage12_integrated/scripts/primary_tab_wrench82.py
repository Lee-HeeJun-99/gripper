"""Actual finite tab seats: geometric normal wrench span, not force capacity.
No friction/preload inferred. All faces must be independently positive-area.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values());parts={k:read(REPO/d['part_references'][k]['path']) for k in ['F0_RAIL_L','F0_RAIL_R','F0_TERMINAL_FRONT','F0_TERMINAL_BACK']};rows=[];W=[];origin=np.array([50.4,0,-97.5])
 # Directions ON the Rail: opposing X, positive upper/lower Z stops and
 # inward outer Y stops. Clip outboard tab to retain full finite face limits.
 for k,y,outer,ysign in [('F0_RAIL_L',-10.5,-10.5,1),('F0_RAIL_R',7.3,10.5,-1)]:
  rail=BRepAlgoAPI_Common(parts[k],box(50.2,y,-100,.4,3.2,5)).Shape()
  for terminal in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']:
   for axis,plane,normal in [(0,50.3,[1,0,0]),(0,50.5,[-1,0,0]),(1,outer,[0,ysign,0]),(2,-100,[0,0,1]),(2,-95,[0,0,-1])]:
    patches=[]
    for f in common_faces(rail,parts[terminal],axis,plane):
     area,c,cov=surface_moment(f);bb=np.array(bounds(f));patches.append(dict(area_mm2=float(area),centroid_mm=c.tolist(),bounds_mm=bb.tolist()))
     # Positive pressure may act anywhere on face: vertices of bounding
     # rectangle are exact here only if actual area fills that rectangle.
     other=[a for a in range(3) if a!=axis];assert abs(np.prod(bb[3:][other]-bb[:3][other])-area)<1e-6
     for a in [bb[other[0]],bb[other[0]+3]]:
      for b in [bb[other[1]],bb[other[1]+3]]:
       point=c.copy();point[other]=[a,b];n=np.array(normal);W.append(np.r_[n,np.cross(point-origin,n)/10])
    rows.append(dict(Rail=k,Terminal=terminal,axis=axis,plane_mm=plane,normal_on_Rail=normal,area_mm2=sum(q['area_mm2'] for q in patches),patches=patches))
 W=np.array(W).T;tests=[]
 for j in range(6):
  for sign in [-1,1]:
   target=np.zeros(6);target[j]=sign;fit=linprog(np.ones(W.shape[1]),A_eq=W,b_eq=target,bounds=(0,None),method='highs');err=float(abs(W@fit.x-target).max()) if fit.success else None;tests.append(dict(axis=j,sign=sign,normal_cone_feasible=bool(fit.success and err<1e-8),residual=err,total_normal_force_N=float(fit.x.sum()) if fit.success else None,unit='1N force or10Nmm moment'))
 dump(out/'summary.json',dict(status='ACTUAL_TAB_FINITE_FACE_NORMAL_WRENCH_GEOMETRY_ONLY',task_id='goal_primary_shoulders80d_exact_corner_and_structural_transfer82',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),dependencies=[ref(ROOT/'scripts/primary_anchor_contact38.py'),ref(S1/'scripts/incremental_stage1.py')],rows=rows,normal_wrench_matrix_rank=int(np.linalg.matrix_rank(W)),normal_cone_tests=tests,normal_cone_all12=all(q['normal_cone_feasible'] for q in tests),force_capacity_N=None,friction=None,preload=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Normals on explicitly clipped planar actual tab faces only, nominalgeometry. Unit normalcone feasibility and matrixrank are different from measurednormal limits, capacity, actualloads or gripper closure.','Boundingcorner wrench construction is restricted to rectangular faces verified by exact area. No actualcorner pressure or stress certified.','Clearance/tolerance/elastic tab lips/source minima/fastener/preload and all22 gates remain.']))
 print(json.dumps(dict(rank=int(np.linalg.matrix_rank(W)),feasible=sum(q['normal_cone_feasible'] for q in tests),areas=[q['area_mm2'] for q in rows])));return 0
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
