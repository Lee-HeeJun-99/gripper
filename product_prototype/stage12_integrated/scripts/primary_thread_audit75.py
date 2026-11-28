"""Actual83 finite M3 threads: independent material, feed and demand traction audit.
Both actual RF pairs. Real finite patches, source-cut demand, no capacity/release.
"""
import sys,json,math,shutil,time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
from numpy.polynomial.legendre import leggauss
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
from primary_keeper_coupled71 import pointdist,wrench
from primary_clocked62 import spin
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,common,volume,translate,bounds,overlap
from validate_thread49f import classification
P=.5;K=P/(2*math.pi);RE0=2.35/2;RE1=2.98/2;RPE=2.6552404736/2;RI0=2.48/2;RI1=3.1/2;RPI=2.6952404736/2;CLEAR=(RPI-RPE)/math.sqrt(3)

def main():
 start=time.monotonic();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_thread75a/summary.json';cad=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in [*cad['part_references'].values(),cad['assembly'],cad['BOM']]);parts={n:read(REPO/r['path']) for n,r in cad['part_references'].items()};bb={n:bounds(s) for n,s in parts.items()};old=json.loads((REPO/cad['parent']['path']).read_text());cut=ROOT/'validation/integrated/primaryP1_floor65c/contact_fields.json';row=next(q for q in json.loads(cut.read_text())['rows'] if q['ground_mu_ASSUMED']==.3);poses=[];profiles=[];materials=[];axial=[];patches=[];loads=[]
 ab=math.pi*RE0**2+quad(lambda r:2*math.pi*r*(1-2*(P/4+(r-RPE)/math.sqrt(3))/P),RE0,RE1,epsabs=1e-12)[0];an=math.sqrt(3)/2*5.5**2-math.pi*RI1**2+quad(lambda r:2*math.pi*r*(2*(P/4+(r-RPI)/math.sqrt(3))/P),RI0,RI1,epsabs=1e-12)[0]
 q,w=leggauss(4)
 for i,y in enumerate([-16.,16.]):
  assert not(ROOT/'runtime/STOP').exists();bn=f'F0_RF{i}_BOLT';nn=f'F0_RF{i}_NUT';b=parts[bn];n=parts[nn]
  slab=box(60,y-4,-14,8,8,1.5)
  for name,A in [(bn,ab),(nn,an)]:
   v=common(parts[name],slab);materials.append(dict(part=name,actual_volume_mm3=v,independent_volume_mm3=A*1.5,relative_error=abs(v-A*1.5)/(A*1.5),band_z_mm=[-14,-12.5],pitches=3,changed_volume_mm3=volume(parts[name])-volume(read(REPO/old['part_references'][name]['path']))))
  for j in range(8):
   theta=2*math.pi*(2+(j+.31)/8);r=1.27+.16*((j%4)/3);c=-15+K*theta;xy=[64+r*math.cos(theta),y+r*math.sin(theta)]
   for side in [-1,1]:
    ze=c+side*(P/4+(r-RPE)/math.sqrt(3));zi=c+side*(P/4+(r-RPI)/math.sqrt(3));be=[classification(b,xy+[ze+side*e]) for e in [-1e-4,1e-4]];ni=[classification(n,xy+[zi+side*e]) for e in [-1e-4,1e-4]];profiles.append(dict(bolt=bn,nut=nn,r_mm=r,theta_rad=theta,side=side,actual_bolt=be,expected_bolt=['OUT','IN'],actual_nut=ni,expected_nut=['IN','OUT']))
  # Positive/negative axial backlash independently bracketed at actual BRep.
  for sign in [-1,1]:
   values=[common(translate(b,0,0,sign*d),n) for d in [.010,.014]];axial.append(dict(bolt=bn,sign=sign,before_mm=.010,after_mm=.014,actual_volumes_mm3=values,analytic_stop_mm=CLEAR))
  # RH threaded feed, nut installed from below BEFORE bolt, keeper/pin absent.
  # Exact pair fit checked at every listed pose, all other actual parts checked.
  for dz in [3.,2.25,1.5,.75,.25,0.]:
   posed=translate(spin(b,64,y,math.degrees(dz/K)),0,0,dz);hits=[]
   for name,s in parts.items():
    if name==bn or name in ['ROOT_SOCKET_KEEPER','ROOT_SOCKET_KEEPER_INSTALLED_SPLIT_PIN']:continue
    if overlap(bounds(posed),bb[name]):
     v=common(posed,s)
     if v>1e-8:hits.append(dict(part=name,intersection_mm3=v))
   poses.append(dict(bolt=bn,dz_mm=dz,rotation_rad=dz/K,hits=hits,scope='Finite screw-feed samples; nut held by cage, keeper/pin not yet installed; NOT continuous CCD/thread start/tolerance/tool qualification.'))
  # Contact at negative bolt axial takeup: actual lower bolt groove / nut flank.
  # These are interior radial/axial finite patches, avoiding every runout/end.
  seated=translate(b,0,0,-CLEAR);columns=[];areas=[];local=[]
  for turn in [2,3,4]:
   for j in range(12):
    alo=2*math.pi*(turn+j/12);ahi=2*math.pi*(turn+(j+1)/12);col=np.zeros(6);area=0.;witnesses=[]
    for qr,wr in zip(q,w):
     r=1.365+.105*qr
     for qa,wa in zip(q,w):
      a=(alo+ahi)/2+(ahi-alo)/2*qa;z=-15+K*a-(P/4+(r-RPI)/math.sqrt(3));p=np.array([64+r*math.cos(a),y+r*math.sin(a),z]);er=np.array([math.cos(a),math.sin(a),0.]);et=np.array([-math.sin(a),math.cos(a),0.]);nr=er/math.sqrt(3)-K/r*et+[0,0,1.];da=r*np.linalg.norm(nr)*.105*(ahi-alo)/2*wr*wa;normal=nr/np.linalg.norm(nr);col+=wrench(p-np.array([64,y,-13.2]),normal)*da;area+=da
      # Every quadrature point is independently located on BOTH actual solids.
      witnesses.append(dict(point_mm=p.tolist(),bolt_distance_mm=pointdist(seated,p),nut_distance_mm=pointdist(n,p)))
    columns.append(col);areas.append(area);local.append(dict(turn=turn,theta_range_rad=[alo,ahi],area_mm2=area,wrench_per_MPa_N_Nmm=col.tolist(),witnesses=witnesses))
  A=np.array(columns).T;F=float(row['connector_required_N']['root_connector_'+str(i)]);target=np.array([0.,0.,F,0,0,-K*F]);lp=linprog(np.array(areas),A_eq=A,b_eq=target,bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});free=linprog(np.ones(len(columns)),A_eq=A,b_eq=np.array([0.,0.,F,0,0,0.]),bounds=(0,None),method='highs');twist=np.array([0,0,K,0,0,1.]);work=A.T@twist
  for patch,pressure in zip(local,lp.x if lp.success else np.zeros(len(columns))):patch['conditional_pressure_MPa']=float(pressure)
  patches.append(dict(bolt=bn,nut=nn,bolt_axial_take_up_mm=-CLEAR,patches=local));loads.append(dict(bolt=bn,source_conditional_connector_force_N=F,finite_flank_wrench_N_Nmm=target.tolist(),required_socket_countertorque_Nmm=K*F,finite_patch_LP_success=bool(lp.success),maximum_residual_N_Nmm=None if not lp.success else float(abs(A@lp.x-target).max()),max_pressure_MPa=None if not lp.success else float(lp.x.max()),screw_null_work_error=float(abs(work).max()),without_countertorque_rejected=not free.success,headseat_now_open_gap_mm=CLEAR,operating_equilibrium=False))
 checks=dict(all83_actual_identity=True,actual_material_volume=all(x['relative_error']<1e-5 for x in materials),both_finite_flank_profiles=all(x['actual_bolt']==x['expected_bolt'] and x['actual_nut']==x['expected_nut'] for x in profiles),actual_both_axial_backlash_brackets=all(x['actual_volumes_mm3'][0]<1e-8 and x['actual_volumes_mm3'][1]>1e-5 for x in axial),actual_screwfeed_samples_clear=all(not x['hits'] for x in poses),finite_patch_on_both_actual_flanks=all(max(x['bolt_distance_mm'],x['nut_distance_mm'])<1e-7 for a in patches for b in a['patches'] for x in b['witnesses']),conditional_actual_cut_wrench=all(x['finite_patch_LP_success'] and x['maximum_residual_N_Nmm']<1e-8 for x in loads),free_screw_mode_retained=all(x['screw_null_work_error']<1e-10 and x['without_countertorque_rejected'] for x in loads))
 dump(out/'summary.json',dict(status='ACTUAL_P1_M3_FINITE_THREAD_FEED_AND_CONDITIONAL_TRACTION_REFERENCE' if all(checks.values()) else 'ACTUAL_P1_M3_THREAD_INDEPENDENT_FAIL',candidate_reference=ref(cp),producer=ref(out/'producer.py'),physical_load_source=ref(cut),checks={k:bool(v) for k,v in checks.items()},actual_parts=83,material_volume=materials,flank_profiles=profiles,axial_backlash=axial,screwfeed_poses=poses,finite_flank_loads=loads,finite_flank_patches=patches,contact_quadrature_order=4,contact_integration_converged=False,accepted83body_physical_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Actual conditional sourcecut demands, NOT100g operating equilibrium/preload or arbitrary1N coupon. Full system sourcecut validity remains unqualified.','Finite patches pressure feasible necessary cone, NOT elastic contact pressure or sourced capacity. Nut cage and keeper/pin/Root/bolt bending remain coupled unsolved.','Axial takeup opens actual headseat; do NOT combine headseat zero-gap forces with this state. Opposite threadflank or elastic preload is needed for tightening.','Design profile not supplier6g/6H, all source minima/runout/material/mesh/time/globalenergy and22system gates unchanged. Finite feed samples not CCD.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},loads=loads,failed_material=[x for x in materials if x['relative_error']>=1e-5],failed_profile=[x for x in profiles if x['actual_bolt']!=x['expected_bolt'] or x['actual_nut']!=x['expected_nut']],failed_feed=[x for x in poses if x['hits']])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main())
