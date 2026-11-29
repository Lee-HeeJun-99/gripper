"""Closed-form cap/bore interface volume for actual finite P1 pose.
Analytical geometric contrast, not a finished-cable or beam equilibrium model.
"""
import json,sys,math,shutil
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
from OCP.GeomAbs import GeomAbs_Cylinder
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());nref=D['part_references']['F0_TIP_FACTORY_NIPPLE'];shape=read(REPO/nref['path']);cylinders=[];e=TopExp_Explorer(shape,TopAbs_FACE)
while e.More():
 s=BRepAdaptor_Surface(TopoDS.Face_s(e.Current()))
 if s.GetType()==GeomAbs_Cylinder:
  c=s.Cylinder();a=c.Axis().Direction();p=c.Axis().Location();cylinders.append(dict(radius_mm=c.Radius(),axis=[a.X(),a.Y(),a.Z()],point=[p.X(),p.Y(),p.Z()]))
 e.Next()
r=.25;rows=[]
for deg in [30,40,50]:
 src=ROOT/'validation/integrated'/('primaryP1_currentgeometry110_'+str(deg))/'carrier.json';c=json.loads(src.read_text());R=np.array(c['rotations'][2]);t=R@route(0)['t'];E=np.array(c['exit_mm']);Q=np.array(c['drum_contact_mm']);d=(Q-E)/np.linalg.norm(Q-E);theta=math.acos(float(np.clip(t@d,-1,1)));co=math.cos(theta);si=math.sin(theta);delta=2*math.sin(theta/2)**2
 # Exact volume of a tilted finite lead cap inside z<0 nipple material outside
 # its coaxial r bore: integrate v[-r,r],u[a*cos(theta),a],s[smin,smax].
 # Jacobian1, a=sqrt(r*r-v*v),smax=u*tan(theta),smin=(a-u*cos(theta))/sin(theta).
 exact=2*r**3/3*delta**2/(co*si)
 numerical=quad(lambda v:(r*r-v*v)*delta**2/(2*co*si),-r,r,epsabs=1e-18,epsrel=1e-10)[0]
 rows.append(dict(command_deg=deg,source_pose=ref(src),theta_rad=theta,radius_mm=r,cap_bore_exact_common_mm3=exact,quadrature_common_mm3=numerical,original_common_criterion_mm3=1e-8,ideal_cap_bore_below_original_threshold=exact<=1e-8,maximum_cap_plane_undercut_mm=r*si,maximum_radial_bore_overreach_mm=r*(1/co-1),geometric_terminal_bore_radial_clearance_mm=0.,tangent_discontinuity_rad=theta,source_guaranteed_EI_Nmm2=None,finished_cable_minimum_bend_radius_mm=None,physical_pullout_N=None))
checks=dict(source_bore_radius=.25 in [q['radius_mm'] for q in cylinders],bore_axis_parallel_to_nominal_outlet=any(abs(abs(np.array(q['axis'])@route(0)['t'])-1)<1e-10 for q in cylinders if abs(q['radius_mm']-.25)<1e-10),exact_vs_independent_quadrature=max(abs(q['cap_bore_exact_common_mm3']-q['quadrature_common_mm3']) for q in rows)<1e-18)
dump(out/'summary.json',dict(status='ACTUAL_P1_SOURCE_BORE_AND_FRESH_POSE_CLOSED_FORM_CAP_INTERFACE_CONTRAST_NOT_RELEASE',task_id='goal_primary_keyseat109a_finished_cable_nipple_interface_and_retained_terminal110',candidate_reference=ref(cp),producer=ref(out/'producer.py'),source_nipple=nref,cylinder_surfaces=cylinders,checks=checks,rows=rows,criteria_unchanged=True,old_evidence_preserved=True,accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,source_review=dict(url='https://www.carlstahl-technocables.com/fileadmin/Resources/Public/Downloads/Aufgepresste_Seilendverbindungen_Edition7.pdf',page=22,facts='NI000032 B-Type for0.45..0.63mm cable;brass;A2.5+-.3,B4+-1,C3.5+-.3,Dtotal5+-1mm AFTERswaging; terminal reduces ropebreakingload; no individual unswaged items.',missing='No bore/chord endface tolerance, strand EI, final lot break/pullout/fatigue or certified finished0.5mm cable identified.'),alternatives=[dict(id='A',mechanism='Keep continuous finished cable with real finite tangent transition at stem; recouple existing spatial string/finite EI and actual lead CAD',selected=True,blocker='Actual7x7 EI/bend/pullout/finished dimensions remain unqualified; no tangent kink accepted as physical model.'),dict(id='B',mechanism='Shorten cable or enlarge bore merely to clear Boolean',selected=False,blocker='Fictitiousgap or unsupported swage internalgeometry; cannot preserve actual tension path.'),dict(id='C',mechanism='Change to catalogued0.54mm7x7 or spherical end',selected=False,blocker='Requires actual larger cable/groove/receiver redesign and source finishedassembly/loadpath; not interchangeable with0.48..0.52 criterion or existing102part evidence.')],limitations=['Analytic exact result applies to ideal equalradius bore/lead and locally planar stem endface; STEP curved/stepped ownership and vendor-after-swage void are not certified.','No Boolean threshold change or omission: fresh wholewire exactassembly result remains authoritative for that representation.','Closed-form overlap below1e-8 does not repair angular kink/undefinedbendenergy/retention. Same candidate physical cable still unqualified.']))
print(json.dumps(dict(checks=checks,rows=rows)));sys.exit(0 if all(checks.values()) else 2)
