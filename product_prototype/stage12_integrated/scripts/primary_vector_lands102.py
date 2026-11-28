"""Actual finite-Y carrier unilateral radial support contrast under fresh free-swivel loads.
Existing scipy constrained optimization,12 translation/tilt variables, fixed rod pose.
Endpoint centerline model is a small-tilt contrast, NOT exact tilted-cylinder contact.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import minimize,nnls
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
from primary_module_design import Ry,route
from primary_tabs_independent80 import independent

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/source/'cases.json';s=json.loads(src.read_text())[0];from primary_free_swivel102 import groups,W,geometry
 v=np.array(s['state']);n=s['mesh'];y=np.array(s['free_swivel_unknowns']);q,acc,P,JP,E,JE,de,di,free=geometry(v,n,y);R=Ry(q[0][0][-1]);R2=q[2];Fg=s['tension_N']*di
 # Local radial force and first Y moment for each actual body's forces.
 force=np.zeros((3,2));first=np.zeros((3,2));wrench=np.zeros((3,6));
 for i,key in enumerate(['axle','sleeve','swivel']):
  for r in groups[key]:
   f=np.array([0.,0,-r['conditional_mass_kg']*9.80665]);fl=(R.T@f)[[0,2]];force[i]+=fl;first[i]+=r['centroid_mm'][1]*fl
  if key=='swivel':force[i]+=R2.T@Fg # cable is at Y=0
 downstreamF=np.cumsum(force[::-1],axis=0)[::-1];downstreamM=np.cumsum(first[::-1],axis=0)[::-1];clear=np.array([.1,.01,.02]);ys=[[-5.5,-3.5,3.5,5.],[-3.5,3.5],[-3.,3.]]
 # Relative centerline displacement d_i(y)=clear_i*(u_i+(y/5)*tilt_i).
 weights=np.concatenate([np.r_[clear[i]*downstreamF[i],clear[i]/5*downstreamM[i]] for i in range(3)])
 def con(x):
  stop();return np.array([1-np.dot(x[4*i:4*i+2]+yy/5*x[4*i+2:4*i+4],x[4*i:4*i+2]+yy/5*x[4*i+2:4*i+4]) for i in range(3) for yy in ys[i]])
 def jac(x):
  rows=[]
  for i in range(3):
   for yy in ys[i]:
    d=x[4*i:4*i+2]+yy/5*x[4*i+2:4*i+4];r=np.zeros(12);r[4*i:4*i+2]=-2*d;r[4*i+2:4*i+4]=-2*d*yy/5;rows.append(r)
  return np.array(rows)
 x0=np.concatenate([np.r_[y[2*i:2*i+2],0,0] for i in range(3)]);r=minimize(lambda x:-weights@x,x0,jac=lambda x:-weights,method='SLSQP',constraints=[dict(type='ineq',fun=con,jac=jac)],options={'ftol':1e-14,'maxiter':500});x=r.x;g=con(x);active=np.flatnonzero(g<1e-7);A=-jac(x)[active].T;lam,err=nnls(A,weights,maxiter=1000,atol=1e-14);res=A@lam-weights
 shift=np.cumsum(np.array([clear[i]*x[4*i:4*i+2] for i in range(3)]),axis=0);tilt=np.cumsum(np.array([clear[i]/5*x[4*i+2:4*i+4] for i in range(3)]),axis=0);oldshift=acc*1000;checks=dict(source_local_branch=all(s['checks'].values()),optimizer=bool(r.success),normal_gaps=float(g.min())>=-1e-9,nonnegative=float(lam.min())>=0,complementarity=float(abs(lam*g[active]).max())<1e-8,generalized_wrench=float(abs(res).max())<1e-8)
 # Old zero-tilt pose can carry only Ymoment parallel to radial force on each interface.
 fixedtilt_res=[float(abs(np.linalg.det(np.array([downstreamF[i]/np.linalg.norm(downstreamF[i]),downstreamM[i]])))) for i in range(3)]
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_Y_VECTOR_NORMAL_TRANSLATION_TILT_CONTRAST_REQUIRES_COUPLING_NOT_RELEASE',task_id='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102',candidate_reference=ref(cp),source=ref(src),producer=ref(out/'producer.py'),surface_receipt=ref(ROOT/'validation/integrated/primaryP1_shaftprobe99/summary.json'),actual_Ylands_mm=ys,actual_clearances_mm=clear.tolist(),conditional_local_body_force_XZ_N=force.tolist(),conditional_local_first_Y_force_XZ_Nmm=first.tolist(),relative_dimensionless_translation_tilt=x.reshape(3,4).tolist(),cumulative_shift_XZ_mm=shift.tolist(),cumulative_centerline_slope=tilt.tolist(),change_from_uncoupled_rod_shift_mm=(shift-oldshift).tolist(),zero_tilt_incompatible_first_moment_Nmm=fixedtilt_res,active_constraints=active.tolist(),dual_Nmm=lam.tolist(),gaps_dimensionless=g.tolist(),generalized_wrench_residual_Nmm=res.tolist(),checks={k:bool(v) for k,v in checks.items()},all_original_rod_checks_apply_to_old_pose_only=True,exact_tilted_BRep_verified=False,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Fixed currentrod, orientation and forces. Carrier normaltranslation and two radialtilts are free; this result must be coupled back to rod/cable/freeangle.','Endpoint centerline inequalities are the established small-tilt reduction. Finite tilted-cylinder crosssection and surface distance require exact actual BRep before pose acceptance; no penetration tolerance relaxation.','Physical materials, axial retention/friction/shaftspin/elasticcontact/Framecoupling remain unresolved.','No fitted torque or residualcounterforce; source load gravity/cable only. Plastic/globalenergy/bodymesh/history/time/fullstroke/Stage1/3Finger/22gates remain.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},shift=shift.tolist(),slope=tilt.tolist(),zero_tilt_residual=fixedtilt_res,optimizer=r.message)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
