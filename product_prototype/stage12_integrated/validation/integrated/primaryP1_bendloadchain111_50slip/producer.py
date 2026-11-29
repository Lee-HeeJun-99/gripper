"""Fresh actual nonlinear P1 pose to Root/drive/Mount necessary six-wrench cuts.
Reuses current source-backed standard connector equations. No fitted reactions,
physical selfweight=0 assumption, arbitrary external force cancellation or cap.
"""
import sys,json,shutil,math
import numpy as np
from scipy.optimize import linprog
from scipy.integrate import simpson
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_tabs_independent80 import independent
from primary_module_design import Ry,route
from primary_root_connector77 import inside
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
TASK='goal_primary_locknut110a_finite_tangent_cable_and_terminal_thread_weight_path111'
def W(p,f,o):return np.r_[f,np.cross(p-o,f)]
def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/source/'cases.json';s=json.loads(src.read_text())[0];n=s['mesh'];data,P,_=independent(np.array(s['state']),n);R=Ry(data[0][1][-1]);shift=np.array(s['actual_swivel_shift_XZ_m']);P=np.array([P[0]*1000,0,P[1]*1000])+R@np.array([shift[0]*1000,0,shift[1]*1000]);C=np.array([0.,0,20.]);carrierpath=ROOT/'validation/integrated'/source/'carrier.json';cc=json.loads(carrierpath.read_text());P=np.array(cc['centers_mm'][2]);E=np.array(cc['exit_mm']);Q=np.array(cc['drum_contact_mm']);direction=(Q-E)/np.linalg.norm(Q-E);F=np.array(cc['cable_force_N']);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);off=s['guard_offset_XZ_m'];B=end+R@np.array([off[0]*1000,0,off[1]*1000]);Fc=np.array([s['normal_N'],0,-.1*9.80665/3]);origin=np.array([64.,0,-7.]);fieldpath=ROOT/'validation/integrated'/source/'finite_cable_field.json';field=json.loads(fieldpath.read_text());Fm=np.array(field['force_on_drum_N']);M=np.array(field['moment_on_terminal_Nmm']);Mm=np.array(field['moment_on_drum_Nmm']);curvesrc=ROOT/'validation/integrated'/source/'finite_curve.npz';xyz=np.load(curvesrc)['curve_mm'];L=field['length_mm'];mu=field['linear_mass_kg_per_mm'];wg=np.array([0.,0.,-9.80665*mu]);axis=np.linspace(0,L,len(xyz))
 def freegravity(o):return np.r_[wg*L,simpson(np.cross(xyz-o,wg),x=axis,axis=0)]
 def cableW(o):return W(E,F,o)+W(Q,Fm,o)+np.r_[np.zeros(3),M+Mm]
 rootW=W(E,F,origin)+np.r_[np.zeros(3),M]+W(B,Fc,origin);motorW=W(Q,Fm,origin)+np.r_[np.zeros(3),Mm];externalW=W(B,Fc,origin)+freegravity(origin);cablepair=cableW(origin)

 gp=ROOT/'validation/integrated'/source/'gravity_positions.json';from primary_gravity_pullback101 import analytic;import primary_free_swivel103 as fs;fs.old.SHIFT=np.array(s['actual_swivel_shift_XZ_m']);fs.grav.SOURCE=ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json';fs.grav.NODES=None;gravity=analytic(np.array(s['state']),n,fs.t)[2];carrier=[]
 from primary_carrier_potential110 import Model
 model=Model()
 for i,rr in enumerate(model.groups):
  for r in rr:
   pos=np.array(cc['centers_mm'][i])+np.array(cc['rotations'][i])@(np.array(r['centroid_mm'])-model.nom);carrier.append(dict(part_ID=r['part_ID'],position_mm=pos.tolist(),force_N=[0.,0.,-r['conditional_mass_kg']*9.80665]))
 qn=json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json').read_text())['levels'][s['gravity_bins']]
 def gravityW(o):
  return sum((W(np.array([g['loaded_XZ_m'][0]*1000,q['centroid_mm'][1],g['loaded_XZ_m'][1]*1000]),np.array([g['force_XZ_N'][0],0,g['force_XZ_N'][1]]),o) for g,q in zip(gravity,qn)),np.zeros(6))+sum((W(np.array(g['position_mm']),np.array(g['force_N']),o) for g in carrier),np.zeros(6))
 rootW+=gravityW(origin);externalW+=gravityW(origin)
 pts=[];norms=[];labels=[]
 for x in [61.,67.]:
  for y in [-18.,18.]:pts.append([x,y,-7.]);norms.append([0,0,1]);labels.append('actual_Root_land_compression')
 for y in [-16.,16.]:pts.append([64,y,-3.]);norms.append([0,0,-1]);labels.append('M3_axial_standard_connector_UNQUALIFIED')
 for y in [-16.,16.]:
  for a in [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]]:pts.append([64,y,-7.]);norms.append(a);labels.append('M3_signed_shear_take_up_UNQUALIFIED')
 A=np.array([W(np.array(p),np.array(f),origin) for p,f in zip(pts,norms)]).T;lp=linprog(np.ones(len(pts)),A_eq=A,b_eq=-rootW,bounds=(0,None),method='highs');assert lp.success
 no_shear=linprog(np.ones(6),A_eq=A[:,:6],b_eq=-rootW,bounds=(0,None),method='highs');maxima=[]
 for i in [4,5]:
  obj=np.zeros(len(pts));obj[i]=-1;r=linprog(obj,A_eq=A,b_eq=-rootW,bounds=(0,None),method='highs');maxima.append(dict(bolt=i-4,status=r.status,upper_force_N=None if r.status==3 else -r.fun))
 root=read(REPO/D['part_references']['F0_ROOT_BACK']['path']);mount=read(REPO/D['part_references']['PRODUCT_MOUNT']['path']);witness=[dict(point_mm=p,root_above=inside(root,np.array(p)+[0,0,.001]),mount_below=inside(mount,np.array(p)-[0,0,.001])) for p in pts[:4]]
 sections=[];As=math.pi*(3-.9382*.5)**2/4;dc=3-1.226869*.5;Ac=math.pi*dc*dc/4;Z=math.pi*dc**3/32
 for i in range(2):
  v=lp.x[6+4*i:10+4*i];V=math.hypot(v[0]-v[1],v[2]-v[3]);N=lp.x[4+i];sig=N/As+V*9/Z;sections.append(dict(bolt=i,additional_axial_N=N,signed_shear_N=V,conditional_fullgrip9mm_bending_Nmm=V*9,conditional_combined_section_MPa=math.sqrt(sig*sig+3*(V/Ac)**2),source_allowable_MPa=None,margin=None))
 torque=abs((np.cross(Q-C,Fm)+Mm)[1])*.001;stall=.0980665*1.7;drive=dict(drum_radius_mm=11.25,cable_port_mm=P.tolist(),drum_tangent_mm=Q.tolist(),cable_direction=direction.tolist(),tendon_N=s['tension_N'],torque_Nm=torque,archived_typical_current_A=.1+1.5*torque/stall,archived_typical_speed_rpm=310*(1-torque/stall),protected_peak_A=None,actual_winding_L_H=None,shutdown_delay_s=None,fault_energy_J=None)
 # Wrench cut at physical interface origins: force/moment transfer, no new support.
 cuts=[]
 for name,o in [('Root_mount',[64,0,-7]),('productMount_fixture',[30,-6,-20]),('fixture_externalplate',[30,-6,-31])]:
  o=np.array(o,float);rw=W(E,F,o)+np.r_[np.zeros(3),M]+W(B,Fc,o)+gravityW(o);mw=W(Q,Fm,o)+np.r_[np.zeros(3),Mm];ew=W(B,Fc,o)+gravityW(o)+freegravity(o);cuts.append(dict(interface=name,origin_mm=o.tolist(),conditional_Root_applied_N_Nmm=rw.tolist(),conditional_drive_applied_N_Nmm=mw.tolist(),sum_to_ground_N_Nmm=(rw+mw).tolist(),external_object_N_Nmm=ew.tolist(),cable_internal_cancellation_error=float(abs(rw+mw-ew).max()),actual_support_distribution_solved=False))
 checks=dict(unprovided_physical_drum_clamp=False,source_local_branch_checks=all(s['checks'].values()),actual_current_Root_lands=all(x['root_above'] and x['mount_below'] for x in witness),cable_force_moment_action_reaction=float(abs(cablepair-freegravity(origin)).max())<1e-8,actual_Root_connector_necessary_six_wrench=float(abs(A@lp.x+rootW).max())<1e-8,centred_frictionless_no_shear_rejected=not no_shear.success,unbounded_preload_detected=all(x['status']==3 for x in maxima),all_network_cuts_close=max(c['cable_internal_cancellation_error'] for c in cuts)<1e-8,drum_torque_matches_radius=abs(torque-.01125*s['tension_N'])<1e-10)
 dump(out/'loadchain.json',dict(spatial_carrier_source=ref(carrierpath),actual_spatial_carrier_gravity=carrier,partial_material_gravity_N_Nmm=gravityW(origin).tolist(),partial_gravity_source=ref(src),root_origin_mm=origin.tolist(),actual_Guard_contact_mm=B.tolist(),conditional_contact_force_N=Fc.tolist(),Root_applied_N_Nmm=rootW.tolist(),drive_applied_N_Nmm=motorW.tolist(),external_object_N_Nmm=externalW.tolist(),cable_internal_pair_N_Nmm=cablepair.tolist(),finite_free_cable_gravity_N_Nmm=freegravity(origin).tolist(),finite_cable_field=ref(fieldpath),finite_curve=ref(curvesrc),finite_cable_on_terminal_moment_Nmm=M.tolist(),finite_cable_on_drum_moment_Nmm=Mm.tolist(),support_points_mm=pts,support_directions=norms,labels=labels,conditional_minimum_LP_forces_N=lp.x.tolist(),unbounded_connector_maxima=maxima,section_sizing=sections,actual_Root_land_witness=witness,cuts=cuts,drive=drive,unavailable_terms=dict(product_selfweight=None,inertia=None,preload=None,friction=None,RootMotorhost_compliance=None,actual_support_distribution=None)))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CABLE_ROOT_DRIVE_MOUNT_GROUND_NECESSARY_WRENCH_CUTS_DRUMCLAMP_UNPROVIDED',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),source=ref(src),loadchain=ref(out/'loadchain.json'),source_connector=ref(ROOT/'scripts/primary_root_connector77.py'),source_review=ref(ROOT/'validation/integrated/primary_cycle77_record/source_review.json'),motor_source=ref(ROOT/'validation/integrated/primary_cycle90_record/source_review.json'),checks={k:bool(v) for k,v in checks.items()},drive=drive,Root_applied_N_Nmm=rootW.tolist(),section_sizing=sections,physical_mass_inertia=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actualfinitefreecableforce/endmoments and independentlyintegratedfreecablegravity included at allthree6wrenchcuts. Fterminal+Fdrum is weight, not0; cablemoments not silentlycancelled.','Drum tangentclamp/free-to-wrap curvaturecouple is UNPROVIDED. Wrapped/tailcable/rotor/remaininghostweights and actualhostcompliance are not complete in thesepartialcuts; missingterms are unknown, notzero.','Fresh actual nonlinearrod pose/Guardcircle/cabletangent, not prescribed commoncurvature or archived route40 loads. Equal100g/3 and mu.4 remain hypothetical. IdealRoot, rigidTerminal, source typical materials remain.','Partial actual material gravity includes skin/rails/FramefixedTerminal/carrier/swivel and excludes cable; densities are sensitivities. Finite freecable endpointwrenches equal integratedfreecableweight in combined Root+drive cuts; no arbitrary compensatingforce/moment is added. This is necessary equilibrium bookkeeping, not solved Root/Motorhost/Mount/fixture contact/strength.','Actual current Root/Mount opposingmaterial witnesses and existing M3 standardconnector are reused. MinimumLP allocation is not an upper force bound; preload selfstress leaves axial maxima unbounded. No source allowable/margin.','Motor typical interpolation not a protected peak, duty, continuous torque/speed or installed hardware qualification.','Missing physicalselfweight/inertia/preload/contact/compliance are null, not zero. Originalbody1percent/time.1percent/history/globalenergy/fullstroke/Stage1/final3Finger/all22 remain.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},drive=drive,Root=rootW.tolist(),sections=sections)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
