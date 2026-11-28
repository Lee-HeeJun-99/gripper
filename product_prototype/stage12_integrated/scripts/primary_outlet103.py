"""Independent finite outlet geometry and exact straight-wire endpoint wedge integral.
No fitted cable EI and no circular-bend equilibrium assertion.
"""
import sys,json,shutil,math
import numpy as np
from scipy.integrate import quad
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import route
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface

def wedge(a,angle):
 # z<0 is finite nipple material side; wire s>=0 extends outwards from exit.
 # Orthogonal tube coordinates x=s*sin(theta)+u*cos(theta), z=s*cos(theta)-u*sin(theta).
 # Integrate radial material outside bore r=a, under tube disk u^2+v^2<=a^2.
 th=abs(angle);st,ct=math.sin(th),math.cos(th)
 def inner(u):
  vv=math.sqrt(max(0.,1-u*u));lo=u*math.tan(th/2);hi=u*math.tan(th)
  def f(s):
   x=s*st+u*ct
   if x>=1:return 2*vv
   root=math.sqrt(max(0.,1-x*x));return 2*max(0.,(x*x-u*u)/(vv+root)) if vv+root else 0.
  points=[(1-u*ct)/st] if st and lo<(1-u*ct)/st<hi else None
  return quad(f,lo,hi,epsabs=1e-15,epsrel=1e-9,points=points,limit=200)[0]
 v,err=quad(inner,0,1,epsabs=1e-13,epsrel=1e-8,limit=200)
 return a**3*v,a**3*err

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json';D=json.loads(cp.read_text());r=D['part_references']['F0_TIP_FACTORY_NIPPLE'];assert ref(REPO/r['path'])==r;shape=read(REPO/r['path']);faces=[];it=TopExp_Explorer(shape,TopAbs_FACE);E=route(0)['P']+16*route(0)['t']
 while it.More():
  ad=BRepAdaptor_Surface(TopoDS.Face_s(it.Current()))
  if 'Cylinder' in str(ad.GetType()):
   c=ad.Cylinder();p=np.array([c.Location().X(),c.Location().Y(),c.Location().Z()]);v=np.array([c.Axis().Direction().X(),c.Axis().Direction().Y(),c.Axis().Direction().Z()]);endpoints=[p+ad.FirstVParameter()*v,p+ad.LastVParameter()*v];faces.append(dict(radius_mm=c.Radius(),axis=v.tolist(),endpoints_mm=[q.tolist() for q in endpoints],outlet_endpoint_distance_mm=min(float(np.linalg.norm(q-E)) for q in endpoints)))
  it.Next()
 bore=min(faces,key=lambda r:r['radius_mm']);src=ROOT/'validation/integrated/primaryP1_freeswivel103a/summary.json';s=json.loads(src.read_text());angle=s['wire_axis_misalignment_rad'];a=.25;vol,err=wedge(a,angle);tests=[dict(angle_rad=t,overlap_mm3=wedge(a,t)[0]) for t in [0.,angle/2,angle,angle*2]];wire=json.loads((ROOT/'validation/integrated/primaryP1_freewire103a/summary.json').read_text());occt=wire['wire_hits'];rr=42*.52/2+.52/2
 checks=dict(actual_hole_is_nominal_wire_radius=abs(bore['radius_mm']-a)<1e-12,actual_bore_ends_at_exit=bore['outlet_endpoint_distance_mm']<1e-8,positive_finite_wire_penetration=vol>0,independent_overlap_exceeds_original_1e8=vol>1e-8,zero_angle_control=wedge(a,0)[0]==0,original_complete_wire_FAIL=not wire['checks']['full_wire_clear'])
 dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_OUTLET_ENDPOINT_WEDGE_FAILURE_NOT_RELEASE',task_id=D['task_id'],candidate_reference=ref(cp),producer=ref(out/'producer.py'),nipple_source=r,source_state=ref(src),actual_cylinders=faces,exit_nominal_mm=E.tolist(),misalignment_rad=angle,exact_straight_wire_endpoint_overlap_mm3=vol,quadrature_error_mm3=err,angle_controls=tests,actual_BRep_wire_hits=occt,maximum_endpoint_inward_depth_mm=a*math.sin(angle),zero_nominal_radial_throat_clearance_mm=bore['radius_mm']-a,source_review=dict(method='Primary manufacturer pages opened this cycle via web tool. No requests/messages/purchases.',motor=dict(url='https://www.pololu.com/product/1101/specs',nominal_mass_g=9.5,nominal_no_load_rpm_6V=310,typical_speed_tolerance_fraction=.2,nominal_stall_A=1.6,stall_is_theoretical=True),hub=dict(url='https://www.pololu.com/product/1996/specs',single_hub_without_setscrew_nominal_mass_g=2.8),pulley=dict(url='https://www.carlstahl-technocables.com/gb/en/products/pulleys/',construction='6x7 WSC / 6x7 FC uncoated',recommended_groove_diameter_to_wire=42,scope='Sheave life recommendation, NOT local terminal constitutive bend law or verified minimum curvature',conditional_max_wire_mm=.52,conditional_centerline_radius_mm=rr,conditional_turn_length_mm=rr*angle,conditional_turn_offset_mm=rr*(1-math.cos(angle))),cable_effective_EI_Nmm2=None,cable_mass_per_length_kg_m=None,strand_hysteresis_J=None,delivered_diameter_mm=None,terminal_clamp_boundary_law=None),alternatives=[dict(id='A',mechanism='Existing finished nipple; solve finite strand/bend and external contact with actual clamp transition',blocker='Current source gives procurement diameter and sheave recommendation; no effective EI/hysteresis, finished clamp/strain-free geometry or linear mass bounds. Cannot fit solid-envelope EI, arbitrary arc, clip wire or enlarge finished bore.'),dict(id='B',mechanism='Add source-owned finite-radius guide outside finished outlet on same P1',blocker='Needs actual additional guide CAD, 21.84mm recommended groove diameter at .52mm, reaction/drag/sourcecapacity, fullstroke/assembly/length/mass feedback. Not adopted by a drawing or guessed contactforce.'),dict(id='C',mechanism='Rebalance swivel physical mass so force line may align bore',blocker='Current sourceconditional gravity moment is nonzero. Imposed alignment has unbalanced torque. Any actual counterbalance must be material/source-owned and validated over stroke, not tuned torque or bearingfriction.')],checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Integral is exact for equal-radius straight tube at a cylindrical finished throat/end halfspace; actual part bore/outlet identity separately checked. Finite clamp internals unknown.','Positive integral is rejection evidence. Sheave recommendation does not certify a chosen bent path; force, moment, cable length and storedenergy must be pulled back from an admissible constitutive/contact model.','All22 gates, original1percent/.1percent/history/globalenergy/sourceprotectedpeak and Stage1/final3Finger remain.']))
 print(json.dumps(dict(checks=checks,angle=angle,independent_overlap_mm3=vol,error=err,occt=occt)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
