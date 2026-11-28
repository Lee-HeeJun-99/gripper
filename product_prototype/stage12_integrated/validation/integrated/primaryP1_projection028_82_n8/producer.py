"""Actual P1 finite-pad / finite triangular-prism static load branch.
Object position is fixed, not fitted to each solution. No trajectory/friction history claim.
"""
import sys,json,shutil
from pathlib import Path
import numpy as np
from scipy.optimize import minimize,lsq_linear,root
from scipy.linalg import qr
from baseline_registry import ROOT,REPO,ref,sha,dump
import primary_tabs_rod80 as m
import primary_tabs_tangent80 as t
from primary_material_projection81b import install
m,t=install()
from primary_projection_cache82 import install as cache_install
m,t=cache_install(m,t)
from primary_module_design import route
OFFSET=np.array([-.0104,-.0075])
HALF=.0025

def ports(v,n,s):
 z=t.terminal(v,n);offset=OFFSET+np.array([0,s]);B=z[0][3][-1]+z[2]@offset;J=z[4].copy();J[:,n-1]+=z[3]@offset
 return B,J

def main(tag,n,plane,candidate):
 global OFFSET,HALF
 assert not(ROOT/'runtime/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports'/candidate/'definition.json';cad=json.loads(cp.read_text());assert len(cad['part_references'])==90
 OFFSET=np.array([.028-.0504,(-.104-.091)/2+.095]);HALF=(.104-.091)/2
 assert abs(m.L-.088)<1e-15 and abs(t.L-.088)<1e-15
 dump(out/'support_contract.json',dict(candidate_reference=ref(cp),Rail_root_Z_m=-.007,Rail_capture_start_Z_m=-.095,Rail_free_length_m=.088,Terminal_cable_XZ_m=[.043,-.092],guard_XZrange_m=[.028,-.104,-.091],Rail_tip_relative_guard_midpoint_XZ_m=OFFSET.tolist(),reason='Actual outboard tab capture starts atZ-95; old77mm idealcuff is NOT transferred. Backcontact/unilateral/connector compliance still unqualified.'))
 assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values())
 w=.1*9.80665/3;mu=.4
 dump(out/'inputs.json',dict(candidate_reference=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(Path(p)) for p in [m.__file__,t.__file__,ROOT/'scripts/primary_projection_cache82.py',ROOT/'scripts/primary_material_projection81b.py',ROOT/'scripts/primary_shoulders_domain80.py',ROOT/'scripts/primary_module_design.py',ROOT/'scripts/rod_point_jacobian.py',ROOT.parent/'stage2_load_transfer/scripts/finger_structure.py']],actual_pad_source=ref(ROOT/'validation/integrated/primaryP1_contactface78d/summary.json'),object=dict(shape='Finite regular triangular prism, three identical radial faces; hypothetical other two modules, not installed P1 hardware',local_face_X_m=plane,local_face_Y_range_m=[-float(np.sqrt(3)*plane),float(np.sqrt(3)*plane)],Z_range_m=[-.120,-.020],mass_kg=.1,gravity_m_s2=9.80665,center_of_mass_XYZ_m=[0,0,-.070],pose='Fixed for every command and both meshes; radial copies120degrees cancel horizontal force and moments only conditionally on equal contact states.',traction_on_finger_N=[None,0,-w],friction_coefficient_assumed=mu),contact='Two actual finite integral guard faces x28,y[-5.5,-3.5]/[3.5,5.5],z[-104,-91]mm. A rotated flat pad against a vertical plane touches its material edge, never a fictitious rotated uniform pressure. Both endpoint inequalities retained.',criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,mesh=.01,time=.001),limitations=['Single product only; symmetric3Finger object balance is a necessary conditional load construction, not actual3Finger release.','Equal traction across two2mm edge lines, zero torsional moment; edge pressure/stress and physical friction minimum unqualified.','Static friction force is imposed from gravity and tested against mu*N after equilibrium; no sticking trajectory or friction work/energy certificate.','IdealRoot,typical moduli,internal legacy contact witnesses; independent BRep/seam checks required.']))
 weights=1/np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 base=route(0)['free'];f0=m.state(np.zeros(4*n),n)[-1];rows=[];v=np.zeros(4*n)
 def gaps(x,dense=2):return np.r_[m.constraints(x,n,None,dense)[0],[ports(x,n,s)[0][0]-plane for s in [-HALF,HALF]]]
 def jac(x):return np.vstack([t.constraints_jac(x,n,None),*[ports(x,n,s)[1][0] for s in [-HALF,HALF]]])
 def cg(x):z=t.terminal(x,n);return -z[9]@z[6]
 dump(out/'seed_contract.json',dict(policy='Each command independently starts from declared positive constant-curvature geometric predictor with zero axial strain. No failed continuation state reused.',seed_type='geometric predictor, not equilibrium'))
 for deg in list(map(float,sys.argv[5:])) or [10]:
  v=np.r_[np.linspace(0,np.radians(deg),n+1)[1:],np.zeros(n),np.linspace(0,np.radians(deg)*m.LP/m.L,n+1)[1:],np.zeros(n)]
  assert not(ROOT/'runtime/STOP').exists()
  stroke=(base-route(deg)['free'])*.001;target=f0-stroke
  # For inward positive rotation the lower material edge is the contact edge.
  # Other endpoint remains an inequality and a wrong sign invalidates this branch.
  side=-HALF
  def grad(x):return t.gradient(x,n,0,m.E_RAIL,m.E_PET,m.width)+w*ports(x,n,side)[1][1]
  def obj(x):return (m.energy(x,n,0)[0]+w*ports(x,n,side)[0][1])/m.US
  m.EXTRA_POINTS=[];t.EXTRA_POINTS=[];history=[]
  for ex in range(10):
   m.EXTRA_POINTS=sorted(set(m.EXTRA_POINTS+m.feature_stations(v,n)));t.EXTRA_POINTS=m.EXTRA_POINTS.copy()
   sol=minimize(obj,v,jac=lambda x:grad(x)/m.US,method='SLSQP',bounds=[(-1.4,1.4)]*n+[(-100,100)]*n+[(-1.4,1.4)]*n+[(-100,100)]*n,constraints=[dict(type='ineq',fun=lambda x:gaps(x)/m.GS,jac=lambda x:jac(x)/m.GS),dict(type='eq',fun=lambda x:(m.state(x,n)[-1]-target)/m.GS,jac=lambda x:cg(x)/m.GS)],options=dict(ftol=1e-13,maxiter=250))
   v=sol.x;gg=gaps(v,24);history.append(dict(method='SLSQP',success=bool(sol.success),message=str(sol.message),iterations=int(sol.nit),minimum_gap_m=float(gg.min())))
   if gg.min()>=-1e-12:break
   labels=m.constraints(v,n,None,24)[1];i=int(gg.argmin())
   if i<len(labels):m.EXTRA_POINTS=sorted(set(m.EXTRA_POINTS+[labels[i][1]]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy()
  # Re-exchange exact material extrema after EVERY nonlinear polish, preserving all inequalities.
  for polish_exchange in range(10):
   m.EXTRA_POINTS=sorted(set(m.EXTRA_POINTS+m.feature_stations(v,n)));t.EXTRA_POINTS=m.EXTRA_POINTS.copy()
   t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g=gaps(v);J=jac(v);assert len(g)==len(J);active=np.flatnonzero(g<1e-8)
   fit=lsq_linear(np.column_stack([(J[active]*weights).T,-cg(v)*weights]),grad(v)*weights,bounds=(np.r_[np.zeros(len(active)),-np.inf],np.full(len(active)+1,np.inf)),tol=1e-13,max_iter=1000)
   ids=active[fit.x[:-1]>1e-10]
   if len(ids):
    C=cg(v);projected=J[ids]-np.outer(J[ids]@C,C)/(C@C);_,rr,piv=qr(projected.T,pivoting=True,mode='economic');rank=int(np.sum(abs(np.diag(rr))>1e-10));ids=ids[piv[:rank]]
   def eq(z):
    x=z[:4*n];return np.r_[(grad(x)-jac(x)[ids].T@z[4*n:-1]+cg(x)*z[-1])/1e-4,gaps(x)[ids]/m.GS,(m.state(x,n)[-1]-target)/m.GS]
   pol=root(eq,np.r_[v,np.zeros(len(ids)),fit.x[-1]],tol=1e-10);trial=pol.x[:4*n]
   adopt=bool(pol.success and np.isfinite(trial).all() and gaps(trial).min()>=-1e-9 and abs(m.state(trial,n)[-1]-target)<1e-9)
   history.append(dict(method='active_equality_Newton',success=bool(pol.success),message=str(pol.message),adopted=adopt,equation_norm=float(np.linalg.norm(eq(pol.x)))))
   if adopt:v=trial
   frozen=m.EXTRA_POINTS.copy();m.EXTRA_POINTS=sorted(set(frozen+m.feature_stations(v,n)));t.EXTRA_POINTS=m.EXTRA_POINTS.copy()
   exact_min=float(gaps(v).min());history.append(dict(method='postpolish_exact_feature_exchange',exchange=polish_exchange,minimum_gap_m=exact_min,features=len(m.EXTRA_POINTS)))
   if exact_min>=-1e-13:break
  t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g=gaps(v);J=jac(v);assert len(g)==len(J);active=np.flatnonzero(g<1e-8)
  fit=lsq_linear(np.column_stack([(J[active]*weights).T,-cg(v)*weights]),grad(v)*weights,bounds=(np.r_[np.zeros(len(active)),-np.inf],np.full(len(active)+1,np.inf)),tol=1e-13,max_iter=1000)
  lam=np.zeros(len(g));lam[active]=fit.x[:-1];T=float(fit.x[-1]);res=float(np.linalg.norm((grad(v)-J.T@lam+cg(v)*T)*weights));N=float(sum(lam[-2:]));B,JB=ports(v,n,side);z=t.terminal(v,n);P=z[5];direction=z[9];F=T*direction;Npoints=[ports(v,n,s)[0] for s in [-HALF,HALF]];RF=-(F+[N,-w]);RM=-float(np.cross(P-[.0504,-.007],F)+sum(np.cross(p-[.0504,-.007],[force,0]) for p,force in zip(Npoints,lam[-2:]))+np.cross(B-[.0504,-.007],[0,-w]));Q=P+direction*np.sqrt(np.linalg.norm(P-[0,.020])**2-.01125**2);MF=F;MM=float(np.cross(Q-[0,.020],F));loop=float(np.cross([.0504,-.007],RF)+RM+np.cross([0,.020],MF)+MM+sum(np.cross(p,[force,0]) for p,force in zip(Npoints,lam[-2:]))+np.cross(B,[0,-w]));dense=gaps(v,24)
  inside=bool(-.120<=B[1]<=-.020);edge_valid=bool(v[n-1]>=0 and lam[-2]>0 and lam[-1]<1e-8)
  ok=bool(res<1e-8 and dense.min()>=-1e-9 and abs(m.state(v,n)[-1]-target)<1e-9 and T>=0 and N>=0 and w<=mu*N and inside and edge_valid and max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399)
  pet_tip=t.terminal(v,n)[1][3][-1];rail_tip=t.terminal(v,n)[0][3][-1];local_tip=t.terminal(v,n)[2].T@(pet_tip-rail_tip)+[.0504,-.095]
  row=dict(PET_tip_terminal_XZ_m=local_tip.tolist(),PET_material_relative_travel_mm=float((-local_tip[1]-.0932)*1000),PET_to_lower_capture_remaining_mm=float((local_tip[1]+.095)*1000),command_angle_deg=deg,mesh=n,state=v.tolist(),extra_contact_stations_m=m.EXTRA_POINTS.copy(),stroke_mm=stroke*1000,tension_N=T,normal_N=N,normal_edge_forces_N=lam[-2:].tolist(),gravity_tangent_N=-w,contact_force_XZ_N=[N,-w],minimum_mu=w/N if N>0 else None,mu04_pass=bool(w<=mu*N),contact_edge_m=B.tolist(),contact_edges_m=[p.tolist() for p in Npoints],object_plane_X_m=plane,contact_gaps_m=g[-2:].tolist(),object_face_containment=inside,selected_edge_valid=edge_valid,actual_tip_angle_deg=float(np.degrees(v[n-1])),KKT_force_N=res,cable_error_m=float(m.state(v,n)[-1]-target),minimum_dense_gap_m=float(dense.min()),stored_energy_J=m.energy(v,n,0)[0],root_support_XZ_N=RF.tolist(),root_support_planar_Nm=RM,motor_support_XZ_N=MF.tolist(),motor_support_planar_Nm=MM,whole_force_N=float(np.linalg.norm(RF+MF+[N,-w])),whole_moment_Nm=loop,cable_port_m=P.tolist(),active_indices=active.tolist(),all_multipliers_N=lam.tolist(),conditional_static_branch_accepted=ok,optimizer=history)
  rows.append(row);dump(out/'cases.json',rows);print(json.dumps({k:row[k] for k in ['command_angle_deg','tension_N','normal_N','minimum_mu','KKT_force_N','conditional_static_branch_accepted']}),flush=True)
 dump(out/'summary.json',dict(status='FINITE_OBJECT_PAD_GRAVITY_STATIC_BRANCH_NOT_RELEASE',task_id='goal_primary_shoulders80d_exact_corner_and_structural_transfer82',candidate_reference=ref(cp),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),mesh=n,rows=len(rows),conditional_static_branches=sum(r['conditional_static_branch_accepted'] for r in rows),accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,SOFA_runs=0,actual_changed_CAD=[]))
 return 0 if all(r['conditional_static_branch_accepted'] for r in rows) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]))
