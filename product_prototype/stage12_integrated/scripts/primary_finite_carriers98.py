"""Actual finite cone/shaft carrier domains and tapered PET material width.
Analytic scalar/boundary pullbacks. No contact forces across outside domains.
"""
import sys,json,shutil
import numpy as np
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
TASK='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98'

def primitives(kind,x,y=0.,station=80.):
 ex=np.array([1.,0,0]);ey=np.array([0.,1.,0]);ez=np.array([0.,0.,1.])
 if kind=='cone':
  v=(x-[0,y,-88])*[0,1,1];rho=np.linalg.norm(v);er=v/rho;xp=(x[0]+50.2-rho)/2;J=(ex-er)/2
  return np.array([(rho+x[0]-50.2)/np.sqrt(2),xp-47.2,48.7-xp]),np.array([(er+ex)/np.sqrt(2),J,-J]),np.zeros(3)
 if kind=='shaft':
  v=(x-[43,0,-92])*[1,0,1];rho=np.linalg.norm(v);return np.array([rho-1.,x[1]+5.5,5.-x[1]]),np.array([v/rho,ey,-ey]),np.zeros(3)
 # PET material halfwidth from actual 24mm width and0.12 width taper/mm.
 # s measured from model root z=-7mm; CAD taper begins at z=0.
 half=12-.06*(station+7);return np.array([half-x[1],half+x[1],station,86.2-station]),np.array([-ey,ey,np.zeros(3),np.zeros(3)]),np.array([-.06,-.06,1.,-1.])

def main(tag,source,rodsource):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());f=np.load(REPO/d['field']['path']);pp=f['points_0_mm'];u=f['displacement_mm'];tri=f['boundary_triangles_0'];rodpath=ROOT/'validation/integrated'/rodsource/'cases.json';rod=json.loads(rodpath.read_text())[0];s=rod['corner_station_m']*1000;rows=[]
 for y in [-9.5,9.5]:
  rad=np.linalg.norm(pp[:,1:]-[y,-88],axis=1);ids=tri[np.all(abs(rad[tri]+pp[tri,0]-50.2)<1e-6,axis=1)&np.all((pp[tri,0]>=47.2-1e-7)&(pp[tri,0]<=48.5+1e-7),axis=1)]
  for nd in np.unique(ids):rows.append(('cone',pp[nd]+u[nd],y))
 rad=np.linalg.norm(pp[:,[0,2]]-[43,-92],axis=1);ids=tri[np.all(abs(rad[tri]-1.1)<1e-6,axis=1)&np.all(((pp[tri,1]>=-5.5-1e-7)&(pp[tri,1]<=-3.5+1e-7))|((pp[tri,1]>=3.5-1e-7)&(pp[tri,1]<=5+1e-7)),axis=1)]
 for nd in np.unique(ids):rows.append(('shaft',pp[nd]+u[nd],0.))
 curve=json.loads((REPO/d['curved_modes']['path']).read_text())
 for q in curve:
  if q['group']==0:rows.append(('PET_width',pp[q['node']]+u[q['node']],0.))
 origin=np.array([50.4,0,-97.5]);rng=np.random.default_rng(981);traces=[];errors=[]
 for kind,x,y in rows:
  stop();values,J,Js=primitives(kind,x,y,s);dx=rng.normal(size=3)*.1;dt=rng.normal(size=3)*.1;dr=rng.normal(size=3)*.01;ds=.13;owner_t=-J;owner_r=-np.cross(x-origin,J);analytic=J@dx+owner_t@dt+owner_r@dr+Js*ds
  def scalar(h):
   R=Rotation.from_rotvec(h*dr).as_matrix();xx=(x+h*dx-origin-h*dt)@R+origin;return primitives(kind,xx,y,s+h*ds)[0]
  h=.001;c=[(scalar(h/2**j)-scalar(-h/2**j))/(2*h/2**j) for j in range(4)];r4=[(4*c[j+1]-c[j])/3 for j in range(3)];r6=[(16*r4[j+1]-r4[j])/15 for j in range(2)];err=float(abs(r6[-1]-analytic).max());errors.append(err);traces.append(dict(kind=kind,point_mm=x.tolist(),owner_center_y_mm=y,values_mm=values.tolist(),material_gradients=J.tolist(),owner_translation_gradients=owner_t.tolist(),owner_rotation_gradients=owner_r.tolist(),station_gradients=Js.tolist(),boundary_inside=bool(min(values[1:] if kind!='PET_width' else values)>=-1e-9),virtual_work_error=err))
 shaft=[q for q in traces if q['kind']=='shaft'];cone=[q for q in traces if q['kind']=='cone'];pet=[q for q in traces if q['kind']=='PET_width'];support_direction=np.array(rod['shaft_local_shift_XZ_m'])/.0001;angles=np.linspace(0,2*np.pi,4096,endpoint=False);pts=np.c_[43+1.1*np.cos(angles),np.zeros(len(angles)),-92+1.1*np.sin(angles)];center=np.array([43+.1*support_direction[0],0,-92+.1*support_direction[1]]);g=np.linalg.norm((pts-center)[:,[0,2]],axis=1)-1.;exactpoint=np.array([43,0,-92])+np.array([support_direction[0],0,support_direction[1]])*1.1;exactgap=float(np.linalg.norm((exactpoint-center)[[0,2]])-1)
 dump(out/'traces.json',traces);checks=dict(finite_carrier_and_width_virtual_work=max(errors)<1e-8,actual_unshifted_shaft_has_clearance=min(q['values_mm'][0] for q in shaft)>.09,shifted_rigid_coaxial_shaft_touches=abs(exactgap)<1e-12,shifted_dense_circumference_no_penetration=float(g.min())>=-1e-9,actual_cone_finite_domain=all(q['boundary_inside'] for q in cone),current_PET_material_width=all(q['boundary_inside'] for q in pet))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CARRIER_DOMAINS_AND_CLEARANCE_NOT_EQUILIBRIUM',task_id=TASK,candidate_reference=d['candidate_reference'],source=ref(src),rod_source=ref(rodpath),carrier_CAD_source=ref(ROOT/'validation/integrated/primaryP1_carrierprobe98/summary.json'),producer=ref(out/'producer.py'),traces=ref(out/'traces.json'),checks={k:bool(v) for k,v in checks.items()},rows=len(rows),max_virtual_work_error=max(errors),actual_centered_shaft_gap_range_mm=[min(q['values_mm'][0] for q in shaft),max(q['values_mm'][0] for q in shaft)],legacy_zero_gap_shaft_is_actual_hardware_contact=False,shifted_circle_dense_minimum_gap_mm=float(g.min()),shifted_exact_support_gap_mm=exactgap,actual_PET_contact_station_mm=s,actual_PET_halfwidth_mm=12-.06*(s+7),outside_domain_rows={k:sum(not q['boundary_inside'] for q in traces if q['kind']==k) for k in ['cone','shaft','PET_width']},whole_system_release=False,new_equilibrium_solved=False,newly_qualified_system_gate_ids=[],limitations=['Cone x projection bounded by actual bolt47.2..48.7mm. Shaft actual1mm radius and bearing span-5.5..5mm; other shaft sections/groove not silently extended. Outside-domain points cannot carry this interior normal law.','PET width derivative includes material station movement; local plane/strip contrast does not include full curved surface/torsion/edge pressure.','The old1.1mm owner cylinder coincided with bore rather than actual1mm shaft. Its derivative remains a mathematical probe and is excluded as actual shaft load evidence.','Rigid coaxial shaft seating under load is a conditional geometry/contact contrast. No shaft tilt/elasticpressure/friction/headnut equilibrium, no release.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},rows=len(rows),error=max(errors),centered_shaft_gap_mm=[min(q['values_mm'][0] for q in shaft),max(q['values_mm'][0] for q in shaft)],outside={k:sum(not q['boundary_inside'] for q in traces if q['kind']==k) for k in ['cone','shaft','PET_width']})),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
