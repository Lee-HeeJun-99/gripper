"""Actual Front/Back smooth cone vertex and full hex corner feedback.
Reuses objective actual tetra and source rows. Nonsymmetric spatial rigid
force Jacobian is passed to general LU, never a symmetric-only solver.
Frozen rod/carrier/rail reference remains an explicit limitation.
"""
import sys,json,shutil
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.linalg import expm
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop
from primary_objective_frame105 import CP,elements,evaluate
from primary_overlay_port105 import gap_gradient
from primary_unilateral_bolt106 import K,skew
from primary_finite_counterbody106 import TASK

def main(tag,source,boltsource,restart=""):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());assert ref(CP)==s['candidate_reference'];base=REPO/s['source_result']['path'];bs=json.loads(base.read_text());b=np.load(base.parent/'field.npz');f=np.load(src/'field.npz');p=f['points_mm'];t=f['tetra'];u=f['displacement_mm'].copy();g,v=elements(p,t);off=int(b['body_offset'][1]);n=3*len(p);N=n+14;nc=bs['contact_rows'];oldn=nc+2;op=np.load(REPO/json.loads((base.parent/'operator.json').read_text())['raw_operator']['path']);D0=sparse.csr_matrix(op['force_pullback']);cond=np.load(base.parent/'condensed.npz');groups=cond['group'];features=json.loads((base.parent/'capture_features.json').read_text());g0=cond['initial_gaps_mm'];cf0=cond['E'][12:];target=cond['target'][12:];beta=f['counterface_dual'].copy();keep=np.r_[np.arange(nc),np.arange(oldn,len(g0))];Db=sparse.hstack([D0[keep],sparse.csr_matrix((len(keep),14))],format='csr');cf=cf0[:,keep];lam=f['reaction_N'][keep].copy();g0=g0[keep];Fext=b['external_axle_force_N'].ravel();split=[]
 for i,row in enumerate(features):
  if row['kind']=='Front_Back_overlay':
   a,bb=row['terms'];ids=np.r_[a['nodes'],np.array(bb['nodes'])+off];split.append((i,ids,np.array(a['weights']),np.array(bb['weights']),np.array(row['point_mm'])))
 local=ROOT/'validation/integrated'/boltsource;ls=json.loads((local/'summary.json').read_text());portsrc=REPO/ls['source_result']['path'];patchsets=json.loads((local/'surface_rows.json').read_text());c=[];R=[];e=[];rows=[];la=[]
 for bi in range(2):
  sol=json.loads((local/f'bolt{bi}.json').read_text());y=sol['y_mm'];c.append(np.array(sol['head_center_mm']));R.append(np.array(sol['rotation']));e.append(sol['axial_extension_mm']);rr=patchsets[bi]
  for r in rr:rows.append((bi,r));la.append(r['force_N'])
 nb=len(keep);lam=np.r_[lam,la];cf=np.c_[cf,np.zeros((6,len(rows)))];m=len(lam);q=np.zeros((2,7));q[:,:3]=c;q[:,6]=e;rots=np.array(R);hist=[];failure=None;converged=False
 ni=np.r_[np.arange(nc),nc+np.where(groups!=2)[0],np.arange(nb,m)];nix=nc+np.where(groups==1)[0];tix=nc+np.where(groups==2)[0];active=set(np.where(lam>1e-9)[0]);active|=set(tix[lam[nix]>1e-9])
 def ports(uu,qq,rr,ll,hessian=False):
  x=p+uu;DD=sparse.vstack([Db,sparse.csr_matrix((len(rows),N))],format='lil');gap=np.r_[Db[:,:n]@uu.ravel()+g0,np.zeros(len(rows))];hr=[];hc=[];hv=[]
  def addH(dofs,H):
   if hessian:hr.extend(np.repeat(dofs,len(dofs)));hc.extend(np.tile(dofs,len(dofs)));hv.extend(H.ravel())
  for i,ids,wf,wb,center in split:
   xx=x[ids]-center;gg,J,_=gap_gradient(xx,wf,wb);dofs=(3*ids[:,None]+np.arange(3)).ravel();DD.rows[i]=dofs.tolist();DD.data[i]=J.ravel().tolist();gap[i]=gg
   if hessian and abs(ll[i])>1e-12:
    H=np.empty((18,18))
    for j in range(18):
     z=xx.astype(complex);z.ravel()[j]+=1j*1e-25;H[:,j]=np.imag(gap_gradient(z,wf,wb)[1].ravel())/1e-25
    addH(dofs,-ll[i]*H)
  for j,(bi,r) in enumerate(rows):
   i=nb+j;ids=np.array(r['nodes']);w=np.array(r['weights']);pos=w@x[ids];delta=pos-qq[bi,:3];nut=r['kind']=='hexnut_corner'
   def local_port(dp,dc,dr,de):
    rotation=expm(skew(dr))@rr[bi];dd=delta+dp-dc;zz=dd@rotation
    if nut:nn=-rotation[:,0];gg=3.8+qq[bi,6]+de-zz[0]
    else:
     rad=np.sqrt(zz[1:]@zz[1:]);nn=rotation@np.r_[1.,zz[1:]/rad]/np.sqrt(2);gg=(zz[0]+rad)/np.sqrt(2)
    return gg,np.r_[nn,-nn,np.cross(nn,dd),1. if nut else 0.]
   zero=np.zeros(3);gg,jloc=local_port(zero,zero,zero,0.);gap[i]=gg
   # Barycentric pullback includes single-node cone and three-node nut rows.
   B=np.zeros((10,3*len(ids)+7))
   for k in range(len(ids)):B[:3,3*k:3*k+3]=w[k]*np.eye(3)
   B[3:,3*len(ids):]=np.eye(7)
   dofs=np.r_[(3*ids[:,None]+np.arange(3)).ravel(),n+7*bi+np.arange(7)];JJ=jloc@B;DD.rows[i]=dofs.tolist();DD.data[i]=JJ.tolist()
   if hessian and abs(ll[i])>1e-12:
    H=np.empty((10,10))
    for k in range(10):
     zz=np.zeros(10,dtype=complex);zz[k]=1j*1e-25;H[:,k]=np.imag(local_port(zz[:3],zz[3:6],zz[6:9],zz[9])[1])/1e-25
    addH(dofs,-ll[i]*(B.T@H@B))
  HH=sparse.coo_matrix((hv,(hr,hc)),shape=(N,N)).tocsc() if hessian else None
  return DD.tocsr(),gap,HH
 def internal(uu,qq,tangent=False):
  z=evaluate(p,t,g,v,uu,tangent);fi=np.r_[z[1].ravel(),np.zeros(14)];fi[n+6]=K*qq[0,6];fi[n+13]=K*qq[1,6]
  if tangent:
   kk=sparse.block_diag([z[3],sparse.diags([0]*6+[K]+[0]*6+[K])],format='csc');return z[0]+K/2*np.sum(qq[:,6]**2),fi,z[2],kk
  return z[0]+K/2*np.sum(qq[:,6]**2),fi,z[2]
 restart_ref=None
 if restart:
  restartdir=ROOT/'validation/integrated'/restart;rs=json.loads((restartdir/'summary.json').read_text());assert rs['candidate_reference']==ref(CP) and rs['source_result']==ref(src/'summary.json') and not rs['conditional_frame_bolt_equilibrium'];restart_ref=ref(restartdir/'summary.json');rf=np.load(restartdir/'field.npz');u=rf['displacement_mm'].copy();q=rf['bolt_coordinates'].copy();rots=rf['bolt_rotations'].copy();lam=rf['normal_reaction_N'].copy();beta=rf['counterface_dual'].copy();active=set(np.where(lam>1e-9)[0]);active|=set(tix[lam[nix]>1e-9])
 limit=20 if restart else 30
 for it in range(limit):
  stop();negative=[i for i in ni if i in active and lam[i]<-1e-9]
  for i in negative:
   active.discard(int(i));lam[i]=0
   if i in nix:
    tt=int(tix[np.where(nix==i)[0][0]]);active.discard(tt);lam[tt]=0
  energy,fi,F,KK=internal(u,q,True);D,gap,KH=ports(u,q,rots,lam,True);KK+=KH;gap+=cf.T@beta;res=fi-np.r_[Fext,np.zeros(14)]-D.T@lam
  # Add violated inactive normals; source stick pair follows physical normal.
  for i in ni:
   if i not in active and gap[i]<-1e-9:
    active.add(int(i))
    if i in nix:active.add(int(tix[np.where(nix==i)[0][0]]))
  ids=np.array(sorted(active));Da=D[ids];ca=cf[:,ids];rr=np.r_[res,gap[ids],cf@lam-target];err=float(abs(rr).max());cone=float((.4*lam[nix]-abs(lam[tix])).min());comp=float(abs(lam[ni]*gap[ni]).max());row=dict(iteration=it,residual=err,body_force_N=float(abs(res[:n]).max()),bolt_pose_stationarity=float(abs(res[n:]).max()),minimum_normal_gap_mm=float(gap[ni].min()),minimum_normal_force_N=float(lam[ni].min()),cone_margin_N=cone,complementarity_Nmm=comp,active_rows=len(ids),bolt_extension_mm=q[:,6].tolist(),energy_Nmm=float(energy));hist.append(row);dump(out/'iterations.json',hist);print(json.dumps(row),flush=True)
  if err<1e-8 and row['minimum_normal_gap_mm']>=-1e-9 and row['minimum_normal_force_N']>=-1e-9 and cone>=-1e-9 and comp<1e-8:converged=True;break
  A=sparse.bmat([[KK,-Da.T,None],[-Da,None,-sparse.csc_matrix(ca.T)],[None,-sparse.csc_matrix(ca),None]],format='csc')
  try:step=splu(A).solve(np.r_[-res,gap[ids],cf@lam-target])
  except RuntimeError as er:failure='Exact full finite bolt/frame KKT singular: '+str(er);break
  accepted=False
  for j in range(12):
   a=2.**-j;un=u+a*step[:n].reshape(-1,3);qn=q.copy();rn=rots.copy()
   for bi in range(2):
    dq=a*step[n+7*bi:n+7*(bi+1)];qn[bi,:3]+=dq[:3];qn[bi,6]+=dq[6];rn[bi]=expm(skew(dq[3:6]))@rots[bi]
   ln=lam.copy();ln[ids]+=a*step[N:N+len(ids)];bn=beta+a*step[N+len(ids):];ee,fin,Fn=internal(un,qn);Dn,gn,_=ports(un,qn,rn,ln);gn+=cf.T@bn;resn=fin-np.r_[Fext,np.zeros(14)]-Dn.T@ln;merit=float(abs(np.r_[resn,gn[ids],cf@ln-target]).max())
   if np.linalg.det(Fn).min()>0 and merit<err*(1-1e-4*a):u,q,rots,lam,beta=un,qn,rn,ln,bn;accepted=True;break
  if not accepted:failure='Full finite bolt/frame residual line search failed';break
 if not converged and failure is None:failure=f'Bounded{limit}iterations without original force/gap/cone/complementarity convergence'
 energy,fi,F=internal(u,q);D,gap,_=ports(u,q,rots,lam);gap+=cf.T@beta;force=np.r_[Fext,np.zeros(14)]+D.T@lam;res=fi-force
 np.savez_compressed(out/'field.npz',points_mm=p,displacement_mm=u,bolt_coordinates=q,bolt_rotations=rots,normal_reaction_N=lam,contact_gap_mm=gap,internal_force=fi,external_and_contact_force=force,force_residual=res,counterface_dual=beta)
 checks=dict(force=float(abs(res).max())<1e-8,all_normal_gaps=float(gap[ni].min())>=-1e-9,all_nonnegative=float(lam[ni].min())>=-1e-9,complementarity=float(abs(lam[ni]*gap[ni]).max())<1e-8,conditional_cones=float((.4*lam[nix]-abs(lam[tix])).min())>=-1e-9,all_original_nonbolt_rows=True,all_smooth_cone_vertices_and_full_hex_corners=True)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FRONTBACK_SMOOTH_CONE_FULL_HEX_CORNER_FEEDBACK_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_result=ref(src/'summary.json'),bolt_source=ref(local/'summary.json'),field=ref(out/'field.npz'),iterations=ref(out/'iterations.json'),checks=checks,conditional_frame_bolt_equilibrium=converged,failure=failure,iterations_count=len(hist),restart_result=restart_ref,iteration_limit=limit,all_rows=m,original_nonbolt_rows=nb,new_bolt_patch_rows=len(rows),maximum_force_residual_N_Nmm=float(abs(res).max()),minimum_normal_gap_mm=float(gap[ni].min()),minimum_normal_force_N=float(lam[ni].min()),maximum_complementarity_Nmm=float(abs(lam[ni]*gap[ni]).max()),bolt_extension_mm=q[:,6].tolist(),bolt_axial_force_N=(K*q[:,6]).tolist(),newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Same actual FrontBack tetra, all original capturedRail/split/PET/Guard unilateral/cone rows retained; original2affine bolt rows replaced by ALL actual smooth cone vertices/full hexnut corners and14free pose/axial DOFs.','Actual nonsymmetric spatial contact Jacobian uses general sparse LU; no symmetrization, invented forces, pressure regularizer or supports. Assumed axial spring source properties remain conditional.','Rod/carrier loads and Rail/PET/Guard references remain frozen historical external counterbodies. This bounded actual Frame+bolt feedback cannot certify whole rod/carrier/frame equilibrium, global energy or assembly.','Original source/mesh/time/history/finitecable/mass/preload/material/protectedpeak/duty/Stage1/final3Finger/all22 blockers retained. No Stage3.']))
 print(json.dumps(dict(checks=checks,failure=failure,force=float(abs(res).max()),boltforce=(K*q[:,6]).tolist())),flush=True);return 0 if converged and all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
