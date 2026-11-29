"""Actual rigid head/nut + axial spring against frozen actual deformed Frame.
Bounded local seven-coordinate constrained minimization, all source patches.
Not full Frame/rod feedback, smooth-cone contact or strength qualification.
"""
import sys,json,shutil
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize,nnls
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_counterbody106 import TASK,CP
from primary_carrier_frame104 import stop
K=200000*np.pi*2.386**2/4/6.8

def skew(w):
 a,b,c=w;return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])

def gaps(q,points,anchors,normals,nut,center):
 R=expm(skew(q[3:6]));a=anchors.copy().astype(np.result_type(q,float));a[nut,0]+=q[6];n=normals@R.T;worlda=center+q[:3]+a@R.T
 return np.sum(n*(points-worlda),axis=1)

def jac(q,*args):
 J=np.empty((len(args[0]),7))
 for j in range(7):
  z=q.astype(complex);z[j]+=1j*1e-25;J[:,j]=np.imag(gaps(z,*args))/1e-25
 return J

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());assert ref(CP)==s['candidate_reference'];patches=json.loads((src/'patches.json').read_text());allbolts=json.loads((src/'bolts.json').read_text());sf=np.load(src/'field.npz');x=sf['points_mm'];newforce=np.zeros_like(x);results=[];offset=0
 for bi,bolt in enumerate(allbolts):
  stop();y=bolt['y_mm'];rows=[r for r in patches if (r['point_mm'][1]<0)==(y<0)];center=np.array([50.2,y,-88.]);points=np.array([r['point_mm'] for r in rows]);anchors=np.array([r['reference_anchor_mm'] for r in rows]);normals=np.array([r['reference_normal'] for r in rows]);nut=np.array([r['kind']=='hexnut_plane' for r in rows]);args=(points,anchors,normals,nut,center)
  q0=np.r_[np.array(bolt['measured_fit_center_mm'])-center,Rotation.from_matrix(bolt['measured_fit_rotation']).as_rotvec(),bolt['actual_tension_N']/K]
  def energy(q):return K*q[6]**2/2
  def grad(q):return np.r_[np.zeros(6),K*q[6]]
  hist=[]
  def cb(q):
   stop();hist.append(dict(iteration=len(hist),energy_Nmm=float(energy(q)),minimum_gap_mm=float(gaps(q,*args).min()),coordinates=q.tolist()));dump(out/f'bolt{bi}_iterations.json',hist)
  fit=minimize(energy,q0,jac=grad,method='SLSQP',constraints=[dict(type='ineq',fun=lambda q:gaps(q,*args),jac=lambda q:jac(q,*args))],callback=cb,options={'maxiter':180,'ftol':1e-14,'disp':False})
  q=fit.x;g=gaps(q,*args);J=jac(q,*args);active=np.where(g<=1e-9)[0];forces=np.zeros(len(rows));recovery_failure=None
  try:
   forces[active],norm=nnls(J[active].T,grad(q),maxiter=10000,atol=1e-13)
  except Exception as e:recovery_failure=str(e)
  station=grad(q)-J.T@forces;R=expm(skew(q[3:6]));body=np.zeros_like(x)
  for i,r in enumerate(rows):
   nd=np.array(r['nodes']);w=np.array(r['weights']);fp=forces[i]*w[:,None]*(R@normals[i]);np.add.at(body,nd,fp)
  newforce+=body;bw=np.r_[body.sum(0),np.cross(x-center-q[:3],body).sum(0)];contactwork=float(abs(forces*g).max());checks=dict(all_original_head_nut_rows=True,nonpenetration=float(g.min())>=-1e-9,nonnegative=float(forces.min())>=-1e-9,complementarity=contactwork<1e-8,rigid_and_axial_spring_stationarity=float(abs(station).max())<1e-8,rigid_body_wrench=float(abs(bw).max())<1e-8)
  # Scipy success alone is deliberately not the acceptance criterion.
  result=dict(y_mm=y,patch_count=len(rows),active_rows=len(active),source=bolt,initial_coordinates=q0.tolist(),coordinates=q.tolist(),head_center_mm=(center+q[:3]).tolist(),rotation=R.tolist(),nut_center_mm=(center+q[:3]+q[6]*R[:,0]).tolist(),axial_extension_mm=float(q[6]),axial_force_N=float(K*q[6]),spring_energy_Nmm=float(energy(q)),scipy_success=bool(fit.success),scipy_status=int(fit.status),scipy_message=fit.message,iterations=int(fit.nit),gaps_mm=g.tolist(),normal_patch_force_N=forces.tolist(),stationarity_N_Nmm=station.tolist(),maximum_complementarity_Nmm=contactwork,body_wrench_N_Nmm=bw.tolist(),checks=checks,conditional_frozen_frame_equilibrium=all(checks.values()),pressure_recovery_failure=recovery_failure)
  results.append(result);dump(out/f'bolt{bi}.json',result)
 delta=newforce-sf['original_affine_bolt_force_N'];np.savez_compressed(out/'field.npz',points_mm=x,finite_unilateral_bolt_force_N=newforce,original_affine_bolt_force_N=sf['original_affine_bolt_force_N'],force_change_N=delta)
 dump(out/'summary.json',dict(status='ACTUAL_P1_SEVEN_DOF_UNILATERAL_HEAD_NUT_AXIAL_SPRING_FROZEN_FRAME_CONTACT_NOT_COUPLED_PRODUCT_RELEASE',task_id=TASK,candidate_reference=ref(CP),source_result=ref(src/'summary.json'),producer=ref(out/'producer.py'),field=ref(out/'field.npz'),bolt_results=[ref(out/f'bolt{i}.json') for i in range(2)],bolts=[{k:v for k,v in r.items() if k not in ['source','gaps_mm','normal_patch_force_N']} for r in results],all_conditional_local_checks=all(r['conditional_frozen_frame_equilibrium'] for r in results),maximum_force_change_N=float(abs(delta).max()),newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,manufacturing_CAD_changed_files=[],limitations=['Full actual original head triangle and clipped nut patches; exact finite pose and all unilateral patch gaps, no fixed pressure distribution or fictitious residual balancing couple.','Common head/nut orientation and six free rigid coordinates, plus axial spring extension using unchanged assumed200GPa/core2.386mm/length6.8mm. No deliveredbolt/material/preload qualification.','Frame nodes are held at independently archived actual nonlinear solution as explicit one-way boundary contrast. No new fixation is adopted for complete product. Updated forces require actual Frame/rod/carrier recoupling.','Material trace finite facet planes have no closest sliding/finite patch boundary enforcement, no friction/thread/shaft elasticity or rotation compliance qualification.','All original mesh/time/history/globalenergy/sourcecapacity/Stage1/final3Finger/all22 blockers remain. Local positive gaps/stationarity do not certify wholeproduct.']))
 print(json.dumps(dict(local=[dict(y_mm=r['y_mm'],checks=r['checks'],scipy=r['scipy_message'],extension=r['axial_extension_mm'],force=r['axial_force_N'],stationarity=r['stationarity_N_Nmm']) for r in results],force_change=float(abs(delta).max()))),flush=True);return 0 if all(r['conditional_frozen_frame_equilibrium'] for r in results) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
