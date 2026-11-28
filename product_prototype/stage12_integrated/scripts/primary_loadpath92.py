"""Same P1 independently admissible local states -> Root/Motor/Mount cuts.
Actual finite shared Mount/fixture area and first-moment audit; prior invalidsample and overlyrestrictive centroidcontrol preserved.
Preserve original cone FAIL; seated .1mm interface contrast is not product equilibrium.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
from primary_tabs_independent80 import independent
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,box,bounds,common
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from primary_root_connector77 import inside
TASK='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92'
def W(p,f,o):return np.r_[f,np.cross(np.array(p)-o,f)]
def cone(pts,norms,origin,applied,bolts):
 A=np.array([W(p,n,origin) for p,n in zip(pts,norms)]).T;fit=linprog(np.ones(len(pts)),A_eq=A,b_eq=-applied,bounds=(0,None),method='highs');r=dict(necessary_cone_feasible=bool(fit.success),solver_message=fit.message,actual_joint_equilibrium=False)
 if fit.success:
  sums=np.sum([W(p,f*n,origin) for p,n,f in zip(pts,norms,fit.x)],axis=0)+applied;upper=[]
  for b in bolts:
   obj=np.zeros(len(pts));obj[b]=-1;u=linprog(obj,A_eq=A,b_eq=-applied,bounds=(0,None),method='highs');upper.append(dict(index=b,status=int(u.status),upper_axial_N=None if u.status==3 else -float(u.fun)))
  r.update(allocation_N=fit.x.tolist(),direct_force_N_moment_Nmm_residual=sums.tolist(),maximum_direct_residual=float(abs(sums).max()),connector_upper_bounds=upper,actual_installed_preload_N=None)
 return r

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());parts={k:read(REPO/cad['part_references'][k]['path']) for k in ['F0_ROOT_BACK','PRODUCT_MOUNT','BENCH_SUPPORT']};ro=np.array([64.,0,-7.]);mo=np.array([30.,-6.,-20.]);rp=[];rn=[]
 for x in [61.,67.]:
  for y in [-18.,18.]:rp.append([x,y,-7.]);rn.append([0.,0,1])
 for y in [-16.,16.]:rp.append([64.,y,-3.]);rn.append([0.,0,-1])
 for y in [-16.,16.]:
  for n in [[1.,0,0],[-1.,0,0],[0,1.,0],[0,-1.,0]]:rp.append([64.,y,-7.]);rn.append(n)
 mp=[];mn=[]
 for x in [-32.,30.,92.]:
  for y in [-53.,40.]:mp.append([x,y,-20.]);mn.append([0.,0,1])
 for x,y in cad['mount_ports_xy_mm']:mp.append([x,y,-20.]);mn.append([0.,0,-1])
 for x,y in cad['key_centres_xy_mm']:mp.append([x+4.1,y,-21.5]);mn.append([-1.,0,0])
 rp=np.array(rp);rn=np.array(rn);mp=np.array(mp);mn=np.array(mn);rw=[dict(point_mm=p.tolist(),Root_above=inside(parts['F0_ROOT_BACK'],p+[0,0,.001]),Mount_below=inside(parts['PRODUCT_MOUNT'],p-[0,0,.001])) for p in rp[:4]];historical_mw=[dict(point_mm=p.tolist(),Mount_above=inside(parts['PRODUCT_MOUNT'],p+[0,0,.001]),Fixture_below=inside(parts['BENCH_SUPPORT'],p-[0,0,.001])) for p in mp[:6]]
 # Actual finite BRep shared patches after explicit positive-x key takeup.
 dx=.1;seated=translate(parts['PRODUCT_MOUNT'],dx,0,0);assert common(seated,parts['BENCH_SUPPORT'])<1e-8;patches=[];mp=[];mn=[];mw=[];whole_area=0.;whole_moment=np.zeros(3)
 for face in common_faces(seated,parts['BENCH_SUPPORT'],2,-20.):
  fullarea,fullcent,_=surface_moment(face);whole_area+=fullarea;whole_moment+=fullarea*fullcent;bb=np.array(bounds(face));xs=np.linspace(bb[0],bb[3],9);ys=np.linspace(bb[1],bb[4],9)
  for xl,xh in zip(xs[:-1],xs[1:]):
   for yl,yh in zip(ys[:-1],ys[1:]):
    clipped=BRepAlgoAPI_Common(face,box(xl,yl,-20.01,xh-xl,yh-yl,.02)).Shape();ar,cent,_=surface_moment(clipped)
    if ar>1e-9:patches.append(dict(role='actual_planar_compression',area_mm2=float(ar),centroid_mm=cent.tolist(),bounds_mm=bounds(clipped),normal=[0.,0,1.]));mp.append(cent.tolist());mn.append([0.,0,1.]);mw.append(dict(point_mm=cent.tolist(),Mount_above=inside(seated,cent+[0,0,.001]),Fixture_below=inside(parts['BENCH_SUPPORT'],cent-[0,0,.001])))
 compression_count=len(mp);boltids=[]
 for x,y in cad['mount_ports_xy_mm']:boltids.append(len(mp));mp.append([x,y,-20.]);mn.append([0.,0,-1.])
 keyids=[]
 for x,y in cad['key_centres_xy_mm']:
  for face in common_faces(seated,parts['BENCH_SUPPORT'],0,x+4.1):
   ar,cent,_=surface_moment(face)
   if ar>1e-9:keyids.append(len(mp));mp.append(cent.tolist());mn.append([-1.,0,0]);patches.append(dict(role='actual_key_wall_after_.1mm_takeup',area_mm2=float(ar),centroid_mm=cent.tolist(),normal=[-1.,0,0]))
 assert compression_count>0 and len(keyids)==2;mp=np.array(mp);mn=np.array(mn)
 rows=[];facts=ROOT/'models/standard_drive/batch6_sources1/reviewed.json';mf=json.loads(facts.read_text())['motor']
 for deg in [40]:
  assert not(ROOT/'runtime/STOP').exists();src=ROOT/'validation/integrated'/'primaryP1_islands92c_40n64/cases.json';aud=ROOT/'validation/integrated'/'primaryP1_islandsaudit92d_40n64/audits.json';r=json.loads(src.read_text())[0];a=json.loads(aud.read_text())[0];assert a['source']==ref(src) and a['accepted_local_branch'];v=np.array(r['state']);data,P,_=independent(v,r['mesh']);th=data[0][1][-1];R=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]]);B=data[0][0][-1]+R@[-.0224,-.009];C=np.array([0.,.020]);D=P-C;u=D/np.linalg.norm(D);ratio=.01125/np.linalg.norm(D);nr=ratio*u+np.sqrt(1-ratio**2)*np.array([-u[1],u[0]]);Q=C+.01125*nr;t=(Q-P)/np.linalg.norm(Q-P);F=r['tension_N']*t;G=np.array([r['normal_N'],-.1*9.80665/3]);p3=np.array([P[0]*1000,0,P[1]*1000]);b3=np.array([B[0]*1000,0,B[1]*1000]);c3=np.array([0.,0,20.]);q3=np.array([Q[0]*1000,0,Q[1]*1000]);ft=np.array([F[0],0,F[1]]);fg=np.array([G[0],0,G[1]]);rootap=W(p3,ft,ro)+W(b3,fg,ro);motorap=W(q3,-ft,mo);root_at_mount=np.r_[rootap[:3],rootap[3:]+np.cross(ro-mo,rootap[:3])];mountap=root_at_mount+motorap;mountap[3:]+=np.cross([dx,0,0],mountap[:3]);external=W(b3+[dx,0,0],fg,mo);balance=mountap-external;rootfit=cone(rp,rn,ro,rootap,[4,5]);mountfit=cone(mp,mn,mo,mountap,boltids);centred=cone(mp[:compression_count+4],mn[:compression_count+4],mo,mountap,boltids);tau=r['tension_N']*.01125;stall=mf['extrapolated_stall_torque_kgcm']*.0980665;current=mf['no_load_current_A']+(mf['extrapolated_stall_current_A']-mf['no_load_current_A'])*tau/stall;rpm=mf['no_load_rpm']*(1-tau/stall)
  rows.append(dict(command_deg=deg,source=ref(src),independent_BRep_audit=ref(aud),normal_N=r['normal_N'],tension_N=r['tension_N'],root_applied_sixwrench_N_Nmm=rootap.tolist(),motor_applied_at_mount_origin_sixwrench_N_Nmm=motorap.tolist(),mount_applied_sixwrench_N_Nmm=mountap.tolist(),independent_external_only_sixwrench_N_Nmm=external.tolist(),direct_root_motor_external_balance=balance.tolist(),Root_necessary_standard_connector=rootfit,Mount_necessary_seated_cone=mountfit,Mount_centred_frictionless_cone_feasible=centred['necessary_cone_feasible'],drum_running_torque_Nm=tau,conditional_motor_current_A=current,conditional_motor_rpm=rpm,current_general_recommendation_screen=bool(current<=.4),guaranteed_continuous_rating=False,protected_peak_Nm=None,actual_full102body_equilibrium=False))
 checks=dict(all102hashes=True,actual_Root_lands=all(q['Root_above'] and q['Mount_below'] for q in rw),actual_Mount_fixture_shared_area=abs(sum(q['area_mm2'] for q in patches if q['role']=='actual_planar_compression')-whole_area)<1e-7,actual_Mount_fixture_shared_area_moment=float(abs(sum((q['area_mm2']*np.array(q['centroid_mm']) for q in patches if q['role']=='actual_planar_compression'),np.zeros(3))-whole_moment).max())<1e-6,all_local_states_independently_admissible=True,root_motor_internal_cancellation=max(max(abs(v) for v in q['direct_root_motor_external_balance']) for q in rows)<1e-8,necessary_cones=all(q['Root_necessary_standard_connector']['necessary_cone_feasible'] and q['Mount_necessary_seated_cone']['necessary_cone_feasible'] for q in rows),direct_all6_residuals=max(q[k].get('maximum_direct_residual',1e9) for q in rows for k in ['Root_necessary_standard_connector','Mount_necessary_seated_cone'])<1e-8,centred_mount_shear_negative_control=all(not q['Mount_centred_frictionless_cone_feasible'] for q in rows))
 dump(out/'ports.json',dict(root_origin_mm=ro.tolist(),root_points_mm=rp.tolist(),root_directions=rn.tolist(),mount_origin_mm=mo.tolist(),mount_points_mm=mp.tolist(),mount_directions=mn.tolist(),Root_lands=rw,Mount_fixture_lands=mw,historical_unsupported_samples=historical_mw,actual_seated_shared_patches=patches,interface_translation_x_mm=dx,key_contact_columns=keyids,M5_axial_columns=boltids,whole_shared_area_mm2=float(whole_area),whole_shared_first_moment_mm3=whole_moment.tolist(),centroid_witness_interpretation='For nonconvex clipped actualpatches, area centroid need not lie in material. Its resultant still equals finiteuniform traction; centroid_inside flags are diagnostic only.85b incorrectly required all suchcentroids inside. OriginalFAIL preserved.'));dump(out/'loads.json',rows)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_SEATED_MOUNT_LOCAL_LOADPATH_CONTRAST_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts'/x) for x in ['primary_tabs_independent80.py','primary_root_connector77.py','primary_mount_load76c.py','primary_loadpath85.py','primary_loadpath85b.py','primary_anchor_contact38.py']],manufacturer_facts=ref(facts),ports=ref(out/'ports.json'),loads=ref(out/'loads.json'),checks=checks,rows=len(rows),max_running_torque_Nm=max(r['drum_running_torque_Nm'] for r in rows),max_conditional_current_A=max(r['conditional_motor_current_A'] for r in rows),actual_full_product_equilibria=0,physical_selfweight=None,physical_mass_kg=None,installed_preload_N=None,source_strength_minima=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['New independently force/geometry-admissible40degree64element localstate with bothRail sides explicitly checked. IdealRoot,rigidTerminal,typicalmoduli,mu.4 andhypotheticalequal3Finger100gshare. Not a continuousmotion interval or actual3Finger closure.','Reuse existing necessary Rootstandard signed-shear connector. Mountcompression uses exactBRep clippedsharedpatches after explicit .1mmpositivex takeup; two realkeywall commonfaces. Historicalsample30,40,-20 has nofixture and is excluded by actualabsence, not a relaxedgate. M5axialconnector remains a conditional fixedaxis model; shift/tilt/preload not resolved. These are explicit connector requirements, not physicaljoint fixation, elasticpreload, stiffness, friction or capacity.','All six N/Nmm wrenches include actual deformed cableport/objectedge and motor return; tendon internal forces/torque cancel only across wholeproduct. Unknown selfweight/inertia/host/protectedpeak remainnull.','Bolt upperforces unbounded without elastic/preload/sourceclosure; minima allocations cannot certify strength. Current/speed interpolation is conditional, not duty/thermal/bearing or guaranteed limiter proof.']))
 print(json.dumps(dict(checks=checks,loads=rows)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
