"""Cycle90 same-P1 loaded path continuation of existing free-material corner on same P1 Front.
One independently declared S-shaped geometric seed, never a rejected state.
All original material inequalities remain mandatory after the active solve.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import root
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_material_projection81b import install
m,t=install()
from primary_projection_cache82 import install as cache_install
m,t=cache_install(m,t)
from primary_module_design import route
CORNER=np.array([.049,-.084]);OFF=np.array([-.0224,-.009]);HALF=.0065

def point(v,n,s):
 r,p,R,dR,jr,*_=t.terminal(v,n);ps,Jp,_,_=t.point(p,s,.00015);J=np.zeros((2,4*n));J[:,2*n:]=Jp;local=R.T@(ps-r[3][-1])+[.0504,-.095];JL=R.T@(J-jr);JL[:,n-1]+=dR.T@(ps-r[3][-1]);a,e,h,_,_=p;i=min(int(s/h),n-1);f=(s-i*h)/h;angle=(1-f)*a[i]+f*a[i+1];k=(a[i+1]-a[i])/h;ds=R.T@((1+e[i])*np.array([-np.sin(angle),-np.cos(angle)])+.00015*k*np.array([np.sin(angle),np.cos(angle)]));return local,JL,ds

def edge(v,n,off=OFF):
 z=t.terminal(v,n);J=z[4].copy();J[:,n-1]+=z[3]@off;return z[0][3][-1]+z[2]@off,J

def main(tag,n,deg):
 n=int(n);deg=float(deg);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_indicator90a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();w=.1*9.80665/3;target=m.state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(deg)['free'])*.001
 x=np.arange(1,n+1)/n;A=3*np.radians(deg);rail=A*(3.6*x*x-2.6*x);pet=A*(3.6*(x*m.LP/m.L)**2-2.6*x*m.LP/m.L);v=np.r_[rail,np.zeros(n),pet,np.zeros(n)];m.EXTRA_POINTS=[m.LP];t.EXTRA_POINTS=[m.LP];labels=m.constraints(v,n,None)[1];tipid=labels.index(('interface',m.LP));weights=1/np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 dump(out/'inputs.json',dict(candidate_reference=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts/primary_corner84.py'),ref(ROOT/'scripts/primary_terminal_corner_v2.py'),ref(ROOT/'scripts/primary_material_projection81b.py'),ref(ROOT/'scripts/primary_projection_cache82.py'),ref(ROOT/'scripts/primary_tabs_tangent80.py'),ref(ROOT/'scripts/primary_tabs_rod80.py')],seed=dict(type='Fresh geometric S-shaped Rail/PET predictor with zero axial strain; not previous saved state',rail_angle_rad=rail.tolist(),PET_angle_rad=pet.tolist(),material_corner_station_m=.077),corner_local_XZ_m=CORNER.tolist(),corner_normals=[[1,0],[0,1]],command_deg=deg,mesh=n,gravity_share_N=w,object_X_m=.028,criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,mesh=.01,time=.001),limitations='Specialized active corner candidate using existing root/energy, not a new general simulator. UnqualifiedRoot/material/selfgravity/friction remain. Full material inequalities/BRep and independent force/Jacobian mandatory.'))
 def components(z):
  v=z[:4*n];l,N,T,fx,fz=z[4*n:4*n+5];s=z[-1]*m.LP;c,Jc,ds=point(v,n,s);B,JB=edge(v,n);q=t.terminal(v,n);J=t.constraints_jac(v,n,None);grad=t.gradient(v,n,0,m.E_RAIL,m.E_PET,m.width)+w*JB[1];cg=-q[9]@q[6];res=grad-J[tipid]*l-JB[0]*N+cg*T-Jc.T@np.array([fx,fz]);return res,c,ds
 def eq(z):
  assert not(ROOT/'runtime/STOP').exists();v=z[:4*n];res,c,ds=components(z);g=m.constraints(v,n,None)[0];return np.r_[res/1e-4,g[tipid]/m.GS,(edge(v,n)[0][0]-.028)/m.GS,(m.state(v,n)[-1]-target)/m.GS,(c-CORNER)/m.GS,ds@z[4*n+3:4*n+5]]
 seedpath=ROOT/'validation/integrated'/('primaryP1_motion85_6deg_n32' if deg<20 else 'primaryP1_motion85_20deg_n32')/'cases.json'; saved=json.loads(seedpath.read_text())[0];assert saved['conditional_active_branch_accepted'] and n==32; v=np.array(saved['state']); seed=np.concatenate([v,[saved['interface_tip_normal_N'],saved['normal_N'],saved['tension_N']],saved['corner_force_local_XZ_N'],[saved['corner_station_m']/m.LP]]);dump(out/'continuation_seed.json',dict(source=ref(seedpath),method='Nearest historical admissible local n32 state, all constraints rechecked; no prior result re-labelled'));sol=root(eq,seed,tol=1e-10,options={'maxfev':1800});z=sol.x;v=z[:4*n];l,N,T,fx,fz=z[4*n:4*n+5];s=z[-1]*m.LP;res,c,ds=components(z);m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,s]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None,100);force=float(np.linalg.norm(res*weights));cable=abs(m.state(v,n)[-1]-target);opposite=edge(v,n,np.array([-.0224,.004]))[0][0]-.028
 accepted=bool(sol.success and force<1e-8 and g.min()>=-1e-9 and cable<1e-9 and min(l,N,T,fx,fz)>=0 and 0<s<m.LP and np.max(abs(c-CORNER))<1e-12 and opposite>=-1e-9 and w<=.4*N and max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399)
 row=dict(mesh=n,command_deg=deg,state=v.tolist(),extra_contact_stations_m=m.EXTRA_POINTS,corner_station_m=float(s),corner_local_XZ_m=c.tolist(),corner_force_local_XZ_N=[float(fx),float(fz)],corner_tangential_force_N=float(ds@np.array([fx,fz])),interface_tip_normal_N=float(l),normal_N=float(N),tension_N=float(T),force_N=force,cable_error_m=float(cable),minimum_dense100_gap_m=float(g.min()),worst_gap_witness=labels[int(g.argmin())],opposite_object_gap_m=float(opposite),minimum_mu=float(w/N) if N>0 else None,stored_energy_J=m.energy(v,n,0)[0],solver_success=bool(sol.success),solver_message=str(sol.message),root_function_calls=int(sol.nfev),conditional_active_branch_accepted=accepted)
 dump(out/'cases.json',[row]);dump(out/'summary.json',dict(status='ACTUAL_PLANAR_FRONT_FREE_MATERIAL_CORNER_CANDIDATE_NOT_RELEASE',candidate_reference=ref(cp),task_id='goal_primary_standardclamp89b_direct_clamp_indicator_and_fullstroke90',producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),rows=1,accepted_local_active_candidates=int(accepted),accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,force_N=force,minimum_gap_m=float(g.min()),unqualified='BRep/independentforce/jacobian/mesh/time/preload/source/globalenergy/full90equilibrium mandatory. No structural load adopted.'))
 print(json.dumps({k:v for k,v in row.items() if k not in ['state','extra_contact_stations_m']}),flush=True);return 0 if accepted else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
