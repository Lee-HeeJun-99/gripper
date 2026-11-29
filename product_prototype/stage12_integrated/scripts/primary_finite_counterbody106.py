"""Finite actual P1 cone/hexnut and capturedRail counterbody ports.
Reference-area, material-owned patch quadrature. Rigid poses are measured
least-squares fits, NOT imposed product supports or accepted equilibria.
Pressure LP is a necessary wrench allocation, never a contact constitutive law.
"""
import sys,json,shutil
import numpy as np
from scipy.linalg import qr,expm
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop,stream_ref
from primary_objective_frame105 import CP
TASK='goal_primary_endfloat103a_objective_bolt_rail_counterbody_and_unilateral_frame_feedback106'

def fit_pose(X,x,center):
 # All distinct footprint nodes, no pressure-dependent pose fit.
 xc=X.mean(0);yc=x.mean(0);U,_,V=np.linalg.svd((X-xc).T@(x-yc));R=V.T@np.diag([1.,1.,np.linalg.det(V.T@U.T)])@U.T
 return yc+R@(center-xc),R

def plane_port(x,weights,anchor,normal,center,R):
 """Gap and exact gradients for node translations and spatial rigid twist."""
 n=R@normal;a=center+R@anchor;q=weights@x;r=q-center
 gap=n@(q-a);Jx=weights[:,None]*n;Jc=-n;Jtheta=np.cross(n,r)
 return gap,Jx,np.r_[Jc,Jtheta]

def allocate(points,normals,areas,target):
 W=np.r_[(normals*areas[:,None]).T,np.cross(points,normals*areas[:,None]).T]
 # Preserve all six equations. Rank deficiency is diagnosed, never dropped.
 scales=np.r_[np.ones(3),np.ones(3)/10];A=W*scales[:,None];b=target*scales
 fit=linprog(np.r_[np.zeros(len(areas)),1.],A_ub=np.c_[np.eye(len(areas)),-np.ones(len(areas))],b_ub=np.zeros(len(areas)),A_eq=np.c_[A,np.zeros(6)],b_eq=b,bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
 return fit, W

def main(tag,objective):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/objective;s=json.loads((src/'summary.json').read_text());assert ref(CP)==s['candidate_reference'];base=REPO/s['source_result']['path'];bs=json.loads(base.read_text());f=np.load(src/'field.npz');b=np.load(base.parent/'field.npz');p=f['points_mm'];x=p+f['displacement_mm'];off=int(b['body_offset'][1]);nc=bs['contact_rows'];lam=f['reaction_N'];nuts=json.loads((base.parent/'bolt_ports.json').read_text());features=json.loads((base.parent/'capture_features.json').read_text());opfile=REPO/json.loads((base.parent/'operator.json').read_text())['raw_operator']['path'];D=np.load(opfile)['force_pullback'];cad=json.loads(CP.read_text());assert all(ref(REPO/r['path'])==r for r in cad['part_references'].values())
 nodal=np.zeros_like(x);oldbolt=np.zeros_like(x);patches=[];bolts=[];checks=[];maxder=0.;maxwork=0.;maxrot=0.;eps=1e-6;origin=np.array([50.4,0.,-97.5]);Q=Rotation.from_rotvec([.23,-.17,.31]).as_matrix();shift=np.array([11.,-7.,3.]);rng=np.random.default_rng(106)
 for bi,y in enumerate([-9.5,9.5]):
  center=np.array([50.2,y,-88.]);tri=b['boundary_triangles_0'];rad=np.linalg.norm(p[:off,1:]-[y,-88],axis=1);ids=tri[np.all(abs(rad[tri]+p[tri,0]-50.2)<1e-6,axis=1)&np.all((p[tri,0]>=47.2-1e-7)&(p[tri,0]<=48.5+1e-7),axis=1)];assert len(ids)
  records=[]
  for nd in ids:
   v=p[nd];cr=np.cross(v[1]-v[0],v[2]-v[0]);area=np.linalg.norm(cr)/2;n=cr/(2*area);c=v.mean(0);desired=c-center;desired[0]=np.linalg.norm(desired[1:]);n*=1 if n@desired>0 else -1
   records.append(dict(kind='conical_head',nodes=nd,weights=np.ones(3)/3,area=area,normal=n,anchor=c-center))
  nut=nuts[bi]
  for row in nut['patches']:
   nd=np.array(row['nodes'])+off;w=np.array(row['weights']);records.append(dict(kind='hexnut_plane',nodes=nd,weights=w,area=row['area_mm2'],normal=np.array([-1.,0,0]),anchor=w@p[nd]-center))
  unique=np.unique(np.concatenate([r['nodes'] for r in records]));c,R=fit_pose(p[unique],x[unique],center);rows=[];oldbolt+=D[nc+bi].reshape(-1,3)*lam[nc+bi]
  for r in records:
   nd=r['nodes'];w=r['weights'];xx=x[nd];gap,J,jr=plane_port(xx,w,r['anchor'],r['normal'],c,R);n=R@r['normal'];qp=w@xx
   # Independent central directional derivative; rigid rotation is spatial.
   dx=rng.normal(size=(3,3));dc=rng.normal(size=3);dw=rng.normal(size=3)
   gp=plane_port(xx+eps*dx,w,r['anchor'],r['normal'],c+eps*dc,Rotation.from_rotvec(eps*dw).as_matrix()@R)[0];gm=plane_port(xx-eps*dx,w,r['anchor'],r['normal'],c-eps*dc,Rotation.from_rotvec(-eps*dw).as_matrix()@R)[0]
   central_error=abs((gp-gm)/(2*eps)-(np.sum(J*dx)+jr@np.r_[dc,dw]))
   # Complex-step independent rigid exponential avoids subtracting ~100mm
   # coordinates at the 1e-14mm scale. Original central FAIL stays archived.
   z=1j*1e-25;wx,wy,wz=dw;sk=np.array([[0,-wz,wy],[wz,0,-wx],[-wy,wx,0]])
   gc=plane_port(xx+z*dx,w,r['anchor'],r['normal'],c+z*dc,expm(z*sk)@R)[0]
   der=abs(np.imag(gc)/1e-25-(np.sum(J*dx)+jr@np.r_[dc,dw]));maxder=max(maxder,float(der));work=np.r_[J.sum(0)+jr[:3],np.cross(xx-c,J).sum(0)+jr[3:]];maxwork=max(maxwork,float(abs(work).max()))
   gr,Jr,jrr=plane_port(xx@Q.T+shift,w,r['anchor'],r['normal'],Q@c+shift,Q@R);maxrot=max(maxrot,abs(float(gr-gap)),float(abs(Jr-J@Q.T).max()),float(abs(jrr[:3]-Q@jr[:3]).max()),float(abs(jrr[3:]-Q@jr[3:]).max()))
   rows.append(dict(kind=r['kind'],nodes=nd.tolist(),weights=w.tolist(),reference_area_mm2=float(r['area']),reference_anchor_mm=r['anchor'].tolist(),reference_normal=r['normal'].tolist(),gap_mm=float(gap),point_mm=qp.tolist(),normal=n.tolist(),node_gradient=J.tolist(),rigid_twist_gradient=jr.tolist()))
  # Finite follower pressure resultants, original actual tension retained.
  tension=float(lam[nc+bi]);bodyforce=np.zeros_like(x);alloc=[];bolt_wrench=np.zeros(6)
  for kind,sign in [('conical_head',1),('hexnut_plane',-1)]:
   indices=[i for i,r in enumerate(rows) if r['kind']==kind];rr=[rows[i] for i in indices];pts=np.array([r['point_mm'] for r in rr]);nn=np.array([r['normal'] for r in rr]);aa=np.array([r['reference_area_mm2'] for r in rr]);force=sign*tension*R[:,0];target=np.r_[force,np.cross(c,force)];fit,W=allocate(pts,nn,aa,target)
   entry=dict(kind=kind,success=bool(fit.success),status=int(fit.status),message=fit.message,all_six_wrench_equations=True,patches=len(rr),target_N_Nmm=target.tolist())
   if fit.success:
    pr=fit.x[:-1];entry.update(pressure_MPa=pr.tolist(),maximum_pressure_MPa=float(pr.max()),six_wrench_residual_N_Nmm=float(abs(W@pr-target).max()),minimum_gap_mm=min(r['gap_mm'] for r in rr),maximum_loaded_gap_mm=max(abs(r['gap_mm']) for r,pres in zip(rr,pr) if pres>1e-12),maximum_complementarity_Nmm=max(abs(r['gap_mm'])*pres*r['reference_area_mm2'] for r,pres in zip(rr,pr)))
    for r,pres in zip(rr,pr):
     nd=np.array(r['nodes']);fp=pres*r['reference_area_mm2']*np.array(r['node_gradient']);np.add.at(bodyforce,nd,fp);bolt_wrench+=pres*r['reference_area_mm2']*np.array(r['rigid_twist_gradient'])
   alloc.append(entry)
  nodal+=bodyforce;patches.extend(rows);bodyw=np.r_[bodyforce.sum(0),np.cross(x-c,bodyforce).sum(0)];closure=bodyw+bolt_wrench
  bolts.append(dict(y_mm=y,source_bolt_STEP=cad['part_references']['F0_TERMINAL_FLUSH_BOLT_'+str(y)],source_nut_STEP=cad['part_references']['F0_TERMINAL_FLUSH_NUT_'+str(y)],measured_fit_center_mm=c.tolist(),measured_fit_rotation=R.tolist(),fit_is_equilibrium=False,actual_tension_N=tension,allocations=alloc,body_wrench_at_fit_center_N_Nmm=bodyw.tolist(),rigid_bolt_wrench_N_Nmm=bolt_wrench.tolist(),full_action_reaction_residual_N_Nmm=float(abs(closure).max()),reference_hex_mesh_area_mm2=nut['mesh_clipped_area_mm2'],actual_BRep_hex_shared_area_mm2=nut['BRep_shared_area_mm2']))
 # Rail ports retain ALL original physical planes and exact 6DOF counterpart.
 rails=[];railforce=np.zeros_like(x);railw=np.zeros(6);railcenter=np.array([50.4,0,-97.5]);RR=np.eye(3)
 for i,r in enumerate(features):
  if not r['kind'].startswith('Rigid_Rail_'):continue
  term=r['terms'][0];nd=np.array(term['nodes'])+(off if term['body'] else 0);w=np.array(term['weights']);anchor=np.array(r['point_mm'])-railcenter;normal=np.array(term['normal']);gap,J,jr=plane_port(x[nd],w,anchor,normal,railcenter,RR);fp=lam[i]*J;np.add.at(railforce,nd,fp);railw+=lam[i]*jr;tw=np.r_[fp.sum(0),np.cross(x[nd]-railcenter,fp).sum(0)]+lam[i]*jr;maxwork=max(maxwork,float(abs(tw).max()));rails.append(dict(original_row=i,kind=r['kind'],gap_mm=float(gap),reaction_N=float(lam[i]),rigid_twist_gradient=jr.tolist(),nodes=nd.tolist(),node_gradient=J.tolist()))
 railbody=np.r_[railforce.sum(0),np.cross(x-railcenter,railforce).sum(0)];change=nodal-oldbolt;residual=f['objective_internal_force_N']-(f['total_force_N']+change)
 np.savez_compressed(out/'field.npz',points_mm=x,finite_bolt_force_N=nodal,original_affine_bolt_force_N=oldbolt,force_change_N=change,uncoupled_body_force_residual_N=residual,rail_body_force_N=railforce)
 dump(out/'patches.json',patches);dump(out/'bolts.json',bolts);dump(out/'rail_ports.json',rails)
 checks=dict(all102_actual_CAD_hashes=True,all_actual_head_hex_patches_retained=True,exact_node_and_rigid_work_pullback=maxder<1e-8,common_finite_rotation_covariance=maxrot<1e-8,full_action_reaction_work=maxwork<1e-8,all_original_rail_rows=len(rails)==sum(r['kind'].startswith('Rigid_Rail_') for r in features))
 physical=dict(all_pressure_allocations_feasible=all(a['success'] for b0 in bolts for a in b0['allocations']),rigid_head_nut_surface_complementarity=False,rod_carrier_frame_recoupled=False,accepted_product_equilibrium=False)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_HEAD_HEXNUT_AND_RAIL_COUNTERBODY_PORTS_IMPLEMENTED_PRESSURE_ALLOCATION_NOT_CONTACT_EQUILIBRIUM',task_id=TASK,candidate_reference=ref(CP),source_result=ref(src/'summary.json'),source_features=ref(base.parent/'capture_features.json'),source_bolt_patches=ref(base.parent/'bolt_ports.json'),source_operator=stream_ref(opfile),producer=ref(out/'producer.py'),field=ref(out/'field.npz'),patches=ref(out/'patches.json'),bolts=ref(out/'bolts.json'),rail_ports=ref(out/'rail_ports.json'),checks=checks,physical_checks=physical,maximum_directional_derivative_error=maxder,maximum_rotation_error=maxrot,maximum_action_reaction_work_error=maxwork,bolt_patch_count=len(patches),rail_row_count=len(rails),bolt_results=bolts,rail_rigid_counterbody_wrench_N_Nmm=railw.tolist(),rail_body_wrench_N_Nmm=railbody.tolist(),rail_action_reaction_error_N_Nmm=float(abs(railw+railbody).max()),maximum_nodal_force_change_N=float(abs(change).max()),uncoupled_body_force_residual_N=float(abs(residual).max()),h_mm=s['h_mm'],contact_size_mm=s['contact_size_mm'],manufacturing_CAD_changed_files=[],newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Actual cone triangular facets and clipped source hexnut patches retained. Reference-area fixed material trace, not exact smooth cone/closest sliding or pressure convergence. Nut mesh/BRep area discrepancy explicitly retained.','Bolt common pose is measured least-squares fit to actual deformed footprint nodes, NOT imposed physical constraint or solved pose. Pressure LP is a necessary six-wrench distribution, not actual pressure/contact law or capacity.','Both bodies and explicit rigid counterbody receive exact scalar-gap derivatives. No residual force or invented balancing couple. Body pair alone is not a closed system when counterbody is excluded.','Original unilateral frame and split rows remain historical and unchanged. This one-way force replacement is not recoupled rod/carrier/Frame equilibrium. Gap/complementarity failures forbid equilibrium promotion.','Original mesh1percent/time.1percent/history/globalenergy/sourcepreload/material/mass/allowables/protectedpeak/duty/Stage1/final3Finger/all22 remain. No Stage3.']))
 print(json.dumps(dict(checks=checks,physical=physical,patches=len(patches),rails=len(rails),derivative=maxder,rotation=maxrot,work=maxwork,bolts=[dict(y_mm=b0['y_mm'],allocations=[{k:v for k,v in a.items() if k!='pressure_MPa'} for a in b0['allocations']]) for b0 in bolts],uncoupled_residual=float(abs(residual).max()))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
