"""Actual P1 carrier KKT coupled to existing nonlinear planar rod/contact equations.
No new rod law, arbitrary loads or imposed cable alignment. Spatial Frame unresolved.
"""
import sys,json,shutil,time
import numpy as np
from scipy.optimize import root,nnls
import primary_free_swivel103 as fs
from primary_guide_model113 import derivative,CP,NOMINAL_FREE
from primary_guide_route114 import Model
from primary_guide_finite_port114 import pullback
# Same archived mechanics; fresh actual Front/screw gravity replaces all old quadrature.

from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
fs.grav.SOURCE=ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json';fs.grav.NODES=None;fs.old.CP=CP
from primary_module_design import route

TASK="goal_primary_guide113e_finite_cable_material_owned_contact_interval_and_full_load_path115"
old,m,t=fs.old,fs.m,fs.t
# Physical additional contact crossed into flexibleRail: existing interface law.
old.captured_interface=old.interface

def main(tag,cells='12',source='primaryP1_guidefiniterod114a',maxiter='1'):
 start=time.monotonic();stop();cells=int(cells);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');model=Model(source);s=model.s;n=s['mesh'];c=json.loads((model.src.parent/'carrier.json').read_text());v=np.array(s['state']);x=np.array(c['unknowns']);active_carrier=np.array([0,3,4,5,6,7]);nb=4*n+11
 base=np.r_[v,s['normal_N'],s['tension_N'],s['corner_force_local_XZ_N'],s['corner_station_m']/m.LP,0.,s['secondary_contact_station_m']/m.LP,0.,s['additional_contact_station_m']/m.LP,0.,s['third_contact_station_m']/m.LP,x,c['dual_Nmm'],s['guide_seating_angle_rad']]
 target=(NOMINAL_FREE-(route(0)['free']-route(50)['free']))*.001;scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)];old.SHIFT=np.zeros(2)
 left=.076;right=m.LP;stations=np.r_[left+(np.arange(cells)+.5)*(right-left)/cells,m.LP];widths=np.r_[np.full(cells,(right-left)/cells),0.];lam=np.zeros(len(stations));ii=int(np.argmin(abs(stations-s['secondary_contact_station_m'])));lam[ii]=s['secondary_contact_normal_N'];act=[ii];history=[]
 if 'contact_normal_N' in s:
  for st,ll in zip(s['contact_stations_m'],s['contact_normal_N']):lam[int(np.argmin(abs(stations-st)))]+=ll
  act=[int(i) for i in s.get('active_contact_cells',np.flatnonzero(abs(lam)>1e-10).tolist())] or act
 # Exchange one violated/negative cell before each bounded continuation child.
 if 'contact_normal_N' in s:
  invalid=[i for i in act if not (0<old.interface(v,n,stations[i])[3]<m.L)]
  for i in invalid:act.remove(i);lam[i]=0.
  negatives=[i for i in act if lam[i]<-1e-10]
  if negatives:act.remove(min(negatives,key=lambda i:lam[i]))
  else:
   initial_gaps=np.array([old.interface(v,n,st)[0] for st in stations]);inactive=[i for i in range(len(stations)) if i not in act and initial_gaps[i]<-1e-9 and 0<old.interface(v,n,stations[i])[3]<m.L]
   if inactive:act.append(min(inactive,key=lambda i:initial_gaps[i]))
 fixed_indices=np.arange(4*n+5,4*n+11);keep=np.array([i for i in range(len(base)) if i not in fixed_indices])
 dump(out/'inputs.json',dict(candidate_reference=ref(CP),source=ref(model.src),producer=ref(out/'producer.py'),fixed_material_stations_m=stations.tolist(),cell_widths_m=widths.tolist(),rounded_guard=True,original_command_deg=50,finished_length_mm=126.93068885024937,criteria=dict(force_N=1e-8,gap_m=1e-9,carrier_Nmm=1e-8,mesh_relative=.01,time_relative=.001),mechanism='Existing fixed-material midpoint active-set replaces free drifting Rail probes ONLY. Current rounded Guard, source gravity, two finite cylinders, all moments and radial guide retained.'))
 evaluations=0
 def evaluate(zz):
  nonlocal evaluations
  evaluations+=1
  if evaluations%50==1:np.savez_compressed(out/('evaluation%05d.npz'%evaluations),unknowns=zz,active=act,stations=stations)
  z=zz[:len(base)];v=z[:4*n];x=z[nb:nb+14];model.set_center(z[-1],.4);model.T=z[4*n+1];q=old._original_terminal(v,n);pose=np.array([q[5][0]*1000,0,q[5][1]*1000,q[0][0][-1]]);from primary_carrier_potential110 import rotation
  model.P0=pose[:3];model.R=rotation(pose[3]);vals=list(old.evaluate(z,n));oldport=t.terminal(v,n);ddx,ddp,field=pullback(model,x,pose);pg=derivative(lambda p:model.potential(x,pose=p),pose)+ddp;cg=pg[[0,2]]@q[6];cg[n-1]+=pg[3]*.001;vals[0]+=oldport[9]@oldport[6]*model.T+cg
  for j,i in enumerate(act):vals[0]-=old.interface(v,n,stations[i])[1]*zz[len(base)+j]
  dg=derivative(model.potential,x)+ddx;J=derivative(model.constraints,x);g=model.constraints(x);kkt=dg-J[active_carrier].T@z[nb+14:nb+20];geom=list(model.geometry(x));geom[-1]+=field['extra_length_mm'];model.last_finite_field=field
  return vals,kkt,g,geom,pg
 def support(z):
  f=np.array(model.last_finite_field['guide_force_N'])+[0,0,-.00974*9.80665];d=np.array([np.cos(z[len(base)-1]),np.sin(z[len(base)-1])]);return (d[0]*f[2]-d[1]*f[0])/max(1.,np.linalg.norm(f))
 def eq(y):
  stop();z=base.copy();z[keep]=y[:len(keep)];zz=np.r_[z,y[len(keep):]];vals,kkt,g,geom,pg=evaluate(zz);res,c,ds,B=vals[:4];F=z[4*n+2:4*n+4];r=np.r_[res/1e-4,(B[0]-.028)/m.GS,(geom[-1]*.001-target)/m.GS,(c-old.CENTER-old.RAD*F/np.linalg.norm(F))/m.GS,ds@F,np.zeros(6),kkt/1e-3,g[active_carrier],support(zz)];return np.r_[r[keep],[old.interface(z[:4*n],n,stations[i])[0]/m.GS for i in act]]
 for iteration in range(int(maxiter)):
  solved_active=act.copy();y=np.r_[base[keep],lam[act]];jacfun=None
  jp=(out/'root_linearization.npz') if (out/'root_linearization.npz').exists() else model.src.parent/'root_linearization.npz'
  if iteration>0 and jp.exists() and 'fjac' in np.load(jp).files:
   saved=np.load(jp);prevact=saved['active'].tolist();oldJ=saved['jacobian'];nk=len(keep);J=np.zeros((len(y),len(y)));J[:nk,:nk]=oldJ[:nk,:nk]
   # Contact force columns and paired exact material gap rows at new state.
   for j,i in enumerate(act):
    gap,gj,_,_=old.interface(base[:4*n],n,stations[i]);J[:4*n,nk+j]=-gj/1e-4;J[nk+j,:4*n]=gj/m.GS
   jacfun=lambda _:J
  sol=root(eq,y,jac=jacfun,tol=1e-10,options={'maxfev':400,'factor':.1,'diag':np.r_[np.tile(np.r_[np.ones(n)*5,np.ones(n)*1e5],2),np.ones(nb-4*n),np.ones(14),np.ones(6)*100,np.ones(1)][keep].tolist()+[1.]*len(act)});# Preserve MINPACK final approximate Jacobian for source-owned continuation, never acceptance.
  rr=np.zeros((len(sol.x),len(sol.x)));rr[np.triu_indices(len(sol.x))]=sol.r;np.savez_compressed(out/'root_linearization.npz',jacobian=sol.fjac.T@rr,fjac=sol.fjac,r=sol.r,keep=keep,active=act,base_length=len(base),x=sol.x)
  base[keep]=sol.x[:len(keep)];lam[:]=0;lam[act]=sol.x[len(keep):];zz=np.r_[base,lam[act]];vals,kkt,g,geom,pg=evaluate(zz);v=base[:4*n];gaps=np.array([old.interface(v,n,st)[0] for st in stations]);force=float(np.linalg.norm(vals[0]/scale));record=dict(iteration=iteration,active_cells=act.copy(),solver=bool(sol.success),nfev=int(sol.nfev),force_N=force,minimum_cell_gap_m=float(gaps.min()),minimum_active_normal_N=float(lam[act].min()),carrier_Nmm=float(abs(kkt).max()),gaps_m=gaps.tolist(),normals_N=lam.tolist());history.append(record);dump(out/'active_history.json',history);np.savez_compressed(out/('iteration%02d.npz'%iteration),base=base,lam=lam,stations=stations);print(json.dumps({k:v for k,v in record.items() if k not in ['gaps_m','normals_N']}),flush=True)
  # Preserve actual state before any active exchange or exhaustion.
  if iteration==int(maxiter)-1:break
  negatives=[i for i in act if lam[i]<-1e-10]
  if negatives:act.remove(min(negatives,key=lambda i:lam[i]));continue
  inactive=[i for i in range(len(stations)) if i not in act and gaps[i]<-1e-9 and 0<old.interface(v,n,stations[i])[3]<m.L]
  if inactive:act.append(min(inactive,key=lambda i:gaps[i]));continue
  break
 m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,base[4*n+4]*m.LP]+stations.tolist()));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();gg,ll=m.constraints(v,n,None,100);dense=min(a for a,l in zip(gg,ll) if l[0]=='interface');res,c,ds,B=vals[:4];F=base[4*n+2:4*n+4];field=model.last_finite_field;field.pop('tangents');field.pop('curve_mm');dump(out/'finite_cable_field.json',field)
 checks=dict(solver=bool(sol.success),force=force<1e-8,object=abs(B[0]-.028)<1e-9,cable=abs(geom[-1]*.001-target)<1e-9,rounded_corner=abs(c-old.CENTER-old.RAD*F/np.linalg.norm(F)).max()<1e-12,corner_quarter_arc=bool(np.all(c-old.CENTER>=0)),corner_stationarity=abs(ds@F)<1e-8,positive_normals=min(base[4*n:4*n+4].tolist()+lam.tolist())>=0,active_gaps=max(abs(gaps[act]),default=0)<1e-9,collocation_gaps=gaps.min()>=-1e-9,independent_dense_Rail=dense>=-1e-9,carrier_force=abs(kkt).max()<1e-8,carrier_gaps=g.min()>=-1e-9,carrier_positive_duals=base[nb+14:nb+20].min()>=0,carrier_complementarity=abs(g[active_carrier]*base[nb+14:nb+20]).max()<1e-8,cable_spatial_equilibrium=bool(field['actual_spatial_cable_equilibrium']),radial_guide_alignment=abs(support(zz))<1e-8,guide_positive=np.array([np.cos(base[-1]),0,np.sin(base[-1])])@(np.array(field['guide_force_N'])+[0,0,-.00974*9.80665])>0,friction_share=.1*9.80665/3<=.4*base[4*n],branch=max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399,domains=0<base[4*n+4]*m.LP<m.LP and all(0<old.interface(v,n,stations[i])[3]<m.L for i in act))
 row=dict(s);row.update(state=v.tolist(),normal_N=float(base[4*n]),tension_N=float(base[4*n+1]),corner_force_local_XZ_N=F.tolist(),corner_station_m=float(base[4*n+4]*m.LP),secondary_contact_normal_N=0.,additional_contact_normal_N=0.,third_contact_normal_N=0.,contact_stations_m=stations.tolist(),contact_normal_N=lam.tolist(),active_contact_cells=act,contact_cell_width_m=widths.tolist(),extra_contact_stations_m=m.EXTRA_POINTS,force_N=force,checks={k:bool(a) for k,a in checks.items()},conditional_active_branch_accepted=False,guide_center_mm=model.CI.tolist(),guide_seating_angle_rad=float(base[-1]));dump(out/'cases.json',[row]);sh,sl,centers,rots,E,Q,free=geom;dump(out/'carrier.json',dict(unknowns=base[nb:nb+14].tolist(),centers_mm=[a.tolist() for a in centers],rotations=[a.tolist() for a in rots],exit_mm=E.tolist(),dual_Nmm=base[nb+14:nb+20].tolist(),cumulative_shift_XZ_mm=sh.tolist(),cumulative_centerline_slope=sl.tolist(),generalized_stationarity_residual_Nmm=kkt.tolist()))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CABLE_FIXED_MATERIAL_INTERVAL_PRODUCT_CONTACT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),active_history=ref(out/'active_history.json'),checks=row['checks'],force_N=force,tendon_N=row['tension_N'],normal_N=row['normal_N'],dense_Rail_gap_m=float(dense),minimum_cell_gap_m=float(gaps.min()),carrier_residual_Nmm=float(abs(kkt).max()),cable_error_m=float(free*.001-target),contact_cells=cells,active_cells=act,cell_normals_N=lam.tolist(),newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['No normalcell/Beam/time convergence credit; independent dense gaps mandatory.','Conditional inextensible cable EI/mass, planar rod/rigid carrier, true3DFrame/Root/Mount/fixture strength and source EA/EI/protection/globalenergy remain unqualified.']))
 print(json.dumps(dict(checks=row['checks'],force_N=force,dense_Rail_gap_m=float(dense))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
