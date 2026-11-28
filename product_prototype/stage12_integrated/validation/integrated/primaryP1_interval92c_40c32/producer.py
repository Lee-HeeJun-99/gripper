"""Same P1 finite material-owned Rail/PET contact interval collocation.
Fixed material midpoint cells carry unilateral forces through paired gap pullbacks.
This is a product-specific active-set root using existing rod constitutive code;
cell convergence and independent continuous gaps remain mandatory, never a release.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import root
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_motion90 import m,t,point,edge,CORNER
from primary_slidephysics91 import interface,stop
from primary_module_design import route
TASK='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92'
def main(tag,deg,seedtag,cells):
 stop();deg=float(deg);cells=int(cells);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in D['part_references'].values());src=ROOT/'validation/integrated'/seedtag/'cases.json';old=json.loads(src.read_text())[0];n=old['mesh'];v=np.array(old['state']);w=.1*9.80665/3;target=m.state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(deg)['free'])*.001
 # Fixed PET material cells: finite active interval, not two independently drifting contact points.
 left=.076;right=m.LP;stations=np.r_[left+(np.arange(cells)+.5)*(right-left)/cells,m.LP];weights=np.r_[np.full(cells,(right-left)/cells),0.];scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),seed=ref(src),seed_accepted=old['conditional_active_branch_accepted'],producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/k) for k in ['primary_motion90.py','primary_slidephysics91.py','primary_material_projection81b.py','primary_projection_cache82.py']],contact_material_stations_m=stations.tolist(),cell_widths_m=weights.tolist(),mechanism='Finite fixed-PET-material interval midpoint force collocation plus unilateral tip; paired Rail/PET gap pullback, active nonnegative resultants, density=resultant/cellwidth. No elastic penalty or artificial tie. No cell/mesh convergence credit.',criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,mesh_relative=.01,time_relative=.001),assumptions='Same actual102parts, typical moduli, idealRoot/rigidTerminal, hypothetical100g3waygravityshare/mu.4. All22 unqualified.'))
 base=np.r_[v,old['normal_N'],old['tension_N'],old['corner_force_local_XZ_N'],old['corner_station_m']/m.LP];g0=np.array([interface(v,n,s)[0] for s in stations]);active=sorted(set(int(np.argmin(abs(stations-ss))) for ss,ll in zip(old.get('contact_stations_m',[]),old.get('contact_normal_N',[])) if ll>1e-10));active=active or [int(g0.argmin())];history=[];lam=np.zeros(len(stations));
 for ss,ll in zip(old.get('contact_stations_m',[]),old.get('contact_normal_N',[])):
  if ll>1e-10:lam[int(np.argmin(abs(stations-ss)))]+=ll
 if not lam.any():lam[active]=.5/len(active)
 def terms(z,act):
  x=z[:4*n];N,T,fx,fz=z[4*n:4*n+4];s=z[4*n+4]*m.LP;c,Jc,ds=point(x,n,s);B,JB=edge(x,n);q=t.terminal(x,n);res=t.gradient(x,n,0,m.E_RAIL,m.E_PET,m.width)+w*JB[1]-JB[0]*N-q[9]@q[6]*T-Jc.T@np.array([fx,fz]);gg=[]
  for j,ii in enumerate(act):
   g,J,_,_=interface(x,n,stations[ii]);res-=J*z[4*n+5+j];gg.append(g)
  return res,c,ds,np.array(gg)
 def equations(z,act):
  stop();x=z[:4*n];res,c,ds,gg=terms(z,act);return np.r_[res/1e-4,(edge(x,n)[0][0]-.028)/m.GS,(m.state(x,n)[-1]-target)/m.GS,(c-CORNER)/m.GS,ds@z[4*n+2:4*n+4],gg/m.GS]
 sol=None
 for iteration in range(24):
  solved_active=active.copy();z0=np.r_[base,lam[active]];sol=root(lambda z:equations(z,active),z0,tol=1e-10,options={'maxfev':800});z=sol.x;base=z[:4*n+5];v=base[:4*n];lam[:]=0;lam[active]=z[4*n+5:];g=np.array([interface(v,n,s)[0] for s in stations]);res,*_=terms(z,active);record=dict(iteration=iteration,active_cells=active.copy(),solver_success=bool(sol.success),nfev=int(sol.nfev),force_N=float(np.linalg.norm(res/scale)),minimum_collocation_gap_m=float(g.min()),minimum_active_normal_N=float(lam[active].min()),gap_m=g.tolist(),normal_N=lam.tolist());history.append(record);dump(out/'active_history.json',history);print(json.dumps({k:v for k,v in record.items() if k not in ['gap_m','normal_N']}),flush=True)
  # Active interval equations are never accepted merely because root succeeds.
  if iteration==23:break
  negatives=[i for i in active if lam[i]<-1e-10]
  if negatives:
   active.remove(min(negatives,key=lambda i:lam[i]));continue
  inactive=[i for i in range(len(stations)) if i not in active and g[i]<-1e-9]
  if inactive:active.append(min(inactive,key=lambda i:g[i]));continue
  break
 res,c,ds,gg=terms(z,active);N,T,fx,fz=base[4*n:4*n+4];s=base[4*n+4]*m.LP;m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,s]+stations.tolist()));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None,100);force=float(np.linalg.norm(res/scale));cable=float(abs(m.state(v,n)[-1]-target));opposite=edge(v,n,np.array([-.0224,.004]))[0][0]-.028
 checks=dict(solver=bool(sol.success),force=force<1e-8,all_dense_material_gaps=bool(g.min()>=-1e-9),cable=cable<1e-9,nonnegative=bool(min(N,T,fx,fz,lam.min())>=0),corner=bool(np.max(abs(c-CORNER))<1e-12),active_gaps=bool(max(abs(gg),default=0)<1e-9),opposite_object=bool(opposite>=-1e-9),friction_share=bool(w<=.4*N),branch=bool(max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399));accepted=all(checks.values());row=dict(mesh=n,command_deg=deg,state=v.tolist(),extra_contact_stations_m=m.EXTRA_POINTS,corner_station_m=float(s),corner_local_XZ_m=c.tolist(),corner_force_local_XZ_N=[float(fx),float(fz)],interface_tip_normal_N=float(lam[-1]),normal_N=float(N),tension_N=float(T),contact_stations_m=stations.tolist(),contact_normal_N=lam.tolist(),active_contact_cells=active,contact_cell_width_m=weights.tolist(),force_N=force,cable_error_m=cable,minimum_dense100_gap_m=float(g.min()),worst_gap_witness=labels[int(g.argmin())],opposite_object_gap_m=float(opposite),stored_energy_J=m.energy(v,n,0)[0],checks=checks,conditional_active_branch_accepted=accepted)
 dump(out/'cases.json',[row]);dump(out/'summary.json',dict(status='ACTUAL_P1_FIXED_MATERIAL_CONTACT_INTERVAL_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),active_history=ref(out/'active_history.json'),accepted_local_active_candidates=int(accepted),accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,force_N=force,minimum_gap_m=float(g.min()),checks=checks));print(json.dumps({k:v for k,v in row.items() if k not in ['state','extra_contact_stations_m']}),flush=True);return 0 if accepted else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
