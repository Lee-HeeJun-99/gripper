"""Existing scipy HiGHS rigid unilateral contact on actual P1 nested cylinders.
All six radial translation/axial tilt variables are free. No fixed shaft DOF,
centroid pressure assumption, friction clamp, or fictitious cancelling reaction.
Zero tilt solutions permit an exact cylinder geometry check; pressure is nonunique.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
TASK='goal_primary_relief97a_seated_shaft_finite_hardware_re_equilibrium_and_drive99'

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());probe=ROOT/'validation/integrated/primaryP1_shaftprobe99/summary.json';P={r['part']:r for r in json.loads(probe.read_text())['parts']}
 def cyl(k,r):
  return [f for f in P[k]['cylinders'] if abs(f['radius_mm']-r)<1e-9 and abs(f['axis'][1])>1-1e-10 and np.linalg.norm(np.array(f['location_mm'])[[0,2]]-[43,-92])<1e-9]
 front=cyl('F0_TERMINAL_FRONT',1.1);assert len(front)==2
 shaft=cyl('F0_SWIVEL_AXLE',1.);inner=cyl('F0_SWIVEL_SLEEVE',1.01);outer=cyl('F0_SWIVEL_SLEEVE',1.5);swivel=cyl('F0_SWIVEL_LOWER',1.52)+cyl('F0_SWIVEL_UPPER',1.52);assert len(inner)==len(outer)==1 and len(swivel)==2
 ylands=sorted([[f['bounds_mm'][1],f['bounds_mm'][4]] for f in front]);ysleeve=[inner[0]['bounds_mm'][1],inner[0]['bounds_mm'][4]];yswivel=[min(f['bounds_mm'][1] for f in swivel),max(f['bounds_mm'][4] for f in swivel)];clear=[front[0]['radius_mm']-1,inner[0]['radius_mm']-1,swivel[0]['radius_mm']-outer[0]['radius_mm']]
 A=[];b=[];labels=[]
 def add(kind,owner,child,ys,c):
  for y in sorted(set(ys)):
   for sign in [-1,1]:
    row=np.zeros(6);row[2*child:2*child+2]=[sign,sign*y]
    if owner is not None:row[2*owner:2*owner+2]-=[sign,sign*y]
    A.append(row);b.append(c);labels.append(dict(interface=kind,owner=owner,child=child,y_mm=y,sign=sign,clearance_mm=c))
 add('Front_to_shaft',None,0,sum(ylands,[]),clear[0]);add('shaft_to_sleeve',0,1,ysleeve,clear[1]);add('sleeve_to_swivel',1,2,yswivel,clear[2]);A=np.array(A);b=np.array(b)
 src=ROOT/'validation/integrated'/source/'cases.json';row=json.loads(src.read_text())[0];T=row['tension_N'];d=np.array(row['actual_swivel_shift_XZ_m'])/.00013;direction=np.array([d[0],0,d[1]]);trials=[]
 for eccentric in [0.,-1.,1.,-2.,2.]:
  stop();f=np.zeros(6);f[4]=T;f[5]=T*eccentric;sol=linprog(-f,A_ub=A,b_ub=b,bounds=[(None,None)]*6,method='highs');assert sol.success
  x=sol.x;lam=-sol.ineqlin.marginals;gap=b-A@x;res=A.T@lam-f
  # Independent physical forces and moments at actual shaft/sleeve radii.
  wrenches=np.zeros((3,6));wrenches[2,:3]+=T*direction;wrenches[2,3:]+=np.cross([43,eccentric,-92],T*direction);contacts=[]
  radii=[1.,-1.01,-1.52];surface_errors=[]
  for L,ell,g in zip(labels,lam,gap):
   child=L['child'];owner=L['owner'];sgn=L['sign'];y=L['y_mm'];cc=np.array([43.,y,-92.])+direction*(x[2*child]+x[2*child+1]*y);p=cc+sgn*radii[child]*direction;fc=-ell*sgn*direction;wrenches[child,:3]+=fc;wrenches[child,3:]+=np.cross(p,fc)
   if owner is not None:wrenches[owner,:3]-=fc;wrenches[owner,3:]-=np.cross(p,fc)
   
   if ell>1e-9:
    oc=np.array([43.,y,-92.])+(direction*(x[2*owner]+x[2*owner+1]*y) if owner is not None else np.zeros(3));surface_errors.append(max(abs(np.linalg.norm((p-cc)[[0,2]])-[1.,1.01,1.52][child]),abs(np.linalg.norm((p-oc)[[0,2]])-[1.1,1.,1.5][child])))
   contacts.append(dict(**L,multiplier_N=float(ell),gap_mm=float(g),point_mm=p.tolist(),child_force_N=fc.tolist()))
  rng=np.random.default_rng(99);dx=rng.normal(size=6);virtual=float(lam@(A@dx)-f@dx)
  checks=dict(actual_two_cylinder_surface_points=max(surface_errors,default=0.)<1e-9,primal_gap=float(gap.min())>=-1e-9,nonnegative=float(lam.min())>=-1e-8,complementarity=float(abs(gap*lam).max())<1e-8,stationarity=float(abs(res).max())<1e-8,independent_each_body_six_wrench=float(abs(wrenches).max())<1e-8,virtual_work=abs(virtual)<1e-8,zero_tilt_exact_cylinders=float(abs(x[1::2]).max())<1e-10,nested_clearance_sum=abs(x[4]-sum(clear))<1e-9)
  trials.append(dict(actual_cable_eccentricity=(eccentric==0),eccentricity_mm=eccentric,translation_mm=x[::2].tolist(),tilt_rad=x[1::2].tolist(),force_N=T,checks={k:bool(v) for k,v in checks.items()},each_body_six_wrench_N_Nmm=wrenches.tolist(),stationarity=res.tolist(),virtual_work_Nmm=virtual,contacts=contacts,pressure_unique=False))
 dump(out/'contacts.json',trials);np.savez_compressed(out/'operators.npz',A=A,b=b)
 checks=dict(all_trials=all(all(q['checks'].values()) for q in trials),actual_clearances_match_rod=abs(sum(clear)-.13)<1e-10,all_actual_ylands_straddle_cable=ylands[0][1]<0<ylands[1][0],actual_sleeve_covers_swivel=ysleeve[0]<=yswivel[0] and ysleeve[1]>=yswivel[1])
 dump(out/'summary.json',dict(status='ACTUAL_P1_NESTED_FINITE_CYLINDER_CONTACT_SIX_FREE_TRANSLATION_TILT_VARIABLES_NOT_PRESSURE_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),surface_receipt=ref(probe),rod_source=ref(src),front_lands_Y_mm=ylands,sleeve_inner_Y_mm=ysleeve,swivel_bore_Y_mm=yswivel,radial_clearances_mm=clear,total_swivel_travel_mm=sum(clear),checks=checks,contacts=ref(out/'contacts.json'),operators=ref(out/'operators.npz'),current_actual_case=trials[0],conditional_cable_force_N=T,physical_fixed_DOF=0,normal_pressure_unique=False,physical_mass_inertia=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Exact radius/axial bounds read from current STEP; unilateral normal release/reactivation and both axial tilt freedoms in the applied radial plane. Three translational plus three tilt unknowns. Orthogonal unloaded plane/axial retention/spin/friction are not solved.','Rigid coaxial radial plane model: all optimum tilts zero so exact cylinder contact applies. Opposite sign rows retained; no ideal zero-clearance ties, centroid support choice or residual cancellation.','HiGHS selects one admissible nonunique pressure measure on endpoint rows; do not interpret it as elastic pressure or actual per-land measured reaction. Total transmitted load and pose are determined; pressure distribution is not.','No shaft/sleeve/Front compliance, retained axial clamp, stress allowable, preload, dynamics or full objective Frame/rod equilibrium. Original mesh/time/energy/22 gates remain.']))
 print(json.dumps(dict(checks=checks,clearance_mm=clear,nominal=trials[0]['translation_mm'],tilt=trials[0]['tilt_rad'],T=T)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
