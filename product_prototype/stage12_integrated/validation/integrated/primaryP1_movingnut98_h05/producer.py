"""Actual Back/nut moving finite footprint, including actual circular clearance.
Differentiated polygon clipping on existing P1 triangles; no new equilibrium solver.
"""
import sys,json,shutil
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
TASK='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98'

def clip(poly,equations):
 for normal,b in equations:
  if not poly:break
  values=[-(q[0][1:]@normal+b) for q in poly]
  if min(values)>=0:continue
  if max(values)<0:return []
  result=[]
  for a,c,da,dc in zip(poly,poly[1:]+poly[:1],values,values[1:]+values[:1]):
   if da>=0:result.append(a)
   if da<0<dc or dc<0<da:
    va,Ja=a;vc,Jc=c;dda=-normal@Ja[1:];ddc=-normal@Jc[1:];den=da-dc;s=da/den;ds=(dda*den-da*(dda-ddc))/den**2
    result.append((va+s*(vc-va),Ja+s*(Jc-Ja)+np.outer(vc-va,ds)))
  poly=result
 return poly

def integral(poly):
 value=area=0.;der=np.zeros(9);ader=np.zeros(9)
 if len(poly)<3:return value,der,area,ader
 for a,b,c in zip([poly[0]]*(len(poly)-2),poly[1:-1],poly[2:]):
  va,Ja=a;vb,Jb=b;vc,Jc=c;e=vb-va;f=vc-va;de=Jb-Ja;df=Jc-Ja;cross=e[1]*f[2]-e[2]*f[1];sg=np.sign(cross);ar=abs(cross)/2;dar=sg*(de[1]*f[2]+e[1]*df[2]-de[2]*f[1]-e[2]*df[1])/2
  gap=(va[0]+vb[0]+vc[0])/3-54.;dg=(Ja[0]+Jb[0]+Jc[0])/3
  value+=ar*gap;der+=dar*gap+ar*dg;area+=ar;ader+=dar
 return value,der,area,ader

def planes(hull,y,n,mode):
 outer=[(a[:2],a[2]) for a in ConvexHull(np.array(hull)).equations];angle=(np.arange(n)+.5)*2*np.pi/n;norm=np.c_[np.cos(angle),np.sin(angle)];apothem=1.7*(np.cos(np.pi/n) if mode=='inscribed' else 1.);center=np.array([y,-88]);hole=[(a,-a@center-apothem) for a in norm];return outer,hole

def evaluate(x,tri,outer,hole,gradient=True):
 total=area=0.;g=np.zeros_like(x);ag=np.zeros_like(x);active=0
 for ids in tri:
  pp=x[ids];
  # Reject triangles entirely outside an outer halfspace before allocating jets.
  if any(np.min(pp[:,1:]@a+b)>1e-10 for a,b in outer):continue
  jets=[(pp[j],np.eye(9)[3*j:3*j+3]) for j in range(3)];polygon=clip(jets,outer);v,d,A,ad=integral(polygon)
  if A<=1e-14:continue
  hv,hd,ha,had=integral(clip(polygon,hole));v-=hv;d-=hd;A-=ha;ad-=had
  total+=v;area+=A
  if A>1e-12:active+=1
  np.add.at(g,ids,d.reshape(3,3));np.add.at(ag,ids,ad.reshape(3,3))
 return total,g,area,ag,active

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());cp=REPO/d['candidate_reference']['path'];cad=json.loads(cp.read_text());assert ref(cp)==d['candidate_reference'] and all(ref(REPO/q['path'])==q for q in cad['part_references'].values())
 f=np.load(REPO/d['field']['path']);X=f['points_1_mm'];u=f['displacement_mm'][f['body_offset'][1]:];tri=f['boundary_triangles_1'];tri=tri[np.all(abs(X[tri,0]-54)<1e-7,axis=1)];bolts=json.loads((REPO/d['bolt_ports']['path']).read_text());probe=ROOT/'validation/integrated/primaryP1_finiteprobe98/summary.json';exact=json.loads(probe.read_text());origin=np.array([54.,0,-88]);rng=np.random.default_rng(98);records=[];fields={};sweep=[]
 for bi,bolt in enumerate(bolts):
  stop();y=bolt['y_mm'];hull=bolt['hull_YZ_mm'];reference_area=exact['faces'][bi]['shared_area_mm2'];bounds=[]
  for n in [32,64,128,256]:
   for mode in ['inscribed','circumscribed']:
    outer,hole=planes(hull,y,n,mode);v,g,A,ag,num=evaluate(X,tri,outer,hole);bounds.append(dict(circle_sides=n,hole_polygon=mode,reference_contact_area_mm2=A,error_vs_exact_BRep=(A-reference_area)/reference_area,patch_triangles=num))
  outer,hole=planes(hull,y,256,'circumscribed');current=X+u;value,g,area,ag,num=evaluate(current,tri,outer,hole);force=bolt_load=d['bolt_N'][bi];pressure=force/reference_area;physical_g=g*pressure;dx=rng.normal(size=X.shape)*.1;dt=np.array([.03,.05,-.04]);dr=np.array([.003,-.002,.004]);ownerF=-g.sum(0);ownerM=-np.cross(current-origin,g).sum(0);analytic=float(np.sum(g*dx)+ownerF@dt+ownerM@dr)
  def scalar(h):
   R=Rotation.from_rotvec(h*dr).as_matrix();x=(current+h*dx-origin-h*dt)@R+origin;return evaluate(x,tri,outer,hole)[0]
  h=.002;central=[(scalar(h/2**j)-scalar(-h/2**j))/(2*h/2**j) for j in range(4)];r4=[(4*central[j+1]-central[j])/3 for j in range(3)];r6=[(16*r4[j+1]-r4[j])/15 for j in range(2)];error=abs(r6[-1]-analytic)
  # Exact common rigid transformation: express current points in the moving owner frame.
  R=Rotation.from_rotvec([.2,-.3,.4]).as_matrix();shift=np.array([2.,-1.,3.]);back=(current@R.T+shift-(origin@R.T+shift))@R+origin;invariance=abs(evaluate(back,tri,outer,hole)[0]-value)
  # Both lateral nut translations alter the clipped material region. No frozen patches.
  for shiftY in [0.,.05,.5,2.,8.,20.,40.,0.]:
   xx=current-[0,shiftY,0];v,gg,A,aa,cnt=evaluate(xx,tri,outer,hole);sweep.append(dict(y_mm=y,owner_translation_Y_mm=shiftY,overlap_area_mm2=A,contact_integral_mm3=v,overlap_triangles=cnt,can_reactivate=bool(A>1e-10)))
  records.append(dict(y_mm=y,source_bolt_load_N=force,source_bolt_load_scope='Conditional prior linear field, NOT a new objective equilibrium',reference_exact_shared_area_mm2=reference_area,old_reference_hull_clipped_area_mm2=bolt['mesh_clipped_area_mm2'],old_area_excess_relative=(bolt['mesh_clipped_area_mm2']-reference_area)/reference_area,circle_domain_bounds=bounds,current_projected_area_mm2=area,current_gap_integral_mm3=value,assumed_fixed_pressure_N_mm2=pressure,diagnostic_material_force_N=physical_g.sum(0).tolist(),owner_force_N=(-physical_g.sum(0)).tolist(),owner_moment_Nmm=(-np.cross(current-origin,physical_g).sum(0)).tolist(),virtual_work_error_mm2=error,analytic_directional_mm2=analytic,central_mm2=central,Richardson6_mm2=r6,finite_rigid_integral_error_mm3=invariance,normal_equilibrium_solved=False))
  fields['gradient_'+str(bi)]=g;fields['area_gradient_'+str(bi)]=ag
 np.savez_compressed(out/'footprint_fields.npz',**fields);dump(out/'moving_domain_sweep.json',sweep);checks=dict(all102_current_CAD_hashes=True,finite_boundary_virtual_work=max(q['virtual_work_error_mm2'] for q in records)<1e-8,finite_rigid_invariance=max(q['finite_rigid_integral_error_mm3'] for q in records)<1e-8,domain_256_brackets_exact=all(min(z['reference_contact_area_mm2'] for z in q['circle_domain_bounds'][-2:])<=q['reference_exact_shared_area_mm2']<=max(z['reference_contact_area_mm2'] for z in q['circle_domain_bounds'][-2:]) for q in records),domain_256_error_under_original_1percent=all(max(abs(z['error_vs_exact_BRep']) for z in q['circle_domain_bounds'][-2:])<.01 for q in records),release_and_reactivate=all(any(z['overlap_area_mm2']<1e-10 for z in sweep if z['y_mm']==q['y_mm']) and [z for z in sweep if z['y_mm']==q['y_mm']][-1]['can_reactivate'] for q in records))
 dump(out/'summary.json',dict(status='ACTUAL_P1_MOVING_FINITE_HEXNUT_WITH_CLEARANCE_DOMAIN_VARIATION_NOT_EQUILIBRIUM',task_id=TASK,candidate_reference=d['candidate_reference'],source=ref(src),exact_shared_face_source=ref(probe),producer=ref(out/'producer.py'),fields=ref(out/'footprint_fields.npz'),sweep=ref(out/'moving_domain_sweep.json'),checks={k:bool(v) for k,v in checks.items()},nuts=records,new_equilibrium_solved=False,actual_CAD_changed_this_cycle=[],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Full actual Back boundary triangles are clipped afresh in moving nut frame; all clipping intersections and projected area/gap gradients differentiated. Nut circular clearance is bounded by independent inscribed/circumscribed polygons, not filled by the outer hex hull.','Finite topology crossing is piecewise differentiable; no derivative asserted at exact clipping events. Domain release/reactivation sweep is prescribed kinematics, NOT active contact equilibrium.','Source bolt loads used only as frozen conditional multipliers; uniform pressure is an explicit contrast, not solved bearing distribution, retained preload or source allowable.','No bolt normal complementarity/friction/history/rodfeedback/globalenergy closure; original body mesh/time and22 gates remain unqualified.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},nuts=records)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
