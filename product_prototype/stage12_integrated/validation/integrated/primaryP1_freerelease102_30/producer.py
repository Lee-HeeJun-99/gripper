"""Actual P1 free swivel, gravity and three independent nested radial seating directions.
Existing nonlinear rod/contact reduction; rigid carrier and massless taut cable contrast.
No bearing friction, arbitrary countertorque or new general solver.
"""
import sys,json,shutil,time
import numpy as np
from scipy.optimize import root
import primary_gravity_rod101b as old
from baseline_registry import ROOT,REPO,ref,dump
from primary_module_design import route
from primary_islands92c import stop
m,t=old.m,old.t
grav=old.gravity;grav.BINS='80'
TASK='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102'
LEDGER=ROOT/'validation/integrated/primaryP1_materialgravity101a/material_ledger.json'
ROT=lambda a:np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
DROT=lambda a:np.array([[-np.sin(a),np.cos(a)],[-np.cos(a),-np.sin(a)]])
SW=tuple(('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE'))
parts=json.loads(LEDGER.read_text())['parts']
groups={k:[r for r in parts if (r['part_ID'].startswith(SW) if k=='swivel' else r['part_ID']=='F0_SWIVEL_SLEEVE' if k=='sleeve' else r['part_ID'].startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')))] for k in ['swivel','sleeve','axle']}
M={k:sum(r['conditional_mass_kg'] for r in rr) for k,rr in groups.items()}
W={k:np.array([0.,-9.80665*mass]) for k,mass in M.items()}
# Absolute rotation relative to actual nominal STEP, independent of Terminal orientation.
e0=route(0)['t'][[0,2]]*.016
Y=None

def geometry(v,n,y):
 q=list(old._original_terminal(v,n));R,dR=q[2:4];shifts=[.0001*y[:2],.00001*y[2:4],.00002*y[4:6]];acc=np.cumsum(shifts,axis=0);P=q[5]+R@acc[2];JP=q[6].copy();JP[:,n-1]+=dR@acc[2];a=y[6];E=P+ROT(a)@e0;JE=JP;de=DROT(a)@e0
 direction,free=old.cable(E);free+=.016 # old helper subtracts16mm; endpoint is now real nipple exit
 return q,acc,P,JP,E,JE,de,direction,free

def loads(v,n,y):
 q,acc,P,JP,E,JE,de,direction,free=geometry(v,n,y);grad=np.zeros(4*n);U=0.;torque=0.;positions=[]
 for group,rr in groups.items():
  for r in rr:
   c=np.array(r['centroid_mm'])[[0,2]]*.001;mass=r['conditional_mass_kg'];f=np.array([0.,-9.80665*mass])
   if group=='swivel':x=P+ROT(y[6])@(c-route(0)['P'][[0,2]]*.001);J=JP;da=DROT(y[6])@(c-route(0)['P'][[0,2]]*.001);torque+=f@da
   else:
    s=acc[1 if group=='sleeve' else 0];off=c-[.0504,-.095]+s;x=q[0][3][-1]+q[2]@off;J=q[4].copy();J[:,n-1]+=q[3]@off
   grad-=f@J;U-=f@x;positions.append(dict(part_ID=r['part_ID'],conditional_mass_kg=mass,loaded_XZ_m=x.tolist(),force_XZ_N=f.tolist()))
 return grad,U,torque,positions

def evaluate(z,n):
 global Y
 Y=z[-7:];v=z[:4*n];q,acc,P,JP,E,JE,de,direction,free=geometry(v,n,Y)
 # Old contact residual retains actual material contacts and fixed-material Guard load.
 old.SHIFT=acc[2];vals=list(old.evaluate(z,n));previous=t.terminal(v,n);newgrad,U,tau,pos=loads(v,n,Y)
 vals[0]+=previous[9]@previous[6]*z[4*n+1]-direction@JE*z[4*n+1]+newgrad
 return vals,(q,acc,P,JP,E,JE,de,direction,free,U,tau,pos)

def main(tag,deg='30',seed='primaryP1_freeswivel102a'):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=old.CP;D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());assert all(D['part_references'][r['part_ID']]==r['STEP'] for rr in groups.values() for r in rr)
 source=ROOT/'validation/integrated'/seed/'cases.json';r=json.loads(source.read_text())[0];n=r['mesh'];v=np.array(r['state']);base=np.r_[v,r['normal_N'],r['tension_N'],r['corner_force_local_XZ_N'],r['corner_station_m']/m.LP,r['secondary_contact_normal_N'],r['secondary_contact_station_m']/m.LP,r['additional_contact_normal_N'],r['additional_contact_station_m']/m.LP,0.,r['third_contact_station_m']/m.LP]
 if 'free_swivel_unknowns' in r:y=np.array(r['free_swivel_unknowns'])
 else:
  d=np.array(r['actual_swivel_shift_XZ_m'])/.00013;q=old._original_terminal(v,n);dd=q[2]@d;a=np.arctan2(dd[0],dd[1])-route(0)['b'];y=np.r_[d,d,d,a]
 z=np.r_[base,y];z[4*n+5]=0.;station=z[4*n+10];secondary_station=z[4*n+6];old.SHIFT=np.zeros(2);target=old._original_state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(float(deg))['free'])*.001;scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 def eq(z):
  stop();vals,g=evaluate(z,n);res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,JC,J1,J2,gc3,ds3,sr3=vals;qq,acc,P,JP,E,JE,de,direction,free,U,tau,pos=g;T=z[4*n+1];F=z[4*n+2:4*n+4];sw=T*direction+W['swivel'];sl=sw+W['sleeve'];ax=sl+W['axle'];dirs=np.concatenate([qq[2].T@f/np.linalg.norm(f) for f in [ax,sl,sw]])
  return np.r_[res/1e-4,(B[0]-.028)/m.GS,(free-target)/m.GS,(c-old.CENTER-old.RAD*F/np.linalg.norm(F))/m.GS,ds@F,z[4*n+5],z[4*n+6]-secondary_station,gc2/m.GS,ds2,z[4*n+9],z[4*n+10]-station,z[-7:-1]-dirs,(T*(direction@de)+tau)/1e-3]
 indices=[4*n+5,4*n+9];keep=np.array([j for j in range(len(z)) if j not in indices]);template=z.copy();
 def expand(zz):
  full=template.copy();full[keep]=zz;full[indices]=0.;return full
 sol=root(lambda zz:eq(expand(zz))[keep],z[keep],tol=1e-10,options={'maxfev':1800});z=expand(sol.x);vals,g=evaluate(z,n);res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,JC,J1,J2,gc3,ds3,sr3=vals;qq,acc,P,JP,E,JE,de,direction,free,U,tau,pos=g;v=z[:4*n];T=z[4*n+1];F=z[4*n+2:4*n+4];force=float(np.linalg.norm(res/scale));m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,z[4*n+4]*m.LP,z[4*n+6]*m.LP,z[4*n+8]*m.LP,z[4*n+10]*m.LP]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();gg,ll=m.constraints(v,n,None,100);mingap=float(min(a for a,l in zip(gg,ll) if l[0]=='interface'));cabletorque=T*direction@de;align=float(np.arccos(np.clip(direction@(ROT(z[-1])@e0)/.016,-1,1)));checks=dict(solver=bool(sol.success),force=force<1e-8,object=abs(B[0]-.028)<1e-9,cable=abs(free-target)<1e-9,actual_cylinder_contact=abs(c-old.CENTER-old.RAD*F/np.linalg.norm(F)).max()<1e-12,actual_quarter_arc=np.all(c-old.CENTER>=0),nonnegative=min(z[4*n:4*n+4].tolist()+[z[4*n+5],z[4*n+7],z[4*n+9]])>=0,material_stationarity=max(abs(ds@F),abs(ds2))<1e-8,contact_island_gaps=abs(gc2)<1e-9,all_dense_Rail_interface=mingap>=-1e-9,domains=0<z[4*n+4]*m.LP<m.LP and 0<sr<m.L and m.L<=sr2<=.093 and 0<sr3<m.L,assumed_friction_share=.1*9.80665/3<=.4*z[4*n],branch=max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399,nested_normal_seating=max(abs(eq(z)[-7:-1]))<1e-8,free_swivel_moment=abs(cabletorque+tau)<1e-11)
 row=dict(r);row.update(secondary_contact_active=False,secondary_release_equation='exactzero multiplier and fixedunusedstation; ALLdensephysicalRailinequalities retained',state=v.tolist(),command_deg=float(deg),normal_N=float(z[4*n]),tension_N=float(T),corner_force_local_XZ_N=F.tolist(),corner_station_m=float(z[4*n+4]*m.LP),secondary_contact_normal_N=float(z[4*n+5]),secondary_contact_station_m=float(z[4*n+6]*m.LP),secondary_rail_station_m=float(sr),additional_contact_normal_N=float(z[4*n+7]),additional_contact_station_m=float(z[4*n+8]*m.LP),additional_rail_station_m=float(sr2),third_contact_normal_N=0.,third_rail_station_m=float(sr3),free_swivel_unknowns=z[-7:].tolist(),swivel_angle_rad=float(z[-1]),actual_axle_shift_XZ_m=acc[0].tolist(),actual_sleeve_shift_XZ_m=acc[1].tolist(),actual_swivel_shift_XZ_m=acc[2].tolist(),shaft_local_shift_XZ_m=acc[2].tolist(),extra_contact_stations_m=m.EXTRA_POINTS,guard_offset_XZ_m=old.guard(v,n)[2].tolist(),stored_energy_J=float(m.energy(v,n,0)[0]),force_N=force,checks={k:bool(v) for k,v in checks.items()},conditional_rigid_rounded_equations_pass=all(checks.values()))
 dump(out/'cases.json',[row]);np.savez_compressed(out/'state.npz',unknowns=z);dump(out/'carrier_positions.json',pos)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FREE_SWIVEL_SECONDARY_RELEASE_GRAVITY_CONDITIONAL_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),source=ref(source),material_ledger=ref(LEDGER),dependencies=[ref(ROOT/'scripts'/p) for p in ['primary_gravity_rod101b.py','primary_gravity_pullback101.py','primary_islands92c.py','primary_module_design.py']],cases=ref(out/'cases.json'),conditional_group_mass_kg=M,carrier_gravity_potential_J=U,normal_N=float(z[4*n]),tendon_N=float(T),force_N=force,cable_error_m=float(free-target),axis_XZ_m=P.tolist(),exit_XZ_m=E.tolist(),cable_direction_XZ=direction.tolist(),free_swivel_angle_rad=float(z[-1]),cable_swivel_moment_Nm=float(cabletorque),gravity_swivel_moment_Nm=float(tau),axis_moment_residual_Nm=float(cabletorque+tau),wire_axis_misalignment_rad=align,dense_Rail_gap_m=mingap,root_message=str(sol.message),root_nfev=int(sol.nfev),checks=row['checks'],newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Conditional nominal densities; no delivered physicalmass/sourceallowables.','Massless taut flexible cable; actual finite wire cannot be declared clear without newly posed wire and bore check. No catenary/cablegravity/fullproductselfweight.','Planar rigid radial normal seating and free Y rotation. FiniteY reaction/tilt, pressure and axialfriction/preload remain unqualified.','Existing ninepart rodgravity retained; wholeFrontBack compliance/contact/history/time/globalenergy/fullstroke not qualified.']))
 print(json.dumps(dict(checks=row['checks'],force_N=force,T=float(T),N=float(z[4*n]),angle=float(z[-1]),misalignment=align,torques=[float(cabletorque),float(tau)])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
