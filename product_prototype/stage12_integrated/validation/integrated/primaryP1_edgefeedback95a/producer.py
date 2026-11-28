"""Same actual P1: nonlinear rod/rotating-port feedback with existing Terminal QP.
Conditional nominal small-strain contact contrast, NOT finite contact certification.
No physical acceptance threshold or trusted gate source is changed.
"""
import sys,json,shutil,time
import numpy as np
import osqp
from scipy import sparse
from scipy.optimize import root
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_islands92c import m,t,point,interface,captured_interface,stop
from primary_module_design import route
TASK='goal_primary_gusset92a_finite_edge_pressure_and_material_owned_load_footprint95'
def main(tag,deg='40',seedtag='primaryP1_feedback94b'):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values())
 source=ROOT/'validation/integrated/primaryP1_pair93d_ports_h1';summary=json.loads((source/'summary.json').read_text());assert summary['candidate_reference']==ref(cp)
 for k in ['condensed','three_planar_ports','qp']:
  q=summary[k];assert ref(REPO/q['path'])==q
 ports=json.loads((REPO/summary['three_planar_ports']['path']).read_text());assert ref(REPO/ports['condensation']['path'])==ports['condensation'];c=np.load(REPO/summary['condensed']['path']);d=np.load(REPO/ports['condensation']['path']);H=c['H_mm_N'];E=c['rigid_pullback'];X=d['contact_cross_compliance_mm_N'];C=d['port_compliance_mm_N'];ER=d['rigid_force_target_per_N'];PR=d['port_rigid_pullback'];sel=json.loads((REPO/summary['qp']['path']).read_text())['selected_rigid_rows'];nc=len(H)-2;scale=.001
 solver=osqp.OSQP();solver.setup(P=sparse.csc_matrix(H/scale),q=c['h_mm']/scale,A=sparse.vstack([sparse.csc_matrix(E[sel]),sparse.eye(len(H))],format='csc'),l=np.r_[ER[sel]@d['reference_coefficients_N'],np.zeros(len(H))],u=np.r_[ER[sel]@d['reference_coefficients_N'],np.full(len(H),np.inf)],eps_abs=1e-12,eps_rel=1e-12,max_iter=200000,polishing=True,verbose=False)
 seedpath=ROOT/'validation/integrated'/seedtag/'cases.json';old=json.loads(seedpath.read_text())[0];n=old['mesh'];v=np.array(old['state']);deg=float(deg);w=.1*9.80665/3;target=m.state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(deg)['free'])*.001
 z=np.r_[v,old['normal_N'],old['tension_N'],old['corner_force_local_XZ_N'],old['corner_station_m']/m.LP,old['secondary_contact_normal_N'],old['secondary_contact_station_m']/m.LP,old['additional_contact_normal_N'],old['additional_contact_station_m']/m.LP]
 weights=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)];shift=np.array(old['port_shift_XZ_m']);original_terminal=t.terminal
 def geometry(v):
  q=original_terminal(v,n);r,p,R,dR,jr=q[:5];offset=np.array([-.0074,.003])+shift[1];P=r[3][-1]+R@offset;JP=jr.copy();JP[:,n-1]+=dR@offset;u=(P-[0,.020])/np.linalg.norm(P-[0,.020]);k=.01125/np.linalg.norm(P-[0,.020]);normal=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*normal;direction=(Q-P)/np.linalg.norm(Q-P);free=.01125*(np.pi/2-np.arctan2(normal[1],normal[0]))+np.linalg.norm(P-Q)-.016;off=np.array([-.0224,-.009])+shift[0];B=r[3][-1]+R@off;JB=jr.copy();JB[:,n-1]+=dR@off;return q,P,JP,direction,free,B,JB
 def components(z):
  v=z[:4*n];N,T,fx,fz=z[4*n:4*n+4];s=z[4*n+4]*m.LP;lc,sc,lc2,sc2=z[4*n+5:4*n+9].copy();sc*=m.LP;sc2*=m.LP;c,Jc,ds=point(v,n,s);q,P,JP,direction,free,B,JB=geometry(v);gc,J1,ds1,sr=interface(v,n,sc);gc2,J2,ds2,sr2=captured_interface(v,n,sc2);grad=t.gradient(v,n,0,m.E_RAIL,m.E_PET,m.width)+w*JB[1];res=grad-JB[0]*N-JP.T@direction*T-Jc.T@np.array([fx,fz])-J1*lc-J2*lc2
  return res,c,ds,gc,ds1,sr,gc2,ds2,sr2,free,B,q,JP,JB,direction
 def eq(z):
  stop();res,c,ds,gc,ds1,sr,gc2,ds2,sr2,free,B,*_=components(z);return np.r_[res/1e-4,(B[0]-.028)/m.GS,(free-target)/m.GS,(c-[.049,-.084]-shift[2])/m.GS,ds@z[4*n+2:4*n+4],gc/m.GS,ds1,gc2/m.GS,ds2]
 edge_rounds=[]
 def elastic(coef):
  from primary_finite_edges95d import main as edge_main
  it=len(edge_rounds);state_tag=tag+'_state'+str(it);state_dir=ROOT/'validation/integrated'/state_tag;state_dir.mkdir()
  fresh=dict(mesh=n,command_deg=deg,state=z[:4*n].tolist(),normal_N=float(z[4*n]),tension_N=float(z[4*n+1]),corner_force_local_XZ_N=z[4*n+2:4*n+4].tolist(),corner_station_m=float(z[4*n+4]*m.LP),secondary_contact_normal_N=float(z[4*n+5]),secondary_contact_station_m=float(z[4*n+6]*m.LP),additional_contact_normal_N=float(z[4*n+7]),additional_contact_station_m=float(z[4*n+8]*m.LP),complete_product_accepted=False)
  dump(state_dir/'cases.json',[fresh]);np.savez_compressed(state_dir/'coupled_state.npz',force_coefficients_N=coef,unknowns=z)
  edge_tag=tag+'_edge'+str(it);status=edge_main(edge_tag,state_source=state_tag,case_source=state_tag+'/cases.json');assert status==0
  ed=ROOT/'validation/integrated'/edge_tag;es=json.loads((ed/'summary.json').read_text());ff=np.load(REPO/es['field']['path']);modes=json.loads((REPO/es['trace_modes']['path']).read_text());counter=ff['counterface_dual'];dispfield=ff['displacement_mm'];reactions=ff['edge_reaction_N'];local=[np.array(next(q for q in modes if q['group']==i)['unit_force_XZ']) for i in range(3)]
  guard=-counter[12]*local[0]-counter[16]*local[2];pet=np.zeros(2);weight=0.
  for q,r in zip(modes,reactions):
   if q['group']==1:
    pet+=r*(np.array(q['weights'])@dispfield[np.array(q['nodes'])])[[0,2]];weight+=r
  pet/=weight;ax=d['force_basis_N'][:,2:4].T@dispfield.ravel();disp=np.r_[guard,-ax[0],ax[1],-pet];lam=ff['normal_force_N'];alpha=counter[:12];gap=ff['contact_gap_mm'][:len(H)];qp=json.loads((ed/'qp.json').read_text());info=type('Info',(),dict(iter=qp['iterations'],status=qp['status']))()
  edge_rounds.append(dict(iteration=it,result=ref(ed/'summary.json'),fresh_rod_inputs=ref(state_dir/'cases.json'),edge_normal_mode_count=12,normal_and_tangent_modes=18,minimum_guard_Coulomb_margin_N=es['minimum_guard_Coulomb_margin_N'],finite_deformed_wrench_N_Nmm=es['max_finite_deformed_wrench_N_Nmm'],PET_active_endpoints=es['edge_contact_traces'][1]['active_endpoint_count'],PET_half_width_mm=es['actual_PET_half_width_mm'],conditional_guard_roll=es['edge_contact_traces'][0]['counterface_normal_slope'],conditional_PET_roll=es['edge_contact_traces'][1]['counterface_normal_slope']));dump(out/'finite_edge_iterations.json',edge_rounds)
  return disp,lam,alpha,gap,info
 deps=['primary_islands92c.py','primary_motion90.py','primary_projection_cache82.py','primary_material_projection81b.py','primary_tabs_tangent80.py','primary_tabs_rod80.py','primary_shoulders_domain80.py','primary_module_design.py','primary_finite_edges95d.py']
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),seed=ref(seedpath),operator_source=ref(source/'summary.json'),condensation=ref(REPO/ports['condensation']['path']),dependencies=[ref(ROOT/'scripts'/k) for k in deps],criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,corner_m=1e-12,mesh=.01,time=.001),physical_model='Existing 3planar finite pressure port/nominal unilateral Terminal contact QP, nonlinear existing rod with work-conjugate rotating guard/axle/PET point shifts. Actual finite material-owned edge normal and Guard tangential reactions re-solved each feedback step; ideal rigid capturedRail remains. PET pressure-weighted trace position closes the planar rod; transverse counterface rolls remain unqualified. Full finite material contact and shifted load footprint must be independently audited.',physical_fixed_DOF=0,actual_CAD_changed=[]))
 rounds=[];lam=alpha=gap=coef=disp=None
 for iteration in range(12):
  sol=root(eq,z,tol=1e-10,options={'maxfev':1500});z=sol.x;vals=components(z);res,cpt,ds,gc,ds1,sr,gc2,ds2,sr2,free,B,q,JP,JB,direction=vals;N,T,fx,fz=z[4*n:4*n+4];obj=q[2].T@np.array([N,-w]);cab=q[2].T@(T*direction);coef=np.r_[obj,-cab[0],cab[1],fx,fz];disp,lam,alpha,gap,info=elastic(coef);newshift=np.array([disp[:2],[-disp[2],disp[3]],-disp[4:]])*.001;error=float(abs(newshift-shift).max());row=dict(iteration=iteration,solver_success=bool(sol.success),solver_message=str(sol.message),force_N=float(np.linalg.norm(res/weights)),normal_N=float(N),tendon_N=float(T),coefficients_N=coef.tolist(),shift_used_m=shift.tolist(),shift_QP_m=newshift.tolist(),feedback_error_m=error,QP_iterations=int(info.iter),QP_status=info.status,QP_min_gap_mm=float(gap[:nc].min()),QP_all12_rigid_error=float(abs(E@lam-ER@coef).max()));rounds.append(row);dump(out/'iterations.json',rounds);print(json.dumps(row),flush=True)
  if error<1e-14:break
  shift[:]=newshift
 # Evaluate full unreduced primitive derivatives with shift fixed: rotation terms
 # must include shifted guard gravity and shifted axle cable force, not stale loads.
 from scipy.optimize._numdiff import approx_derivative
 def primitive(x):
  cc=point(x,n,z[4*n+4]*m.LP)[0];qq,pp,jj,dd,ff,bb,jb=geometry(x);return np.r_[bb,ff,cc]
 derivative=approx_derivative(primitive,z[:4*n],method='3-point',abs_step=2e-6);_,jc,_=point(z[:4*n],n,z[4*n+4]*m.LP);analytic=np.vstack([JB,-direction@JP,jc]);jacerr=float(abs(derivative-analytic).max());res,cpt,ds,gc,ds1,sr,gc2,ds2,sr2,free,B,q,JP,JB,direction=components(z)
 m.EXTRA_POINTS=sorted(set(m.feature_stations(z[:4*n],n)+[m.LP,z[4*n+4]*m.LP,z[4*n+6]*m.LP,z[4*n+8]*m.LP]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(z[:4*n],n,None,100);force=float(np.linalg.norm(res/weights));cornererr=float(abs(cpt-[.049,-.084]-shift[2]).max());tipgap=captured_interface(z[:4*n],n,m.LP)[0]
 # Finite port-position moment introduced by real shifted application points.
 forces=np.array([coef[:2],[-coef[2],coef[3]],-coef[4:]]);finite_port_moment=float(np.sum(shift[:,0]*forces[:,1]-shift[:,1]*forces[:,0])*1000)
 checks=dict(rod_solver=bool(sol.success),rod_force=force<1e-8,updated_object_gap=abs(B[0]-.028)<1e-9,updated_cable=abs(free-target)<1e-9,updated_corner=cornererr<1e-12,feedback=error<1e-14,rotating_primitive_jacobian=jacerr<1e-9,QP_rigid_force=float(abs(E@lam-ER@coef).max())<1e-8,QP_gap=float(gap[:nc].min())>=-1e-9,QP_nonnegative=float(lam.min())>=-1e-9,QP_complementarity=float(abs(lam*gap).max())<1e-8,nonnegative_rod=min(z[4*n],z[4*n+1],z[4*n+2],z[4*n+3],z[4*n+5],z[4*n+7])>=0,material_contact_stationarity=max(abs(ds1),abs(ds2),abs(ds@z[4*n+2:4*n+4]))<1e-8,contact_domains=0<sr<m.L and m.L<=sr2<=.093,original_dense_gaps=float(g.min())>=-1e-9,tip_inactive_gap=tipgap>=-1e-9)
 checks={k:bool(v) for k,v in checks.items()}
 np.savez_compressed(out/'coupled_state.npz',rod_state=z[:4*n],unknowns=z,port_shift_XZ_m=shift,force_coefficients_N=coef,contact_force_N=lam,rigid_increment=alpha,contact_gap_mm=gap,QP_port_displacements_mm=disp)
 state=dict(mesh=n,command_deg=deg);state.update(state=z[:4*n].tolist(),normal_N=float(z[4*n]),tension_N=float(z[4*n+1]),corner_force_local_XZ_N=z[4*n+2:4*n+4].tolist(),corner_station_m=float(z[4*n+4]*m.LP),secondary_contact_normal_N=float(z[4*n+5]),secondary_contact_station_m=float(z[4*n+6]*m.LP),additional_contact_normal_N=float(z[4*n+7]),additional_contact_station_m=float(z[4*n+8]*m.LP),port_shift_XZ_m=shift.tolist(),conditional_active_branch_accepted=False,conditional_finite_edge_feedback_checks=checks);dump(out/'cases.json',[state])
 dump(out/'summary.json',dict(status='ACTUAL_P1_MATERIAL_OWNED_EDGE_ROD_FEEDBACK_CONDITIONAL_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),iterations=ref(out/'iterations.json'),finite_edge_iterations=ref(out/'finite_edge_iterations.json'),last_actual_finite_edge_result=edge_rounds[-1]['result'],state=ref(out/'coupled_state.npz'),cases=ref(out/'cases.json'),checks=checks,conditional_feedback_checks_pass=all(checks.values()),force_N=force,normal_N=float(z[4*n]),tendon_N=float(z[4*n+1]),updated_object_gap_m=float(B[0]-.028),updated_cable_error_m=float(free-target),updated_corner_error_m=cornererr,feedback_error_m=error,primitive_jacobian_error_m=jacerr,original_dense_gap_m=float(g.min()),worst_dense_witness=labels[int(g.argmin())],tip_inactive_gap_m=tipgap,finite_shifted_external_port_moment_Nmm=finite_port_moment,finite_shifted_external_moment_below1e8=abs(finite_port_moment)<1e-8,conditional_reference_bolt_N=lam[-2:].tolist(),physical_fixed_DOF=0,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,actual_CAD_changed=[],elapsed_s=time.monotonic()-start,limitations=['Same actual102partP1 verified. Material-owned endpoint contact with conditional rigid counterfaces/zero-offset all-stick Guard tangent law; nominal planar smallstrain contact, typicalmaterial,zero preload/assumedbolt law and idealRoot/rigidcapturedRail. Not full finite contact, capacity or102body equilibrium.','All physical external portforces and rotation pullbacks updated every feedback step; finite shifted moment separately reported, never cancelled by correction force. Finite edge contact and force rays updated, but capturedRail/head/nut reactions remain nominal material traces.','PET material footprint rebuilt every iteration; actual flexible capturedRail surface, finite rotation and full3D counterface compatibility remain unclosed; original dense inequalities alone are not a deformed-surface audit. Strict1mmoverlay extra1 and originalmesh1percentFAIL retained.','Conditional100g3way/mu.4; no physicalmass/selfgravity,retainedclamp/sourceallowables/protectedpeak/duty/fullstroke/time/globalenergy/final3Finger/all22 qualification.']))
 return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
