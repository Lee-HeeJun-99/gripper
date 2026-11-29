"""Independent actual whole Front/Back element-force, curved trace and work audit."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_terminal_pair93d import stream_ref,stop

def audit(source):
 src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());assert ref(REPO/d['candidate_reference']['path'])==d['candidate_reference'];f=np.load(REPO/d['field']['path']);prov=json.loads((REPO/d['operator']['path']).read_text());raw=REPO/prov['raw_operator']['path'];assert stream_ref(raw)==prov['raw_operator'];op=np.load(raw);D=op['force_pullback'];cond=np.load(REPO/d['condensed']['path']);lam=cond['reaction_N'];g0=cond['initial_gaps_mm'];dual=cond['dual'];u=f['displacement_mm'];offset=f['body_offset'];p=[f['points_0_mm'],f['points_1_mm']];tt=[f['tetra_0'],f['tetra_1']];xyz=np.concatenate(p);force=f['total_force_N'];F=f['external_axle_force_N'];modes=json.loads((REPO/d['curved_modes']['path']).read_text());feat=json.loads((REPO/d['capture_features']['path']).read_text());nc=len(feat);oldn=nc+2;origin=np.array([50.4,0,-97.5]);forces=np.zeros_like(xyz);energy=0.;peak=[];volumes=[]
 for bi,(pp,tets) in enumerate(zip(p,tt)):
  stop();sl=slice(offset[bi],offset[bi]+len(pp));X=pp[tets];aff=np.concatenate([np.ones((*X.shape[:2],1)),X],axis=2);grad=np.linalg.inv(aff)[:,1:,:].transpose(0,2,1);vol=abs(np.linalg.det(aff))/6;volumes.append(float(vol.sum()));dg=np.einsum('tai,taj->tij',u[sl][tets],grad);eps=(dg+dg.transpose(0,2,1))/2;mu=69000/(2*1.3);la=69000*.3/(1.3*.4);sig=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);internal=np.einsum('tij,taj,t->tai',sig,grad,vol)
  for j in range(4):np.add.at(forces[sl],tets[:,j],internal[:,j])
  energy+=float(np.sum(.5*np.einsum('tij,tij->t',sig,eps)*vol));dev=sig-np.trace(sig,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;peak.append(float(np.sqrt(1.5*np.einsum('tij,tij->t',dev,dev)).max()))
 # Rebuild all geometric capture and split-overlay rows from physical nodes.
 derr=0.;point_error=0.
 for i,q in enumerate(feat):
  row=np.zeros(D.shape[1])
  for term in q['terms']:
   nd=np.array(term['nodes']);wt=np.array(term['weights']);bi=term['body'];pt=wt@p[bi][nd];expected=np.array(q['point_mm']).copy()
   if q['kind']=='Front_Back_key_planar' and bi==1:expected-=np.array(q['terms'][0]['normal'])*q['initial_gap_mm']
   point_error=max(point_error,float(abs(pt-expected).max()))
   for node,weight in zip(nd,wt):row[3*(offset[bi]+node):3*(offset[bi]+node)+3]+=weight*np.array(term['normal'])
  derr=max(derr,float(abs(row-D[i]).max()))
 cg=0.;circle=0.;curveforce=np.zeros_like(xyz);groups=np.array([q['group'] for q in modes]);cf=[]
 for j,q in enumerate(modes):
  nd=q['node'];point_error=max(point_error,float(abs(xyz[nd]-q['point_mm']).max()));row=np.zeros(D.shape[1]);row[3*nd:3*nd+3]=q['normal_on_Front'];derr=max(derr,float(abs(row-D[oldn+j]).max()));curveforce[nd]+=np.array(q['normal_on_Front'])*lam[oldn+j];center=[48.5,-84.5] if q['group']==0 else [28.5,-103.5];circle=max(circle,abs(float(np.linalg.norm(xyz[nd,[0,2]]-center))-.5))
 for group in range(3):
  ix=oldn+np.where(groups==group)[0];row=np.zeros(D.shape[0]);row[ix]=1;cf.append(row);row=np.zeros(D.shape[0]);row[ix]=[modes[j-oldn]['point_mm'][1] for j in ix];cf.append(row)
 gap=D@u.ravel()+g0+np.array(cf).T@dual[12:];gaperr=float(abs(gap-f['contact_gap_mm']).max());ferr=float(abs(forces-force).max());pullerr=float(abs(F.ravel()+D.T@lam-force.ravel()).max());origin=np.array([50.4,0,-97.5]);reference=[];finite=[];bolt_wrenches=[]
 for bi,pp in enumerate(p):
  sl=slice(offset[bi],offset[bi]+len(pp));ff=force[sl];reference.append(np.r_[ff.sum(0),np.cross(pp-origin,ff).sum(0)].tolist());finite.append(np.r_[ff.sum(0),np.cross(pp+u[sl]-origin,ff).sum(0)].tolist())
 for j,y in enumerate([-9.5,9.5]):
  bf=D[nc+j].reshape(-1,3);wf=np.r_[bf[:len(p[0])].sum(0),np.cross(p[0]-origin,bf[:len(p[0])]).sum(0)];wb=np.r_[bf[len(p[0]):].sum(0),np.cross(p[1]-origin,bf[len(p[0]):]).sum(0)];expected=np.r_[1,0,0,np.cross(np.array([49,y,-88])-origin,[1,0,0])];bolt_wrenches.append(dict(Y_mm=y,Front=wf.tolist(),Back=wb.tolist(),force_and_moment_error=float(max(abs(wf-expected).max(),abs(wf+wb).max()))))
 ni=np.r_[np.arange(nc),oldn+np.where(groups!=2)[0]];normalgap=float(gap[ni].min());comp=float(abs(lam[ni]*gap[ni]).max());nix=oldn+np.where(groups==1)[0];tix=oldn+np.where(groups==2)[0];cone=float((.4*lam[nix]-abs(lam[tix])).min());tangent=float(abs(gap[tix[lam[nix]>1e-9]]).max()) if np.any(lam[nix]>1e-9) else 0.;bolt_k=200000*np.pi*2.386**2/4/6.8;ub=float(np.sum(lam[nc:nc+2]**2/(2*bolt_k)));work=float(np.sum(u*(F+curveforce))/2-lam[:nc]@g0[:nc]/2);errwork=abs(energy+ub-work);referr=float(np.max(np.abs(reference)));finiteerr=float(np.max(np.abs(finite)));checks=dict(exact_operator_hash=True,source_candidate_hash=True,element_force=ferr<1e-8,physical_force_pullback=pullerr<1e-8,all_capture_and_curve_pullbacks=derr<1e-12,all_physical_row_points=point_error<1e-7,actual_cylindernodes=circle<1e-6,all12_reference_wrenches=referr<1e-8,normal_gap=normalgap>=-1e-9,normal_complementarity=comp<1e-8,conditional_local_cones=cone>=-1e-9,conditional_allstick_on_actual_contacts=tangent<1e-9,bolt_unit_wrenches=max(q['force_and_moment_error'] for q in bolt_wrenches)<1e-8,local_element_bolt_surface_work=errwork<1e-10)
 return dict(source=ref(src),candidate_reference=d['candidate_reference'],checks={k:bool(v) for k,v in checks.items()},h_mm=d['h_mm'],contact_size_mm=d.get('contact_size_mm',d['h_mm']),element_force_N=ferr,force_pullback_N=pullerr,geometric_pullback_error=derr,point_error_mm=point_error,cylinder_error_mm=circle,normal_gap_mm=normalgap,complementarity_Nmm=comp,Coulomb_margin_N=cone,tangent_stick_error_mm=tangent,energy_Nmm=energy,bolt_energy_Nmm=ub,work_error_Nmm=errwork,reference_wrench_error_N_Nmm=referr,finite_deformed_wrench_error_N_Nmm=finiteerr,finite_deformed_wrench_pass=bool(finiteerr<1e-8),nonconverged_stress_MPa=peak,mesh_volume_mm3=volumes,bolt_unit_wrenches=bolt_wrenches,bolt_N=lam[nc:nc+2].tolist(),maximum_displacement_mm=float(np.linalg.norm(u,axis=1).max()),contact_resultants=d['contact_resultants'],negative_control_drop_curved_contact_N=float(abs(forces-force+curveforce).max()),physical_complete_equilibria=0)

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');rows=[]
 for src in sources:rows.append(audit(src));dump(out/'audits.json',rows)
 pairs=[]
 for a,b in zip(rows[:-1],rows[1:]):
  rel={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['energy_Nmm','maximum_displacement_mm']};rel['left_bolt']=abs(a['bolt_N'][0]-b['bolt_N'][0])/max(abs(b['bolt_N'][0]),1e-30);rel['right_bolt']=abs(a['bolt_N'][1]-b['bolt_N'][1])/max(abs(b['bolt_N'][1]),1e-30);position=max(np.linalg.norm(np.array(x['reaction_weighted_point_mm'])-y['reaction_weighted_point_mm'])/.5 for x,y in zip(a['contact_resultants'],b['contact_resultants']));rel['contact_point_shift_over_actual_radius']=float(position);pairs.append(dict(from_mesh=[a['h_mm'],a['contact_size_mm']],to_mesh=[b['h_mm'],b['contact_size_mm']],relative=rel,below_original_1percent=all(x<=.01 for x in rel.values()),eligible_local_contrast=all(a['checks'].values()) and all(b['checks'].values()),system_convergence_qualified=False))
 dump(out/'summary.json',dict(status='ACTUAL_P1_CONTINUOUS_BAR_INDEPENDENT_WHOLE_FRAME_FORCE_CURVE_WORK_AND_MESH_AUDIT_NOT_RELEASE',task_id='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109',candidate_reference=rows[0]['candidate_reference'],verifier=ref(out/'verifier.py'),audits=ref(out/'audits.json'),local_audits_pass=all(all(r['checks'].values()) for r in rows),mesh_pairs=pairs,all_finite_wrenches_pass=all(r['finite_deformed_wrench_pass'] for r in rows),newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Independent actual linear-element force and local work only; no globalenergy/3Dtransversecoupling/rodfeedback or physicalstress certification.','New geometry surface and body mesh variables recorded separately; no transfer of oldsharpframe mesh/time. All original1percentmesh/.1percenttime criteria retained.','Actual nodal curve supports/endwidth discretization and conditional allstick are not convergedpressure, sourcefriction or loadinghistory. Finite-deformed wrench failures retained.']))
 print(json.dumps(dict(local=[all(r['checks'].values()) for r in rows],finite_wrench=[r['finite_deformed_wrench_error_N_Nmm'] for r in rows],pairs=pairs)),flush=True);return 0 if all(all(r['checks'].values()) for r in rows) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
