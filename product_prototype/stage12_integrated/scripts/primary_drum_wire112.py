"""Reviewable actual P1 whole wire from unilateral contact material nodes.
Interpolation gets independently measured; never substitutes for equilibrium.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from primary_drum_contact112c import CP,TASK,Cable
from primary_islands92c import stop
from primary_module_design import route
from incremental_stage1 import export,volume,solid_count
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.gp import gp_Pnt,gp_Dir,gp_Vec,gp_Ax2,gp_Circ
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GCPnts import GCPnts_AbscissaPoint
from OCP.GeomAdaptor import GeomAdaptor_Curve
stop();tag,source=sys.argv[1:];out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;d=json.loads((src/'summary.json').read_text());m=Cable(d['mesh_edges'],d['case'],d['rotor_offset_rad']);sol=np.load(src/'solution.npz');p=sol['points_mm'];arr=TColgp_HArray1OfPnt(1,len(p))
for i,q in enumerate(p,1):arr.SetValue(i,gp_Pnt(*q))
interp=GeomAPI_Interpolate(arr,False,1e-9);interp.Load(gp_Vec(*(m.R@np.array([1.,0,0]))),gp_Vec(*m.tend),True);interp.Perform();assert interp.IsDone();curve=interp.Curve();ad=GeomAdaptor_Curve(curve);length=GCPnts_AbscissaPoint.Length_s(ad,1e-10);u=np.linspace(curve.FirstParameter(),curve.LastParameter(),20001);xyz=np.array([[curve.Value(float(z)).X(),curve.Value(float(z)).Y(),curve.Value(float(z)).Z()] for z in u]);densegap=np.linalg.norm((xyz-m.C)[:,[0,2]],axis=1)-m.radius;np.savez_compressed(out/'spline_samples.npz',curve_mm=xyz,parameter=u,gap_mm=densegap)
spine=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(curve).Edge()).Wire();t0=m.R@np.array([1.,0,0]);circle=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*p[0]),gp_Dir(*t0)),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(spine);pipe.SetMode(gp_Dir(0,1,0));pipe.SetTolerance(1e-9,1e-9,1e-9);pipe.Add(circle,False,False);pipe.Build();assert pipe.IsDone() and pipe.MakeSolid();wire=pipe.Shape();export(wire,out/'COMPLETE_WIRE');v=volume(wire);checks=dict(valid=BRepCheck_Analyzer(wire).IsValid(),one_continuous_solid=solid_count(wire)==1,wholevolume=abs(v/(np.pi*.25**2*m.L)-1)<1e-6,interpolated_length=abs(length-m.L)<1e-9,spline_floor_nonpenetration=float(densegap.min())>=-1e-9)
dump(out/'finite_cable_field.json',dict(source_whole_contact_solution=ref(src/'summary.json'),rotor_angle_rad=m.eta,rotor_R=m.R.tolist(),whole_material_length_mm=m.L,spline_arc_length_mm=float(length),length_error_mm=float(length-m.L),max_sampled_floor_penetration_mm=float(max(0,-densegap.min())),whole_cable_port_wrenches=d['ports'],unprovided_departure_point_couple=False,actual_finishedrope_qualified=False))
dump(out/'summary.json',dict(status='ACTUAL_P1_WHOLE_UNILATERAL_DRUM_CABLE_CAD_INTERPOLATION_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_contact=ref(src/'summary.json'),source_carrier=ref(m.src/'carrier.json'),complete_wire=ref(out/'COMPLETE_WIRE.step'),finite_field=ref(out/'finite_cable_field.json'),rotor_angle_rad=m.eta,rotor_R=m.R.tolist(),actual_CAD=[ref(out/'COMPLETE_WIRE.step'),ref(out/'COMPLETE_WIRE.stl')],volume_mm3=v,expected_volume_mm3=float(np.pi*.25**2*m.L),solid_count=solid_count(wire),spline_arc_length_mm=float(length),material_length_mm=m.L,length_error_mm=float(length-m.L),minimum_sampled_floor_gap_mm=float(densegap.min()),checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['One continuous actual.5mm wire at both actual nipple/terminal endpoints, full old finished material length in discrete mechanics. Spline interpolation can violate both length and floor, all original thresholds unchanged and failures reported.','No wire shortened, floor enlarged or rod/contact state claimed recoupled. Rigid102part product/fixture remain sameP1.','Fixed binormal circular sweep is a visualization BRep of discrete contact solution, not a source backed7x7 finishedwire or tolerance/continuous stroke certificate.']))
print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},length_error_mm=float(length-m.L),gap_mm=float(densegap.min()),volume=v)),flush=True);sys.exit(0 if all(checks.values()) else 2)
