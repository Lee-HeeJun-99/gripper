"""Independent actual objective tetra-force and all-row finite-port receipt."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop
from primary_objective_frame105 import TASK,CP

def audit(tag):
 b=ROOT/'validation/integrated'/tag;s=json.loads((b/'summary.json').read_text());assert ref(CP)==s['candidate_reference'];f=np.load(b/'field.npz');X=f['points_mm'];t=f['tetra'];u=f['displacement_mm'];y=X+u;force=np.zeros_like(X);energy=0.;directobj=0.;moment=0.;eye=np.eye(3);th=.37;R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]]);mu=69000/2.6;la=69000*.3/(1.3*.4)
 # Edge-shape calculation independently transposed from producer nodal formula.
 for k in range(0,len(t),3000):
  stop();tt=t[k:k+3000];dx=X[tt[:,1:]]-X[tt[:,:1]];dy=dx+u[tt[:,1:]]-u[tt[:,:1]];inv=np.linalg.inv(dx);F=dy.transpose(0,2,1)@inv.transpose(0,2,1);vol=abs(np.linalg.det(dx))/6;g=np.concatenate([-inv.sum(2)[:,None,:],inv.transpose(0,2,1)],axis=1)
  C=F.transpose(0,2,1)@F;tr=np.trace(C,axis1=1,axis2=2)-3;S=mu*(C-eye)+la/2*tr[:,None,None]*eye;P=F@S;ef=np.einsum('tij,taj,t->tai',P,g,vol)
  for a in range(4):np.add.at(force,tt[:,a],ef[:,a])
  energy+=float(np.sum((mu/4*np.sum((C-eye)**2,axis=(1,2))+la/8*tr**2)*vol));FR=R@F;CR=FR.transpose(0,2,1)@FR;PR=FR@(mu*(CR-eye)+la/2*(np.trace(CR,axis1=1,axis2=2)-3)[:,None,None]*eye);directobj=max(directobj,float(abs(PR-R@P).max()))
 eforce=float(abs(force-f['objective_internal_force_N']).max());external=float(abs(force-f['total_force_N']).max());finite=[]
 base=np.load(REPO/s['source_field']['path']);off=base['body_offset']
 for bi in range(2):
  sl=slice(off[bi],off[bi]+len(base[f'points_{bi}_mm']));ff=f['total_force_N'][sl];finite.append(np.r_[ff.sum(0),np.cross(y[sl]-[50.4,0,-97.5],ff).sum(0)].tolist())
 ports=json.loads((b/'finite_ports.json').read_text());rows=ports['rows'];src=REPO/s['source_result']['path'];features=json.loads((src.parent/'capture_features.json').read_text());internal=[q for q in rows if q['row']>=len(features) or features[q['row']]['kind']=='Front_Back_overlay'];ranked=sorted(internal,key=lambda q:max(abs(x) for x in q['net_finite_wrench']),reverse=True);top=[dict(row=q['row'],kind='bolt' if q['row']>=len(features) else features[q['row']]['kind'],reaction_N=q['reaction_N'],finite_wrench=q['net_finite_wrench']) for q in ranked[:5]]
 checks=dict(exact_candidate=True,independent_nonlinear_force=eforce<1e-8,independent_energy=abs(energy-s['energy_Nmm'])<1e-10,direct_constitutive_rotation_absolute=directobj<1e-8)
 return dict(source=ref(b/'summary.json'),checks=checks,energy_Nmm=energy,force_reconstruction_error_N=eforce,actual_external_force_residual_N=external,direct_constitutive_rotation_error_MPa=directobj,body_finite_wrenches=finite,finite_wrench_pass=max(abs(x) for q in finite for x in q)<1e-8,maximum_displacement_mm=s['maximum_displacement_mm'],h_mm=s['h_mm'],contact_size_mm=s['contact_size_mm'],all_contact_rows=s['all_contact_rows'],nonlinear_affine_or_split_equilibrium=s['nonlinear_affine_equilibrium'],remaining_internal_pair_wrench_sources=top,producer_checks=s['checks'])

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');rows=[audit(t) for t in sources];pairs=[]
 for a,b in zip(rows[:-1],rows[1:]):
  if a['h_mm']==b['h_mm']:continue
  r={k:abs(a[k]-b[k])/abs(b[k]) for k in ['energy_Nmm','maximum_displacement_mm']};pairs.append(dict(from_h_mm=a['h_mm'],to_h_mm=b['h_mm'],contact_sizes_mm=[a['contact_size_mm'],b['contact_size_mm']],relative=r,original_onepercent_pass=all(v<=.01 for v in r.values()),system_convergence_qualified=False))
 dump(out/'audits.json',rows);checks=dict(independent_nonlinear_audits=all(all(r['checks'].values()) for r in rows));dump(out/'summary.json',dict(status='ACTUAL_P1_OBJECTIVE_FRAME_INDEPENDENT_FORCE_ENERGY_AND_FINITE_PORT_VERIFICATION_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),audits=ref(out/'audits.json'),checks=checks,mesh_pairs=pairs,newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Independent totalLagrangian actualproduct tetra forces and constitutive objectivity; direct F rotation avoids coordinate reconstruction cancellation but does not override failed coordinate-rotation check.','Mesh1percent requirement unchanged. Finite body resultant alone does not certify pairwise port torque/rigid counterbody/rod feedback or full physical equilibrium.','No sourceallowable/material/preload/time/history/globalenergy/Stage1/final3Finger or all22 release.']))
 print(json.dumps(dict(checks=checks,pairs=pairs,rows=[dict(source=r['source'],force=r['actual_external_force_residual_N'],finite=r['finite_wrench_pass'],top=r['remaining_internal_pair_wrench_sources'][:2]) for r in rows])));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
