"""Actual same-P1 wholewire CAD from the solved spatial free/contact/free field.
Refined sampling and corrected Frenet sweep; no geometric-only tip lift or shortened material cable; original checks retained.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
CP=ROOT/'cad/exports/primaryP1_guide113e/definition.json'
TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'
from primary_module_design import Ry
from primary_islands92c import stop
from incremental_stage1 import export,volume,solid_count,cyl
from build_stage1 import fuse
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.TColStd import TColStd_HArray1OfReal
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.gp import gp_Pnt,gp_Dir,gp_Vec,gp_Ax2,gp_Circ
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GCPnts import GCPnts_AbscissaPoint
from OCP.GeomAdaptor import GeomAdaptor_Curve
stop();tag,source=sys.argv[1:];out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;fieldpath=src/('finite_cable_field.json' if (src/'finite_cable_field.json').exists() else 'field.json');field=json.loads(fieldpath.read_text());solution=np.load(src/'solution.npz') if 'spatial_fields' not in field else None;y=np.array(field['spatial_fields']) if solution is None else solution['y'];u=np.array(field['u']) if solution is None else solution['u'];p=np.array(field['parameters']);field['guide_center_mm']=field.get('guide_center_mm',json.loads((ROOT/'validation/integrated/primaryP1_guidetakeup114c/finite_cable_field.json').read_text())['guide_center_mm']);field['finished_material_length_mm']=json.loads(CP.read_text())['finished_cable_length_mm'];field['actual_spatial_cable_equilibrium']=field.get('actual_spatial_cable_equilibrium',all(v for k,v in json.loads((src/'summary.json').read_text())['checks'].items() if k not in ['original_fixed_command','actual_source_EA_EI','source_rod_contact','recoupled_guide_support']));lb,ll,Ld,Li,eta=p[3],p[7],p[8],p[9],p[10];CI=np.array(field['guide_center_mm']);CD=np.array([0.,0.,20.]);Rd,Ri=11.25,11.5;drum=CD+np.c_[Rd*np.cos(y[14]),y[15],Rd*np.sin(y[14])];guide=CI+np.c_[Ri*np.cos(y[20]),y[21],Ri*np.sin(y[20])];rr=Ry(eta);A=CD+rr@np.array([-6.,0,Rd]);shapes=[cyl(.25,A,6,rr@np.array([1.,0.,0.]))];lengths=[6.];edges=[BRepBuilderAPI_MakeEdge(gp_Pnt(*A),gp_Pnt(*(CD+rr@np.array([0.,0.,Rd])))).Edge()];export(shapes[0],out/'EMBEDDED_STRAIGHT')

def tangent(a,b):return np.array([np.cos(b)*np.cos(a),np.sin(b),np.cos(b)*np.sin(a)])
def ct(j):return np.c_[np.cos(y[j+2])*np.sin(y[j]),np.sin(y[j+2]),-np.cos(y[j+2])*np.cos(y[j])]
for label,xyz,L,ti,tf in [('DRUM_CONTACT',drum,Ld,ct(14)[0],ct(14)[-1]),('FREE_BRIDGE',y[:3].T,lb,tangent(y[3,0],y[4,0]),tangent(y[3,-1],y[4,-1])),('GUIDE_CONTACT',guide,Li,ct(20)[0],ct(20)[-1]),('FREE_LEAD',y[7:10].T,ll,tangent(y[10,0],y[11,0]),tangent(y[10,-1],y[11,-1]))]:
 indices=np.unique(np.r_[np.arange(0,len(u),2),len(u)-1]);coords=xyz[indices];arr=TColgp_HArray1OfPnt(1,len(coords));params=TColStd_HArray1OfReal(1,len(coords))
 for i,q in enumerate(coords,1):arr.SetValue(i,gp_Pnt(*q));params.SetValue(i,float(u[indices[i-1]]*L))
 ip=GeomAPI_Interpolate(arr,params,False,1e-11);ip.Load(gp_Vec(*ti),gp_Vec(*tf),False);ip.Perform();assert ip.IsDone();curve=ip.Curve();edges.append(BRepBuilderAPI_MakeEdge(curve).Edge());lengths.append(float(GCPnts_AbscissaPoint.Length_s(GeomAdaptor_Curve(curve),1e-10)));spine=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(curve).Edge()).Wire();circ=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*xyz[0]),gp_Dir(*ti)),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(spine);pipe.SetMode(False);pipe.SetTolerance(1e-10,1e-10,1e-10);pipe.Add(circ,False,False);pipe.Build();assert pipe.IsDone() and pipe.MakeSolid();shape=pipe.Shape();export(shape,out/label);shapes.append(shape)
mw=BRepBuilderAPI_MakeWire()
for edge in edges:mw.Add(edge)
assert mw.IsDone();profile=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*A),gp_Dir(*(rr@np.array([1.,0.,0.])))),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(mw.Wire());pipe.SetMode(False);pipe.SetTolerance(1e-10,1e-10,1e-10);pipe.Add(profile,False,False);pipe.Build();assert pipe.IsDone() and pipe.MakeSolid();wire=pipe.Shape()
export(wire,out/'COMPLETE_WIRE');v=volume(wire);Ltotal=field['finished_material_length_mm'];length=sum(lengths);checks=dict(valid=BRepCheck_Analyzer(wire).IsValid(),one_continuous_solid=solid_count(wire)==1,wholevolume=abs(v/(np.pi*.25**2*Ltotal)-1)<1e-6,interpolated_length=abs(length-Ltotal)<1e-9,source_spatial_cable_equilibrium=field['actual_spatial_cable_equilibrium']);dump(out/'finite_cable_field.json',dict(source_actual_spatial_contact=ref(fieldpath),source_current_coupled_case=ref(src/'summary.json'),whole_material_length_mm=Ltotal,spline_arc_length_mm=length,whole_route_length_error_mm=length-Ltotal,component_lengths_mm=lengths,actual_floor_radii_mm=[11.,11.25],centerline_radii_mm=[Rd,Ri],spatial_equilibrium_solved_not_geometric_ylift=True,whole_product_release=False))
dump(out/'summary.json',dict(status='ACTUAL_P1_TWO_CYLINDER_FINITE_BENDING_EMBEDDED_OUTLET_WIRE_CAD_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_carrier=ref(src/'carrier.json') if (src/'carrier.json').exists() else ref(ROOT/'validation/integrated/primaryP1_guidetakeup114c/carrier.json'),source_spatial_field=ref(fieldpath),complete_wire=ref(out/'COMPLETE_WIRE.step'),finite_field=ref(out/'finite_cable_field.json'),rotor_angle_rad=float(eta),rotor_R=rr.tolist(),actual_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],volume_mm3=v,expected_volume_mm3=float(np.pi*.25**2*Ltotal),solid_count=solid_count(wire),material_length_mm=Ltotal,spline_arc_length_mm=length,length_error_mm=length-Ltotal,checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Fullactual3Dfree/contact/freeBVP field at actualnipple/terminal locations/tangents. No quintic geometric-only tipylift; samefinishedmateriallength in mechanics. InterpolatedCAD originallength/volume tests measured independently, no fitting or override.','ConditionalisotropicEI/inextensible/zerotwist rope, finitegroove/nippleretention/mesh/time/globalenergy/sourceallowables/full3DFrame/Stage1/final3Finger unqualified.','CADonly, finitehardware/contactassembly and all22systemrelease are separate; a validonecontinuoussolid or sourceBVP convergence is not systemPASS.']));print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},length_error_mm=length-Ltotal,volume_mm3=v)),flush=True);sys.exit(0 if all(checks.values()) else 2)
