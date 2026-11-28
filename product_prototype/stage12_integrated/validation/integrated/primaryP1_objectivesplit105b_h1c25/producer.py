"""Actual P1 total-Lagrangian Frame continuation; affine contact precursor only.
St Venant-Kirchhoff uses SAME assumed E/nu as historical Frame. All historical
unilateral rows retained. No residual forces, supports, tolerance changes.
Not an objective finite contact/rod solution: pair torque is measured explicitly.
"""
import sys,json,time,shutil
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop,stream_ref
TASK='goal_primary_endfloat103a_objective_frame_contact_feedback_and_finished_terminal_bounds105'
CP=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json'
MU=69000/2.6; LA=69000*.3/(1.3*.4)
def elements(p,t):
 X=p[t];edges=X[:,1:]-X[:,:1];inv=np.linalg.inv(edges);tail=inv.transpose(0,2,1);g=np.concatenate([-tail.sum(1)[:,None,:],tail],axis=1)
 return g,abs(np.linalg.det(edges))/6

def evaluate(p,t,g,v,u,tangent=False):
 F=np.eye(3)+np.einsum('tai,taj->tij',u[t[:,1:]]-u[t[:,:1]],g[:,1:])
 E=(np.einsum('tki,tkj->tij',F,F)-np.eye(3))/2
 S=2*MU*E+LA*np.trace(E,axis1=1,axis2=2)[:,None,None]*np.eye(3)
 P=F@S;energy=float(np.sum(v*(MU*np.einsum('tij,tij->t',E,E)+LA/2*np.trace(E,axis1=1,axis2=2)**2)))
 ef=np.einsum('tij,taj,t->tai',P,g,v);force=np.zeros_like(p)
 for a in range(4):np.add.at(force,t[:,a],ef[:,a])
 if not tangent:return energy,force,F
 # Exact derivative of P=F S, not a symmetrized spatial force Jacobian.
 nd=(3*t[:,:,None]+np.arange(3)).reshape(len(t),12)
 rows=[];cols=[];vals=[]
 for start in range(0,len(t),1500):
  stop();end=min(start+1500,len(t));f=F[start:end];gg=g[start:end];ss=S[start:end];vv=v[start:end];b=f@f.transpose(0,2,1)
  A=np.einsum('ik,tlj->tijkl',np.eye(3),ss)+LA*np.einsum('tij,tkl->tijkl',f,f)+MU*np.einsum('til,tkj->tijkl',f,f)+MU*np.einsum('jl,tik->tijkl',np.eye(3),b)
  kk=np.einsum('taj,tijkl,tbl,t->taibk',gg,A,gg,vv,optimize=True).reshape(-1,12,12)
  rows.append(np.broadcast_to(nd[start:end,:,None],kk.shape).ravel());cols.append(np.broadcast_to(nd[start:end,None,:],kk.shape).ravel());vals.append(kk.ravel())
 K=sparse.coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(3*len(p),3*len(p))).tocsc()
 return energy,force,F,K

def main(tag,source,finite_split=""):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source
 summary=json.loads((src/'summary.json').read_text());assert ref(CP)==summary['candidate_reference'];d=np.load(src/'field.npz');c=np.load(src/'condensed.npz');pro=json.loads((src/'operator.json').read_text());opfile=REPO/pro['raw_operator']['path'];assert stream_ref(opfile)==pro['raw_operator'];op=np.load(opfile)
 p=np.concatenate([d['points_0_mm'],d['points_1_mm']]);off=d['body_offset'];t=np.concatenate([d['tetra_0'],d['tetra_1']+off[1]]);g,v=elements(p,t);D=sparse.csr_matrix(op['force_pullback']);Fext=d['external_axle_force_N'].ravel();u=d['displacement_mm'].copy();lam=c['reaction_N'].copy();g0=c['initial_gaps_mm'];groups=c['group'];nc=summary['contact_rows'];oldn=nc+2;cf=c['E'][12:];demand=c['target'][12:];beta=c['dual'][12:].copy();n=len(u)*3;m=len(lam);bolt_k=200000*np.pi*2.386**2/4/6.8;C=np.zeros(m);C[nc:nc+2]=1/bolt_k
 Dref=D.copy();splitrows=[]
 if finite_split:
  from primary_overlay_port105 import gap_gradient
  features=json.loads((src/'capture_features.json').read_text())
  for i,q in enumerate(features):
   if q['kind']=='Front_Back_overlay':
    a,b=q['terms'];ids=np.r_[a['nodes'],np.array(b['nodes'])+off[1]];splitrows.append((i,ids,np.array(a['weights']),np.array(b['weights']),np.array(q['point_mm'])))
 def ports(uu,ll,with_hessian=False):
  DD=Dref.tolil();gg=Dref@uu.ravel()+g0;hr=[];hc=[];hv=[]
  for i,ids,wf,wb,center in splitrows:
   xx=p[ids]+uu[ids]-center;gi,Ji,_=gap_gradient(xx,wf,wb);dofs=(3*ids[:,None]+np.arange(3)).ravel();DD.rows[i]=dofs.tolist();DD.data[i]=Ji.ravel().tolist();gg[i]=float(gi)
   if with_hessian and abs(ll[i])>1e-12:
    hh=np.empty((18,18))
    for j in range(18):
     xc=xx.astype(complex);xc.ravel()[j]+=1j*1e-25;hh[:,j]=np.imag(gap_gradient(xc,wf,wb)[1].ravel())/1e-25
    hr.extend(np.repeat(dofs,18));hc.extend(np.tile(dofs,18));hv.extend((-ll[i]*hh).ravel())
  HH=sparse.coo_matrix((hv,(hr,hc)),shape=(n,n)).tocsc() if with_hessian else None
  return DD.tocsr(),gg,HH
 # Full tangent derivatives and rigid-rotation objectivity on ACTUAL loaded mesh.
 en,fi,ff,K=evaluate(p,t,g,v,u,True);rng=np.random.default_rng(105);du=rng.normal(size=u.shape);du/=np.linalg.norm(du);eps=1e-5
 ep,fp,_=evaluate(p,t,g,v,u+eps*du);em,fm,_=evaluate(p,t,g,v,u-eps*du)
 tangent_error=float(np.max(np.abs((fp-fm).ravel()/(2*eps)-K@du.ravel()))/max(np.max(np.abs(K@du.ravel())),1e-30));epp,_,_=evaluate(p,t,g,v,u+2*eps*du);emm,_,_=evaluate(p,t,g,v,u-2*eps*du)
 work_error=abs((-epp+8*ep-8*em+emm)/(12*eps)-np.sum(fi*du))/max(abs(np.sum(fi*du)),1e-30)
 theta=.37;R=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]]);origin=np.array([50.4,0,-97.5]);rotu=(p+u-origin)@R.T+origin-p;er,fr,_=evaluate(p,t,g,v,rotu)
 objective=dict(energy_relative_error=abs(er-en)/en,force_covariance_relative_error=float(abs(fr-fi@R.T).max()/abs(fi).max()),analytic_tangent_relative_error=tangent_error,energy_force_directional_relative_error=work_error,stiffness_symmetry_relative_error=float(abs(K-K.T).max()/abs(K).max()))
 dump(out/'objective_checks.json',objective)
 # Active set is initialized from original cone candidate; ALL rows continue to
 # be evaluated and violating inactive unilateral rows enter the next active set.
 ni=np.r_[np.arange(nc),oldn+np.where(groups!=2)[0]];nix=oldn+np.where(groups==1)[0];tix=oldn+np.where(groups==2)[0]
 active=set(np.where(lam>1e-9)[0])|set(range(nc,nc+2));active|=set(tix[lam[nix]>1e-9]);hist=[];converged=False;failure=None
 for it in range(40):
  stop()
  if finite_split:
   negatives=[int(i) for i in ni if i in active and lam[i]<-1e-9]
   if negatives:
    rem=min(negatives,key=lambda i:lam[i]);active.remove(rem);lam[rem]=0
    if rem in nix:
     ti=int(tix[np.where(nix==rem)[0][0]]);active.discard(ti);lam[ti]=0
  energy,fi,F,K=evaluate(p,t,g,v,u,True);D,geometric_gap,KH=ports(u,lam,True);K+=KH;ids=np.array(sorted(active));Da=D[ids];ca=cf[:,ids];la=lam[ids];gap=geometric_gap+C*lam+cf.T@beta
  r=fi.ravel()-Fext-D.T@lam;rr=np.r_[r,gap[ids],cf@lam-demand];err=float(abs(rr).max());allgap=float(gap[ni].min());cone=float((.4*lam[nix]-abs(lam[tix])).min());row=dict(iteration=it,residual=err,force_N=float(abs(r).max()),active_rows=len(ids),minimum_all_normal_gap_mm=allgap,minimum_active_normal_N=float(lam[np.intersect1d(ids,ni)].min()),cone_margin_N=cone,energy_Nmm=energy,minimum_detF=float(np.linalg.det(F).min()));hist.append(row);dump(out/'iterations.json',hist);print(json.dumps(row),flush=True)
  finiteerr=0.
  for bi in range(2):
   sl=slice(off[bi],off[bi]+len(d[f'points_{bi}_mm']));f=(Fext+D.T@lam).reshape(-1,3)[sl];finiteerr=max(finiteerr,float(abs(np.r_[f.sum(0),np.cross(p[sl]+u[sl]-np.array([50.4,0,-97.5]),f).sum(0)]).max()))
  if err<1e-8 and finiteerr<1e-8:
   bad=[int(i) for i in ni if i not in active and gap[i]<-1e-9];negative=[int(i) for i in np.intersect1d(ids,ni) if lam[i]<-1e-9]
   if negative:
    remove=min(negative,key=lambda i:lam[i]);active.remove(remove);lam[remove]=0
    if remove in nix:ti=tix[np.where(nix==remove)[0][0]];active.discard(int(ti));lam[ti]=0
    continue
   if bad:active.add(min(bad,key=lambda i:gap[i]));continue
   converged=True;break
  A=sparse.bmat([[K,-Da.T,None],[-Da,-sparse.diags(C[ids]),-sparse.csc_matrix(ca.T)],[None,-sparse.csc_matrix(ca),None]],format='csc')
  try:step=splu(A).solve(np.r_[-r,gap[ids],cf@lam-demand])
  except RuntimeError as e:failure='Unmodified exact KKT singular: '+str(e);break
  # Residual merit backtracking only. No physical load or residual correction.
  accepted=False
  for j in range(12):
   a=2.**-j;un=u+a*step[:n].reshape(-1,3);ln=lam.copy();ln[ids]+=a*step[n:n+len(ids)];bn=beta+a*step[n+len(ids):];ee,fin,Fn=evaluate(p,t,g,v,un);Dn,gpn,_=ports(un,ln);rn=fin.ravel()-Fext-Dn.T@ln;gn=gpn+C*ln+cf.T@bn;merit=float(np.max(np.abs(np.r_[rn,gn[ids],cf@ln-demand])))
   if np.linalg.det(Fn).min()>0 and merit<err*(1-1e-4*a):u,lam,beta=un,ln,bn;accepted=True;break
  if not accepted:failure='Exact nonlinear affine-port residual line search failed';break
 if not converged and failure is None:failure='Bounded40iteration active-set/Newton limit without physical convergence'
 energy,fi,F=evaluate(p,t,g,v,u);D,geometric_gap,_=ports(u,lam);force=(Fext+D.T@lam).reshape(-1,3);gap=geometric_gap+C*lam+cf.T@beta;body=[]
 for bi in range(2):
  sl=slice(off[bi],off[bi]+len(d[f'points_{bi}_mm']));x=p[sl]+u[sl];f=force[sl];internal=fi[sl];body.append(dict(body=bi,external_finite_wrench=np.r_[f.sum(0),np.cross(x-origin,f).sum(0)].tolist(),objective_internal_finite_wrench=np.r_[internal.sum(0),np.cross(x-origin,internal).sum(0)].tolist(),force_residual_N=float(abs(internal-f).max())))
 # Pair torque generated by each affine action/reaction row at UPDATED positions.
 pair=[]
 for i in range(oldn):
  row=D[i].toarray().reshape(-1,3)*lam[i];net=np.r_[row.sum(0),np.cross(p+u-origin,row).sum(0)];pair.append(dict(row=i,reaction_N=float(lam[i]),net_finite_wrench=net.tolist(),scope='Capture rows include external rigidRail; bolt/split rows are internal FrontBack pairs'))
 pairinternal=[q for q in pair if abs(np.array(q['net_finite_wrench'][:3])).max()<1e-10 and abs(np.array((D[q['row']].toarray().reshape(-1,3)[:off[1]]).sum(0))).max()>0]
 pairmax=max([float(abs(np.array(q['net_finite_wrench'][3:])).max()) for q in pairinternal],default=0)
 np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,displacement_mm=u,total_force_N=force,objective_internal_force_N=fi,reaction_N=lam,contact_gap_mm=gap,counterface_dual=beta)
 dump(out/'finite_ports.json',dict(bodies=body,rows=pair,internal_pair_maximum_torque_Nmm=pairmax))
 checks=dict(objective_energy=objective['energy_relative_error']<1e-8,objective_force=objective['force_covariance_relative_error']<1e-8,analytic_tangent=tangent_error<1e-6,energy_force=work_error<1e-5,all_rows_retained=D.shape[0]==len(lam),nonlinear_affine_equilibrium=converged,normal_gaps=float(gap[ni].min())>=-1e-9,nonnegative=float(lam[ni].min())>=-1e-9,conditional_cones=float((.4*lam[nix]-abs(lam[tix])).min())>=-1e-9,finite_body_wrenches=max(abs(np.array(q['external_finite_wrench'])).max() for q in body)<1e-8,internal_pair_torques=pairmax<1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_OBJECTIVE_ELASTICITY_SPLIT_TRACE_COUPLED_WITH_REMAINING_AFFINE_PORTS_NOT_RELEASE' if finite_split else 'ACTUAL_P1_OBJECTIVE_ELASTICITY_WITH_ALL_AFFINE_PORTS_PRECURSOR_NOT_FINITE_CONTACT_RELEASE',objective_split_trace=bool(finite_split),objective_split_rows=len(splitrows),task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_result=ref(src/'summary.json'),source_field=ref(src/'field.npz'),source_operator=stream_ref(opfile),field=ref(out/'field.npz'),iterations=ref(out/'iterations.json'),finite_ports=ref(out/'finite_ports.json'),objective=objective,checks={k:bool(v) for k,v in checks.items()},nonlinear_affine_equilibrium=converged,failure=failure,body_wrenches=body,internal_pair_maximum_torque_Nmm=pairmax,energy_Nmm=energy,maximum_displacement_mm=float(np.linalg.norm(u,axis=1).max()),original_energy_Nmm=summary['elastic_energy_Nmm'],original_finite_wrench_error_Nmm=summary['max_finite_deformed_wrench_N_Nmm'],all_contact_rows=m,active_rows=len(active),h_mm=summary['h_mm'],contact_size_mm=summary['contact_size_mm'],newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Same actual102part candidate; actual Front/Back tetra and load/contact rows. No manufacturing CAD changed. Same conditional E69GPa/nu.3; StVK is objective geometric extension, not delivered material qualification.','All capture/bolt/PET/Guard rows retained; optional objective split trace includes full normal derivative and contact Hessian, using fixed material pairs not closest sliding. Updated nodal positions measured. Affine row directions and dead carrier bore force are not yet finite objective contact pullbacks; external rail counterpart not deformed.','Active-set static allstick precursor only; cone violation is FAIL, not removed. No rod/Frame feedback, finite shaft pressure/axialstack, fullstroke or physical assembly release.','Original103wire and104mesh/finitetotalwrench failures preserved. No globalenergy/history/time.1percent/sourceallowables/preload/Stage1/final3Finger/all22 certification.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},body=body,pair_torque=pairmax)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
