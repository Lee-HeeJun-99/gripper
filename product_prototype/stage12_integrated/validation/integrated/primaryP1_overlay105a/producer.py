"""Actual split Front/Back material-trace finite contact pullback.
Signed plane gap uses deformed Back triangle; its FULL derivative includes
normal variation. Retains every historical overlay row and material weights.
This is not closest-point sliding, surface integration, or coupled equilibrium.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop
from primary_objective_frame105 import CP,TASK

def gap_gradient(x,wf,wb):
 # x contains three Front vertices followed by three Back vertices.
 a=x[:3];b=x[3:];e=b[1]-b[0];f=b[2]-b[0];c=np.cross(e,f);length=np.sqrt(c@c);sg=1 if np.real(c[0])>=0 else -1;n=sg*c/length;r=wb@b-wf@a
 z=sg*(r-n*(n@r))/length;h1=np.cross(f,z);h2=np.cross(z,e);grad=np.r_[-wf[:,None]*n,wb[:,None]*n];grad[3]-=h1+h2;grad[4]+=h1;grad[5]+=h2
 return n@r,grad,n

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());assert ref(CP)==s['candidate_reference'];oldsrc=REPO/s['source_result']['path'];features=json.loads((oldsrc.parent/'capture_features.json').read_text());f=np.load(src/'field.npz');base=np.load(oldsrc.parent/'field.npz');offset=int(base['body_offset'][1]);x=f['points_mm']+f['displacement_mm'];lam=f['reaction_N'];newforce=np.zeros_like(x);oldforce=np.zeros_like(x);rows=[];maxcs=0.;maxwork=0.;maxtorque=0.;maxrot=0.;maxgap=0.;theta=.37;R=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1]]);rng=np.random.default_rng(105)
 for i,q in enumerate(features):
  if q['kind']!='Front_Back_overlay':continue
  assert len(q['terms'])==2;a,b=q['terms'];ids=np.r_[a['nodes'],np.array(b['nodes'])+offset];wf=np.array(a['weights']);wb=np.array(b['weights']);assert abs(wf.sum()-1)<1e-12 and abs(wb.sum()-1)<1e-12
  # Partition of unity roundoff kept and measured; no tolerance widening.
  xx=x[ids]-np.array(q['point_mm']);g,J,n=gap_gradient(xx,wf,wb);g=float(g);cs=np.zeros((6,3));eps=1e-25
  for j in range(18):
   xc=xx.astype(complex);xc.ravel()[j]+=1j*eps;cs.ravel()[j]=np.imag(gap_gradient(xc,wf,wb)[0])/eps
  err=float(abs(cs-J).max());maxcs=max(maxcs,err);fp=lam[i]*J;torque=np.r_[fp.sum(0),np.cross(xx,fp).sum(0)];maxwork=max(maxwork,float(abs(J.sum(0)).max()));maxtorque=max(maxtorque,float(abs(torque).max()));gr,jr,nr=gap_gradient(xx@R.T,wf,wb);maxrot=max(maxrot,float(abs(jr-J@R.T).max()));maxgap=max(maxgap,abs(float(gr)-g));np.add.at(newforce,ids,fp)
  old=np.r_[wf[:,None]*np.array(a['normal']),wb[:,None]*np.array(b['normal'])]*lam[i];np.add.at(oldforce,ids,old);ot=np.r_[old.sum(0),np.cross(xx,old).sum(0)];rows.append(dict(row=i,lambda_N=float(lam[i]),gap_mm=g,gradient=J.tolist(),normal=n.tolist(),nodes=ids.tolist(),complex_derivative_error=err,finite_pair_wrench_N_Nmm=torque.tolist(),original_pair_wrench_N_Nmm=ot.tolist()))
 residual=f['objective_internal_force_N']-(f['total_force_N']-oldforce+newforce);np.savez_compressed(out/'overlay_field.npz',points_mm=x,objective_overlay_force_N=newforce,original_overlay_force_N=oldforce,uncoupled_updated_force_residual_N=residual)
 checks=dict(all_overlay_rows_preserved=len(rows)==sum(q['kind']=='Front_Back_overlay' for q in features),analytic_vs_complex_gradient=maxcs<1e-8,zero_translation_virtual_work=maxwork<1e-8,finite_pair_force_moment=maxtorque<1e-8,rigid_rotation_gradient=maxrot<1e-8,rigid_rotation_gap=maxgap<1e-8)
 dump(out/'ports.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_DEFORMED_FRONT_BACK_SPLIT_TRACE_OBJECTIVE_CONTACT_PULLBACK_IMPLEMENTED_NOT_RECOUPLED',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_result=ref(src/'summary.json'),source_features=ref(oldsrc.parent/'capture_features.json'),ports=ref(out/'ports.json'),field=ref(out/'overlay_field.npz'),checks=checks,overlay_rows=len(rows),active_overlay_rows=sum(q['lambda_N']>1e-9 for q in rows),maximum_gradient_complex_error=maxcs,maximum_finite_pair_wrench_N_Nmm=maxtorque,maximum_rigid_rotation_gradient_error=maxrot,maximum_rigid_rotation_gap_mm=maxgap,original_overlay_pair_maximum_wrench_N_Nmm=max(max(abs(y) for y in q['original_pair_wrench_N_Nmm']) for q in rows),force_field_change_N=float(abs(newforce-oldforce).max()),uncoupled_force_residual_N=float(abs(residual).max()),newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,whole_system_release=False,limitations=['Actual split surface triangle material weights and all original overlay rows preserved. Full scalar-gap derivative includes Back triangle normal variation; no added residual counterforce or torque.','Reference Front/Back trace pair is held material-owned. Closest-point sliding, current surface overlap, contact integration and pressure convergence remain unimplemented.','This independently evaluates physical port forces at the new nonlinear Frame solution; multipliers were NOT recoupled. Updated force residual is mandatory evidence against treating this port audit as equilibrium.','Conical head/hexnut distributed bolt pullback, capturedRail/rod/PET/Guard/finite shaft/counterbody feedback still need objective coupled treatment. Original source, mesh, cable, mass, time/history/globalenergy/Stage1/final3Finger/all22 blockers persist.']))
 print(json.dumps(dict(checks=checks,rows=len(rows),wrench=maxtorque,field_change=float(abs(newforce-oldforce).max()),uncoupled_residual=float(abs(residual).max()))));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
