"""Reuse existing objective Biot tetra law and actual split-triangle normal pullback.
Saved linear field remains an unsolved contrast; no new general simulator.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_corotated_support import Support
from primary_terminal_pair93d import stop

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());f=np.load(REPO/d['field']['path']);cond=np.load(REPO/d['condensed']['path']);u=f['displacement_mm'].ravel();offset=f['body_offset'];p=[f['points_0_mm'],f['points_1_mm']];tet=[f['tetra_0'],f['tetra_1']];model=Support.__new__(Support);model.N=len(u);model.bodies={}
 for i,name in enumerate(['Front','Back']):
  X=p[i];t=tet[i];dx=X[t[:,1:]]-X[t[:,0,None]];inv=np.linalg.inv(dx);V=abs(np.linalg.det(dx))/6;gr=np.concatenate([-inv.sum(2)[:,None,:],inv.transpose(0,2,1)],axis=1);model.bodies[name]=dict(X=X,t=t,inv=inv,V=V,gr=gr,offset=3*int(offset[i]),lam=69000*.3/(1.3*.4),mu=69000/2.6)
 El,gl,lr=model.elastic(u,False);E,ge,er=model.elastic(u,True);linearerr=float(abs(gl-f['independent_internal_force_N'].ravel()).max());features=json.loads((REPO/d['capture_features']['path']).read_text());pressure=cond['reaction_N'][:len(features)];split=[(j,q) for j,q in enumerate(features) if q['kind']=='Front_Back_overlay'];assert split
 def contact(v):
  xx=[p[i]+v[3*offset[i]:3*(offset[i]+len(p[i]))].reshape(-1,3) for i in range(2)];gap=[];g=np.zeros_like(v);old=np.zeros_like(v);minarea=float('inf')
  for j,q in split:
   stop();a,b=q['terms'];assert a['body']==0 and b['body']==1;na=np.array(a['nodes']);nb=np.array(b['nodes']);wa=np.array(a['weights']);wb=np.array(b['weights']);xa=wa@xx[0][na];xb=wb@xx[1][nb];tri=xx[1][nb];e1=tri[1]-tri[0];e2=tri[2]-tri[0];cr=np.cross(e1,e2);ar=np.linalg.norm(cr);minarea=min(minarea,ar);sg=1 if cr@np.array(b['normal'])>0 else -1;normal=cr*sg/ar;delta=xb-xa;gap.append(float(delta@normal));k=(delta-normal*(normal@delta))/ar*sg;a1=np.cross(e2,k);a2=np.cross(k,e1);extra=np.array([-a1-a2,a1,a2]);force=pressure[j]
   for node,w in zip(na,wa):g[3*node:3*node+3]+=-w*normal*force;old[3*node:3*node+3]+=-w*np.array(b['normal'])*force
   for node,w,ex in zip(nb,wb,extra):
    ix=3*(offset[1]+node);g[ix:ix+3]+=(w*normal+ex)*force;old[ix:ix+3]+=w*np.array(b['normal'])*force
  return np.array(gap),g,old,minarea
 gaps,gc,oldc,minarea=contact(u);weights=np.array([pressure[j] for j,q in split]);xyz=np.concatenate(p);defw=lambda ff:np.r_[ff.reshape(-1,3).sum(0),np.cross(xyz+u.reshape(-1,3),ff.reshape(-1,3)).sum(0)]
 rng=np.random.default_rng(96);fd=[]
 for j in range(3):
  direction=rng.normal(size=len(u));direction/=np.max(abs(direction));h=8e-4
  def scalar(v):return model.elastic(v,True)[0]+weights@contact(v)[0]
  analytic=float((ge+gc)@direction);central=[]
  for step in [h,h/2,h/4,h/8]:central.append(float((scalar(u+step*direction)-scalar(u-step*direction))/(2*step)))
  R4=[(4*central[k+1]-central[k])/3 for k in range(3)];R6=[(16*R4[k+1]-R4[k])/15 for k in range(2)];estimate=R6[-1];fd.append(dict(analytic_N=analytic,h_start_mm=h,central_N=central,Richardson4_N=R4,Richardson6_N=R6,error_N=abs(analytic-estimate),last_extrapolation_change_N=abs(R6[-1]-R6[-2])))
 from scipy.spatial.transform import Rotation
 rigid=[]
 for angle,shift in [([.0003,-.0002,.0004],[0,0,0]),([.3,-.2,.4],[1.2,-.4,3.1])]:
  R=Rotation.from_rotvec(angle).as_matrix();un=((xyz+u.reshape(-1,3))@R.T+shift-xyz).ravel();en,gn,_=model.elastic(un,True);gg,gcn,_,_=contact(un);rigid.append(dict(angle_rad=angle,energy_relative=abs(en-E)/max(abs(E),1e-30),split_gap_error_mm=float(abs(gg-gaps).max()),internal_current_moment_Nmm=float(abs(np.cross(xyz+un.reshape(-1,3),gn.reshape(-1,3)).sum(0)).max()),split_current_moment_Nmm=float(abs(np.cross(xyz+un.reshape(-1,3),gcn.reshape(-1,3)).sum(0)).max())))
 totalelasticw=defw(ge);splitw=defw(gc);oldsplitw=defw(oldc);diff=float(abs(ge-gl).max());field=out/'objective_contrast.npz';np.savez_compressed(field,displacement_mm=u.reshape(-1,3),linear_internal_N=gl.reshape(-1,3),objective_internal_N=ge.reshape(-1,3),objective_split_pullback_N=gc.reshape(-1,3),linear_split_pullback_N=oldc.reshape(-1,3),objective_split_gaps_mm=gaps)
 checks=dict(same_actual_source_candidate=ref(REPO/d['candidate_reference']['path'])==d['candidate_reference'],existing_linear_operator_reproduced=linearerr<1e-8,actual_split_triangle_nondegenerate=minarea>1e-12,objective_elastic_force_moment=float(abs(totalelasticw).max())<1e-8,objective_split_force_moment=float(abs(splitw).max())<1e-8,combined_virtual_work=max(q['error_N'] for q in fd)<1e-8,finite_rigid_elastic=max(q['energy_relative'] for q in rigid)<1e-8,finite_rigid_split_gap=max(q['split_gap_error_mm'] for q in rigid)<1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_NEW_CROSSBAR_OBJECTIVE_ELASTIC_AND_SPLIT_NORMAL_PULLBACK_PRIMITIVES_NOT_EQUILIBRIUM',task_id='goal_primary_crossbar96d_constructive_toolcompatible_ear_blend_and_objective_contact_coupling97',candidate_reference=d['candidate_reference'],producer=ref(out/'producer.py'),source=ref(src),reused_objective_law=ref(ROOT/'scripts/primary_corotated_support.py'),field=ref(field),checks={k:bool(v) for k,v in checks.items()},split_rows=len(split),linear_operator_error_N=linearerr,linear_energy_Nmm=El,objective_energy_Nmm=E,objective_force_change_N=diff,objective_internal_wrench_N_Nmm=totalelasticw.tolist(),objective_split_wrench_N_Nmm=splitw.tolist(),old_split_wrench_N_Nmm=oldsplitw.tolist(),split_pullback_force_change_N=float(abs(gc-oldc).max()),virtual_work=fd,finite_rigid=rigid,whole_system_release=False,newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,new_equilibrium_solved=False,limitations=['Reuses verified existing spectralBiot tetra law on newactualFront/Back, same typicalmaterial; constitutivecontrast not sourceallowable. Savedlinearfield is unsolved under new objectiveforce.','Actual deformed Backtriangle area-normal and derivative including owner-shape torque implemented for every existing matchedsplitoverlay row; no wholebodypolar substitute or correctiveforce.','Head/nut/bore/currentcurvedPET/object/capturedRail finite geometry/widthboundary and relativeinterpolation/elasticrodfeedback still need matched objective pulls before any equilibrium/capacity/globalenergy claim.','No contact topology transition handling, fullstroke/time/mesh/physicalmass/Stage1/3Finger/22gate qualification.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},force_change=diff,objective_wrench=totalelasticw.tolist(),split_wrench=splitw.tolist(),fd=fd)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
