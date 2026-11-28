"""Actual P1 free PET/Rail secondary contact, existing arc variational model.
A free material station contact adds normal reaction and tangential stationarity.
Active tip gap/Jacobian evaluated directly instead of constructing inactive rows; all historical material inequalities remain in final dense check. No general solver or gate change.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import root
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_motion90 import m,t,point,edge,CORNER
import primary_material_projection81b as projection
from primary_module_design import route
TASK='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92'
def stop():
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def interface(v,n,s):
 r,p,*_=t.terminal(v,n);ps,Jp,_,_=t.point(p,s,-.00015);_,sr,pr,Jr,nr,dnr,_,_=projection.closest(r,ps)
 J=np.r_[-nr@Jr+(ps-pr)@dnr,nr@Jp];a,e,h,*_=p;i=min(int(s/h),n-1);f=(s-i*h)/h;angle=(1-f)*a[i]+f*a[i+1];k=(a[i+1]-a[i])/h;ds=(1+e[i])*np.array([-np.sin(angle),-np.cos(angle)])-.00015*k*np.array([np.sin(angle),np.cos(angle)])
 return float((ps-pr)@nr),J,float(ds@nr),sr

def captured_interface(v,n,s):
 r,p,*_=t.terminal(v,n);ps,Jp,_,_=t.point(p,s,-.00015);pr,Jr,nr,dnr=t.point(r,m.L,.0001);J=np.r_[-nr@Jr+(ps-pr)@dnr,nr@Jp];a,e,h,*_=p;i=min(int(s/h),n-1);f=(s-i*h)/h;angle=(1-f)*a[i]+f*a[i+1];k=(a[i+1]-a[i])/h;ds=(1+e[i])*np.array([-np.sin(angle),-np.cos(angle)])-.00015*k*np.array([np.sin(angle),np.cos(angle)]);tangent=np.array([-np.sin(r[0][-1]),-np.cos(r[0][-1])]);capture=float((ps-pr)@tangent)
 return float((ps-pr)@nr),J,float(ds@nr),m.L+capture

def main(tag,deg,seedtag,mesh=None):
 stop();deg=float(deg);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in D['part_references'].values())
 src=ROOT/'validation/integrated'/seedtag/'cases.json';old=json.loads(src.read_text())[0];n=old['mesh'];v=np.array(old['state']);
 if mesh is not None and int(mesh)!=n:
  target_n=int(mesh);blocks=v.reshape(4,n);oldx=np.linspace(0,1,n+1);newx=np.linspace(0,1,target_n+1);v=np.concatenate([np.interp(newx[1:],oldx,np.r_[0.,blocks[i]]) if i%2==0 else np.interp((newx[:-1]+newx[1:])/2,(oldx[:-1]+oldx[1:])/2,blocks[i]) for i in range(4)]);n=target_n
 w=.1*9.80665/3;target=m.state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(deg)['free'])*.001
 m.EXTRA_POINTS=[m.LP];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();labels=m.constraints(v,n,None)[1];tipid=labels.index(('interface',m.LP));scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 # Seed from the actual rejected26 geometry witness; it receives no acceptance credit.
 active=[(ss,ll) for ss,ll in zip(old.get('contact_stations_m',[old.get('secondary_contact_station_m'),old.get('additional_contact_station_m')]),old.get('contact_normal_N',[old.get('secondary_contact_normal_N'),old.get('additional_contact_normal_N')])) if ll>1e-10];low=[(ss,ll) for ss,ll in active if ss<.083];high=[(ss,ll) for ss,ll in active if ss>=.083];lc=sum(ll for ss,ll in low);lc2=sum(ll for ss,ll in high);ss=sum(ss*ll for ss,ll in low)/lc;ss2=sum(ss*ll for ss,ll in high)/lc2
 seed=np.r_[v,0.,old['normal_N'],old['tension_N'],old['corner_force_local_XZ_N'],old['corner_station_m']/m.LP,lc,ss/m.LP,lc2,ss2/m.LP]
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),seed=ref(src),seed_accepted=old['conditional_active_branch_accepted'],mechanism='Two free PET material contact islands seeded by the newly resolved fixed-material interval with 32 cells, rather than the old one-contact branch. Lower free PET station against actual flexible Rail arc (0..088m); upper station against actual rigid captured continuation (.088..093m) with the paired rotating-plane pullback, face normal and stationarity dg/ds=0; historical tip contact RELEASED: inactive multiplier eliminated from unknowns and identically zero, original tip inequality still checked, nonnegative normal reaction and stationarity dg/ds=0. Existing tip/corner/object/cable retained.',dependencies=[ref(ROOT/'scripts'/k) for k in ['primary_motion90.py','primary_material_projection81b.py','primary_projection_cache82.py']],command_deg=deg,mesh=n,criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,mesh_relative=.01,time_relative=.001),physical_assumptions='Same typicalmoduli/idealRoot/rigidTerminal/hypothetical100g3waygravityshare/mu.4. No full102body or globalenergy claim.'))
 def components(z):
  v=z[:4*n];l,N,T,fx,fz=z[4*n:4*n+5];s=z[4*n+5]*m.LP;lc=z[4*n+6];sc=z[4*n+7]*m.LP;lc2=z[4*n+8];sc2=z[4*n+9]*m.LP;c,Jc,ds=point(v,n,s);B,JB=edge(v,n);q=t.terminal(v,n);gt,Jt,_,_=interface(v,n,m.LP);grad=t.gradient(v,n,0,m.E_RAIL,m.E_PET,m.width)+w*JB[1];gc,Jgc,dgc,sr=interface(v,n,sc);res=grad-Jt*l-JB[0]*N-q[9]@q[6]*T-Jc.T@np.array([fx,fz])-Jgc*lc;gc2,J2,dgc2,sr2=captured_interface(v,n,sc2);res-=J2*lc2;return res,c,ds,gc,dgc,sr,gc2,dgc2,sr2
 def eq(z):
  stop();v=z[:4*n];res,c,ds,gc,dgc,sr,gc2,dgc2,sr2=components(z);gt=interface(v,n,m.LP)[0];return np.r_[res/1e-4,z[4*n],(edge(v,n)[0][0]-.028)/m.GS,(m.state(v,n)[-1]-target)/m.GS,(c-CORNER)/m.GS,ds@z[4*n+3:4*n+5],gc/m.GS,dgc,gc2/m.GS,dgc2]
 def reduced(y):return np.delete(eq(np.insert(y,4*n,0.)),4*n)
 sol=root(reduced,np.delete(seed,4*n),tol=1e-10,options={'maxfev':1200});z=np.insert(sol.x,4*n,0.);v=z[:4*n];l,N,T,fx,fz=z[4*n:4*n+5];s=z[4*n+5]*m.LP;lc=z[4*n+6];sc=z[4*n+7]*m.LP;lc2=z[4*n+8];sc2=z[4*n+9]*m.LP;res,c,ds,gc,dgc,sr,gc2,dgc2,sr2=components(z);m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,s,sc,sc2]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None,100);force=float(np.linalg.norm(res/scale));cable=abs(m.state(v,n)[-1]-target);opposite=edge(v,n,np.array([-.0224,.004]))[0][0]-.028
 checks=dict(solver=bool(sol.success),force=force<1e-8,all_dense_material_gaps=bool(g.min()>=-1e-9),cable=bool(cable<1e-9),nonnegative=bool(min(l,N,T,fx,fz,lc,lc2)>=0),interior=bool(0<s<m.LP and 0<sc<m.LP and 0<sr<m.L and 0<sc2<m.LP and m.L<=sr2<=.093),corner=bool(np.max(abs(c-CORNER))<1e-12),secondary_gap=bool(max(abs(gc),abs(gc2))<1e-9),secondary_stationarity=bool(max(abs(dgc),abs(dgc2))<1e-8),opposite_object=bool(opposite>=-1e-9),friction_share=bool(w<=.4*N),branch=bool(max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399));accepted=all(checks.values())
 row=dict(mesh=n,command_deg=deg,state=v.tolist(),extra_contact_stations_m=m.EXTRA_POINTS,corner_station_m=float(s),corner_local_XZ_m=c.tolist(),corner_force_local_XZ_N=[float(fx),float(fz)],interface_tip_normal_N=float(l),normal_N=float(N),tension_N=float(T),additional_contact_station_m=float(sc2),additional_rail_station_m=float(sr2),additional_contact_normal_N=float(lc2),additional_contact_gap_m=gc2,additional_stationarity=dgc2,secondary_contact_station_m=float(sc),secondary_rail_station_m=float(sr),secondary_contact_normal_N=float(lc),secondary_gap_m=gc,secondary_material_derivative=dgc,force_N=force,cable_error_m=float(cable),minimum_dense100_gap_m=float(g.min()),worst_gap_witness=labels[int(g.argmin())],opposite_object_gap_m=float(opposite),minimum_mu=float(w/N) if N>0 else None,stored_energy_J=m.energy(v,n,0)[0],solver_success=bool(sol.success),solver_message=str(sol.message),root_function_calls=int(sol.nfev),checks=checks,conditional_active_branch_accepted=accepted)
 dump(out/'cases.json',[row]);dump(out/'summary.json',dict(status='ACTUAL_P1_SECONDARY_INTERFACE_ACTIVE_CONTACT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),accepted_local_active_candidates=int(accepted),accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,force_N=force,minimum_gap_m=float(g.min()),checks=checks));print(json.dumps({k:v for k,v in row.items() if k not in ['state','extra_contact_stations_m']}),flush=True);return 0 if accepted else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
