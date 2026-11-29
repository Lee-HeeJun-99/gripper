"""Actual P1 carrier KKT coupled to existing nonlinear planar rod/contact equations.
No new rod law, arbitrary loads or imposed cable alignment. Spatial Frame unresolved.
"""
import sys,json,shutil,time
import numpy as np
from scipy.optimize import root,nnls,least_squares
import primary_free_swivel103 as fs
from primary_guide_model113 import derivative,CP,NOMINAL_FREE
from primary_guide_route114 import Model,pullback
# Same archived mechanics; fresh actual Front/screw gravity replaces all old quadrature.

from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
fs.grav.SOURCE=ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json';fs.grav.NODES=None;fs.old.CP=CP
from primary_module_design import route

TASK="goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114"
old,m,t=fs.old,fs.m,fs.t
# Physical additional contact crossed into flexibleRail: existing interface law.
old.captured_interface=old.interface

def main(tag,level='1',takeup='0',source='primaryP1_guiderod113c'):
 deg='50';secondary='RELEASE';level=float(level);takeup=float(takeup)
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');model=Model(source);s=model.s;n=s['mesh'];seed=model.src.parent/'carrier.json';c=json.loads(seed.read_text());v=np.array(s['state']);x=np.array(c['unknowns']);active=np.array([0,3,4,5,6,7]);grad=derivative(model.potential,x);J=derivative(model.constraints,x);lam=nnls(J[active].T,grad,maxiter=1000)[0]
 base=np.r_[v,s['normal_N'],s['tension_N'],s['corner_force_local_XZ_N'],s['corner_station_m']/m.LP,s['secondary_contact_normal_N'],s['secondary_contact_station_m']/m.LP,0.,s['additional_contact_station_m']/m.LP,s.get('third_contact_normal_N',0.),s.get('third_contact_station_m',.07747225)/m.LP];nb=len(base)
 if source=='primaryP1_guiderod113c':base[4*n+9]=base[4*n+5];base[4*n+5]=0.;base[4*n+10]=.07747225/m.LP
 lam=np.array(c['dual_Nmm']);alpha=s.get('guide_seating_angle_rad',float(np.arctan2(-.42642414832982817-.00974*9.80665,-.9575158344576937)));z=np.r_[base,x,lam,alpha];additional_station=z[4*n+8];secondary_station=base[4*n+6];old.SHIFT=np.zeros(2);target=(NOMINAL_FREE-(route(0)['free']-route(50)['free']))*.001;scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 # Homotopy records an explicit displaced contact surface; only level1 is physical.
 seedrow=json.loads((ROOT/'validation/integrated/primaryP1_guiderod113c/cases.json').read_text())[0];gstart,_,dstart,_=old.interface(np.array(seedrow['state']),n,.07747225)

 def evaluate(z):
  v=z[:4*n];x=z[nb:nb+14];model.set_center(z[-1],takeup);model.T=z[4*n+1];q=old._original_terminal(v,n);a=q[0][0][-1];pose=np.array([q[5][0]*1000,0,q[5][1]*1000,a]);model.P0=pose[:3];from primary_carrier_potential110 import rotation
  model.R=rotation(a);old.SHIFT=np.zeros(2);vals=list(old.evaluate(z,n));oldport=t.terminal(v,n);ddx,ddp,field=pullback(model,x,pose);pg=derivative(lambda p:model.potential(x,pose=p),pose)+ddp;cg=pg[[0,2]]@q[6];cg[n-1]+=pg[3]*.001
  vals[0]+=oldport[9]@oldport[6]*model.T+cg
  # All endpoint material/Guard contacts and distributed actual Rail gaps retained.
  dg=derivative(model.potential,x)+ddx;J=derivative(model.constraints,x);g=model.constraints(x);kkt=dg-J[active].T@z[nb+14:nb+20];geom=list(model.geometry(x));geom[-1]+=field['extra_length_mm'];model.last_finite_field=field
  return vals,kkt,g,geom,pg
 def support_equation(z):
  f=np.array(model.last_finite_field["guide_force_N"])+[0.,0.,-.00974*9.80665];d=np.array([np.cos(z[-1]),np.sin(z[-1])]);return (d[0]*f[2]-d[1]*f[0])/max(1.,np.linalg.norm(f))
 def equations(z):
  stop();vals,kkt,g,geom,pg=evaluate(z);res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,JC,J1,J2,gc3,ds3,sr3=vals;F=z[4*n+2:4*n+4];free=geom[-1]*.001
  return np.r_[res/1e-4,(B[0]-.028)/m.GS,(free-target)/m.GS,(c-old.CENTER-old.RAD*F/np.linalg.norm(F))/m.GS,ds@F,(gc/m.GS if secondary=='ACTIVE' else z[4*n+5]),(ds1 if secondary=='ACTIVE' else z[4*n+6]-secondary_station),z[4*n+7],z[4*n+8]-additional_station,(gc3-(1-level)*gstart)/m.GS,ds3-(1-level)*dstart,kkt/1e-3,g[active],support_equation(z)]
 indices=[4*n+7]+([4*n+5] if secondary=='RELEASE' else []);keep=np.array([i for i in range(len(z)) if i not in indices]);fixed=z.copy();fixed[indices]=0.
 def expand(y):
  zz=fixed.copy();zz[keep]=y;return zz
 initial=equations(fixed);dump(out/'initial_residual.json',dict(residual=initial.tolist(),norm=float(np.linalg.norm(initial)),gstart=gstart,dstart=dstart))
 diag=np.r_[np.tile(np.r_[np.ones(n)*5,np.ones(n)*1e5],2),np.ones(nb-4*n),np.ones(14),np.ones(6)*100,np.ones(1)]
 lower=np.full(len(z),-np.inf);upper=np.full(len(z),np.inf);lower[4*n+9]=0.;lower[4*n+10]=.074/m.LP;upper[4*n+10]=.080/m.LP
 sol=least_squares(lambda y:equations(expand(y))[keep],fixed[keep],bounds=(lower[keep],upper[keep]),x_scale=1/diag[keep],max_nfev=12,ftol=1e-12,xtol=1e-12,gtol=1e-12)
 z=expand(sol.x);vals,kkt,g,geom,pg=evaluate(z);v=z[:4*n];x=z[nb:nb+14];res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,JC,J1,J2,gc3,ds3,sr3=vals;sh,sl,centers,rots,E,Q,free=geom;F=z[4*n+2:4*n+4];force=float(np.linalg.norm(res/scale));m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,z[4*n+4]*m.LP,z[4*n+6]*m.LP,z[4*n+8]*m.LP,z[4*n+10]*m.LP]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();gg,ll=m.constraints(v,n,None,100);mingap=float(min(a for a,l in zip(gg,ll) if l[0]=='interface'));cableF=np.array(model.last_finite_field['force_on_terminal_N']);field=model.last_finite_field;field.pop('tangents');curve=field.pop('curve_mm');np.savez_compressed(out/'finite_curve.npz',curve_mm=curve);dump(out/'finite_cable_field.json',field)
 checks=dict(physical_homotopy=level==1,guide_support_alignment=abs(support_equation(z))<1e-8,guide_positive_reaction=float(np.array([np.cos(z[-1]),0.,np.sin(z[-1])])@(np.array(model.last_finite_field['guide_force_N'])+[0.,0.,-.00974*9.80665]))>0,actual_spatial_cable_equilibrium=bool(field["actual_spatial_cable_equilibrium"]),massless_string_endmoment_assumption_explicit=True,solver=bool(sol.success),force=force<1e-8,object=abs(B[0]-.028)<1e-9,cable=abs(free*.001-target)<1e-9,actual_cylinder_contact=abs(c-old.CENTER-old.RAD*F/np.linalg.norm(F)).max()<1e-12,actual_quarter_arc=np.all(c-old.CENTER>=0),nonnegative=min(z[4*n:4*n+4].tolist()+[z[4*n+5],z[4*n+7],z[4*n+9]])>=0,material_stationarity=max(abs(ds@F),(abs(ds1) if secondary=='ACTIVE' else 0.),abs(ds3))<1e-8,contact_island_gaps=(abs(gc)<1e-9 if secondary=='ACTIVE' else gc>=-1e-9) and gc2>=-1e-9 and abs(gc3)<1e-9,all_dense_Rail_interface=mingap>=-1e-9,domains=0<z[4*n+4]*m.LP<m.LP and 0<sr<m.L  and 0<sr3<m.L,assumed_friction_share=.1*9.80665/3<=.4*z[4*n],branch=max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399,carrier_stationarity=float(abs(kkt).max())<1e-8,carrier_all_gaps=float(g.min())>=-1e-9,carrier_positive_duals=float(z[nb+14:nb+20].min())>=0,carrier_complementarity=float(abs(g[active]*z[nb+14:nb+20]).max())<1e-8)
 row=dict(s);row.update(guide_seating_angle_rad=float(z[-1]),guide_center_mm=model.CI.tolist(),command_deg=50.,corner_local_XZ_m=c.tolist(),secondary_rail_station_m=float(sr),additional_rail_station_m=float(sr2),third_rail_station_m=float(sr3),gravity_source=ref(fs.grav.SOURCE),state=v.tolist(),normal_N=float(z[4*n]),tension_N=float(z[4*n+1]),corner_force_local_XZ_N=F.tolist(),corner_station_m=float(z[4*n+4]*m.LP),secondary_contact_normal_N=float(z[4*n+5]),secondary_contact_station_m=float(z[4*n+6]*m.LP),additional_contact_normal_N=0.,additional_contact_station_m=float(z[4*n+8]*m.LP),third_contact_normal_N=float(z[4*n+9]),third_contact_station_m=float(z[4*n+10]*m.LP),extra_contact_stations_m=m.EXTRA_POINTS,guard_offset_XZ_m=old.guard(v,n)[2].tolist(),checks={k:bool(v) for k,v in checks.items()},force_N=force,stored_energy_J=float(m.energy(v,n,0)[0]),carrier_spatial_unknowns=x.tolist(),legacy_carrier_fields_are_historical=True,conditional_active_branch_accepted=False)
 dump(out/'cases.json',[row]);dump(out/'carrier.json',dict(unknowns=x.tolist(),cumulative_shift_XZ_mm=sh.tolist(),cumulative_centerline_slope=sl.tolist(),common_axial_translation_mm=float(.05*x[13]),absolute_swivel_angle_rad=float(x[12]),centers_mm=[p.tolist() for p in centers],rotations=[r.tolist() for r in rots],exit_mm=E.tolist(),drum_contact_mm=Q.tolist(),cable_force_N=cableF.tolist(),cable_end_moment_Nmm=field['moment_on_terminal_Nmm'],finite_cable_field=ref(out/'finite_cable_field.json'),free_length_mm=float(free),active_constraints=active.tolist(),dual_Nmm=z[nb+14:nb+20].tolist(),gaps=g.tolist(),generalized_stationarity_residual_Nmm=kkt.tolist(),rod_pose_gradient_N_Nmm=pg.tolist()))
 np.savez_compressed(out/'unknowns.npz',z=z,base_length=nb)
 dump(out/'summary.json',dict(status='ACTUAL_P1_LOWER_MATERIAL_CONTACT_BRANCH_BOUNDED_EXISTING_LEAST_SQUARES_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_rod=ref(model.src),source_carrier=ref(seed),dependencies=[ref(ROOT/'scripts'/p) for p in ['primary_carrier_potential110.py','primary_free_swivel103.py','primary_gravity_rod101b.py','primary_gravity_pullback101.py','primary_guide_route114.py']],command_deg=float(deg),homotopy_level=level,nominal_radial_takeup_mm=takeup,guide_center_mm=model.CI.tolist(),guide_seating_angle_rad=float(z[-1]),guide_support_residual=float(support_equation(z)),guide_force_N=model.last_finite_field['guide_force_N'],secondary_contact_mode=secondary,secondary_gap_m=float(gc),secondary_material_station_m=float(z[4*n+6]*m.LP),mass_quadrature=ref(fs.grav.SOURCE),cases=ref(out/'cases.json'),carrier=ref(out/'carrier.json'),checks=row['checks'],normal_N=row['normal_N'],tendon_N=row['tension_N'],force_N=force,carrier_residual_Nmm=float(abs(kkt).max()),dense_Rail_gap_m=mingap,cable_error_m=float(free*.001-target),common_axial_translation_mm=float(.05*x[13]),lateral_cable_force_N=float(cableF[1]),root_message=str(sol.message),root_nfev=int(sol.nfev),elapsed_s=time.monotonic()-start,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Additional historical contact released with exactzero multiplier/fixed unused probe. Two active freeRail materialstations, including measured .07747225m worstgap seed; all dense actual unilateral gaps retained. No force compensation or tolerance change.', 'Ideal frictionless massless two-circle route in actual107part guide candidate. New nominal126.930688850mm finished cable and original payout are explicit; old124.046mm/finitebending results not transferred.', 'Actual additional closest point entered flexibleRail domain: existing freeRail interface/Jacobian reused instead of rigidTerminal extrapolation. All original domain/gap/force/positive multiplier checks remain.', 'Zero endmoments are idealstring constitutive assumptions, not measured rope moments or capacity. SourceEA/EI/swage/drag/race/fit/full3DFrame/Root/Mount/fixture/globalenergy remain unknown.', 'No physical/system PASS from idealroute equations; all22system gates remain.']))
 print(json.dumps(dict(checks=row['checks'],force_N=force,T=row['tension_N'],N=row['normal_N'],carrier_residual_Nmm=float(abs(kkt).max()),axial_mm=.05*x[13],Fy=cableF[1],message=str(sol.message))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
