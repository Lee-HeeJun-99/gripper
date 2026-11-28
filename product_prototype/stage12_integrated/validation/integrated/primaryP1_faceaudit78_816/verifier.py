"""Independent finite-strip kinematics, force-work and actual terminal BRep checks."""
import sys,json,shutil
from pathlib import Path
import numpy as np
from scipy.optimize._numdiff import approx_derivative
from baseline_registry import ROOT,REPO,ref,dump,sha
from verify_primary_finger_v7 import independent as original_independent,sectors
from incremental_stage1 import read,common,bounds,overlap
from primary_module_design import tr,Ry
import primary_finger_equilibrium_v7 as m
import primary_finger_tangent_v7 as t

def main(tag,*tags):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py')
 cp=ROOT/'cad/exports/primaryP1_standard77a/definition.json';cad=json.loads(cp.read_text());parts={k:read(REPO/cad['part_references'][k]['path']) for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']}
 dump(out/'inputs.json',dict(candidate=ref(cp),verifier=ref(out/'verifier.py'),dependencies=[ref(Path(p)) for p in [m.__file__,t.__file__,ROOT/'scripts/verify_primary_finger_v7.py']],sources=[ref(ROOT/'validation/integrated'/tag/'cases.json') for tag in tags],criteria=dict(force_N=1e-8,common_mm3=1e-8,mesh=.01),geometry_scope='Reuse v7 circular-sector conservative Rail/PET envelopes and actual imported terminal solids; not full90body CCD.'))
 audits=[];by_mesh={}
 for tag in tags:
  src=ROOT/'validation/integrated'/tag;summary=json.loads((src/'summary.json').read_text());n=summary['mesh'];rows=json.loads((src/'cases.json').read_text());by_mesh[n]=rows
  for row in rows:
   assert not(ROOT/'runtime/STOP').exists()
   def independent(x,n):
    data,P,tip=original_independent(x,n)
    if 'actual_contact_Rail_relative_XZ_m' in row:
     a=data[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);tip=data[0][0][-1]+R@row['actual_contact_Rail_relative_XZ_m']
    return data,P,tip
   v=np.array(row['state']);data,P,tip=independent(v,n);grad=np.zeros(4*n);JP=np.zeros((2,4*n));JT=JP.copy()
   for j in range(4*n):
    z=v.astype(complex);z[j]+=1e-25j;dd,p,tt=independent(z,n);grad[j]=sum(q[3] for q in dd).imag/1e-25;JP[:,j]=p.imag/1e-25;JT[:,j]=tt.imag/1e-25
   D=P-[0,.020];u=D/np.linalg.norm(D);k=.01125/np.linalg.norm(D);normal=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*normal;direction=(Q-P)/np.linalg.norm(Q-P)
   m.EXTRA_POINTS=sorted(set(q[1] for q in row['active_labels']));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None);index={tuple(label):i for i,label in enumerate(labels)};ids=[index[tuple(q)] for q in row['active_labels']];J=t.constraints_jac(v,n,None)[ids];Jn=approx_derivative(lambda x:m.constraints(x,n,None)[0],v,method='3-point')[ids]
   f=grad-row['normal_N']*JT[0]-row['tension_N']*(direction@JP)-J.T@np.array(row['active_multipliers_N']);scale=np.r_[np.full(n,.077),np.full(n,.077e-4),np.full(n,.0862),np.full(n,.0862e-4)]
   residual=float(np.linalg.norm(f/scale));U=float(sum(q[3] for q in data));reduced=dict(n=n,state=row['state']);pet=sectors(reduced);rails=sectors(reduced,True);hits=[]
   R=Ry(data[0][1][-1]);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);shift=end-R@np.array([50.4,0,-84.])
   for i,s in enumerate(pet):
    for j,r in enumerate(rails):
     if overlap(bounds(s),bounds(r)):
      vv=common(s,r)
      if vv>1e-8:hits.append(dict(PET=i,Rail=j,common_mm3=vv))
    local=tr(s,R.T,-R.T@shift)
    for name,part in parts.items():
     vv=common(local,part)
     if vv>1e-8:hits.append(dict(PET=i,part=name,common_mm3=vv))
   # Original producer mixed Root support-on-Finger with wire-on-Motor.
   # Independently reconstruct both SUPPORT-ON-BODY cuts from source forces.
   F=row['tension_N']*direction;NF=np.array([row['normal_N'],0.]);RF=-(F+NF)
   RM=-float(np.cross(P-[.0504,-.007],F)+np.cross(tip-[.0504,-.007],NF))
   MF=F;MM=-float(np.cross(Q-[0,.020],-F))
   loop=float(np.cross([.0504,-.007],RF)+RM+np.cross([0,.020],MF)+MM+np.cross(tip,NF))
   force=float(np.linalg.norm(RF+MF+NF));jacerr=float(abs(J-Jn).max())
   audits.append(dict(mesh=n,command_deg=row['command_angle_deg'],independent_force_N=residual,energy_difference_J=abs(U-row['stored_energy_J']),port_error_m=float(abs(P-row['cable_port_m']).max()),tip_error_m=float(abs(tip-row['tip_m']).max()),constraint_jacobian_error_m=jacerr,original_mixed_convention_loop_INVALID_Nm=row['whole_load_loop_moment_Nm'],independent_support_on_body_root_XZ_N=RF.tolist(),independent_root_planar_moment_Nm=RM,independent_support_on_motor_XZ_N=MF.tolist(),independent_motor_planar_moment_Nm=MM,independent_wholebody_force_N=force,independent_wholebody_moment_Nm=loop,negative_control_drop_normal_residual_N=float(np.linalg.norm((f+row['normal_N']*JT[0])/scale)),negative_control_drop_tendon_residual_N=float(np.linalg.norm((f+row['tension_N']*(direction@JP))/scale)),geometry_hits=hits,mu04_contact_cone_pass=row.get('mu04_contact_cone_pass'),numerical_and_geometry_accepted=bool(row.get('mu04_contact_cone_pass',True) and residual<1e-8 and abs(U-row['stored_energy_J'])<1e-13 and jacerr<1e-9 and force<1e-9 and abs(loop)<1e-11 and not hits and row['conditional_reduced_equilibrium'])))
   dump(out/'audits.json',audits)
 pairs=[]
 for lo,hi in zip(sorted(by_mesh),sorted(by_mesh)[1:]):
  for a,b in zip(by_mesh[lo],by_mesh[hi]):
   metrics={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['tension_N','stored_energy_J']};metrics['tip_vector']=float(np.linalg.norm(np.array(a['tip_m'])-b['tip_m'])/max(np.linalg.norm(np.array(b['tip_m'])-([.040,-.0915] if 'actual_contact_Rail_relative_XZ_m' in b else [.050,-.100])),1e-30))
   pairs.append(dict(meshes=[lo,hi],command_deg=a['command_angle_deg'],relative=metrics,all_below_1percent=all(q<=.01 for q in metrics.values()),eligible_both_conditional_equilibria=bool(a['conditional_reduced_equilibrium'] and b['conditional_reduced_equilibrium'])))
 dump(out/'summary.json',dict(status='CONTACT_DRIVE_INDEPENDENT_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),inputs=ref(out/'inputs.json'),audits=ref(out/'audits.json'),rows=len(audits),accepted_local_rows=sum(q['numerical_and_geometry_accepted'] for q in audits),rejected_local_rows=sum(not q['numerical_and_geometry_accepted'] for q in audits),mesh_pairs=pairs,actual_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Finite-envelope geometry check is not continuoussurface contact quadrature/CCD or globalmeshcertificate.','Tip-vector normalization uses displacement from rest terminal datum; no fitted rigid alignment. Only two meshes, no base-to-quarter study.','World+X normal atterminal doesnot establish actualsurface normal/friction/100g grasp or compliantRootMountMotor equilibrium.']))
 return 0 if all(q['numerical_and_geometry_accepted'] for q in audits) and all(q['all_below_1percent'] for q in pairs) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
