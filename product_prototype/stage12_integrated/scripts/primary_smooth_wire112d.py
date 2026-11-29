"""Same P1 continuous floor-contact CAD from smooth free-boundary contrast.
Spatial tip matching is a documented geometric Hermite lift, NOT force closure.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from primary_drum_contact112c import Cable,CP,TASK
from primary_islands92c import stop
from incremental_stage1 import export,volume,solid_count
from build_stage1 import fuse
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.TColStd import TColStd_HArray1OfReal
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from OCP.gp import gp_Pnt,gp_Dir,gp_Vec,gp_Ax2,gp_Circ
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GCPnts import GCPnts_AbscissaPoint
from OCP.GeomAdaptor import GeomAdaptor_Curve
stop();tag,source=sys.argv[1:];out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;d=json.loads((src/'summary.json').read_text());data=np.load(src/'curve.npz');m=Cable(144,'slip',d.get('rotor_offset_rad',0.));la,lb,ta,tb=data['parameters'][4:8];fields=data['free_fields'];u=data['u'];R=m.radius;arcstart=np.array([R*np.cos(ta),0,20+R*np.sin(ta)]);arcend=np.array([R*np.cos(tb),0,20+R*np.sin(tb)]);tA=np.array([np.sin(ta),0,-np.cos(ta)]);tB=np.array([np.sin(tb),0,-np.cos(tb)]);t0=m.R@np.array([1.,0,0]);curves=[];lengths=[];shapes=[]
for label,offset,L,first,last,ti,tf in [('FREE_TAIL',0,la,m.p0[0],arcstart,t0,tA),('FREE_LEAD',4,lb,arcend,m.E,tB,m.tend)]:
 xy=fields[offset:offset+2].T;xyz=np.c_[xy[:,0],np.zeros(len(xy)),xy[:,1]]
 if offset==4:
  # Quintic endpoint y/value, tangent and zero y-curvature at circular contact.
  t=u;xyz[:,1]=m.E[1]*(10*t**3-15*t**4+6*t**5)+m.tend[1]*L*(-4*t**3+7*t**4-3*t**5)
 xyz[0]=first;xyz[-1]=last;indices=np.unique(np.r_[np.arange(0,1001,5),np.arange(1000,4001,40),4000]) if offset==4 else np.arange(0,4001,20);coords=xyz[indices];arr=TColgp_HArray1OfPnt(1,len(coords));params=TColStd_HArray1OfReal(1,len(coords))
 for i,q in enumerate(coords,1):arr.SetValue(i,gp_Pnt(*q));params.SetValue(i,float(u[indices[i-1]]*L))
 ip=GeomAPI_Interpolate(arr,params,False,1e-9);ip.Load(gp_Vec(*ti),gp_Vec(*tf),False);ip.Perform();assert ip.IsDone(), 'INTERPOLATION';print(label,'SPLINE_DONE',flush=True);curve=ip.Curve();length=GCPnts_AbscissaPoint.Length_s(GeomAdaptor_Curve(curve),1e-10);lengths.append(float(length));curves.append(xyz);spine=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(curve).Edge()).Wire();circ=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*first),gp_Dir(*ti)),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(spine);pipe.SetMode(gp_Dir(0,1,0));pipe.SetTolerance(1e-9,1e-9,1e-9);pipe.Add(circ,False,False);pipe.Build();print(label,'PIPE_BUILD',pipe.IsDone(),flush=True);assert pipe.IsDone(), 'PIPE_BUILD';assert pipe.MakeSolid(), 'PIPE_SOLID';shape=pipe.Shape();export(shape,out/label);shapes.append(shape)
arc=BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(0,0,20),gp_Dir(0,1,0),gp_Dir(np.cos(ta),0,np.sin(ta))),R,.25,ta-tb).Shape();export(arc,out/'EXACT_FLOOR_CONTACT_ARC');wire=fuse(fuse(shapes[0],arc),shapes[1]);export(wire,out/'COMPLETE_WIRE');v=volume(wire);length=sum(lengths)+R*(ta-tb);checks=dict(valid=BRepCheck_Analyzer(wire).IsValid(),one_continuous_solid=solid_count(wire)==1,wholevolume=abs(v/(np.pi*.25**2*m.L)-1)<1e-6,interpolated_length=abs(length-m.L)<1e-9,actual_spatial_force_equilibrium=False);field=dict(source_smooth_contact=ref(src/'summary.json'),whole_material_length_mm=m.L,spline_arc_length_mm=float(length),whole_route_length_error_mm=float(length-m.L),free_arc_lengths_mm=lengths,contact_arc_length_mm=float(R*(ta-tb)),actual_floor_radius_mm=10.93,centerline_radius_mm=R,planar_BVP_with_quintic_geometric_y_lift=True,unprovided_departure_point_couple=False,ports=d['ports'],spatial_force_equilibrium=False);dump(out/'finite_cable_field.json',field)
dump(out/'summary.json',dict(status='ACTUAL_P1_SMOOTH_FLOOR_CONTACT_WHOLE_WIRE_CAD_SPATIAL_EQUILIBRIUM_UNQUALIFIED',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_smooth_contact=ref(src/'summary.json'),source_carrier=ref(m.src/'carrier.json'),complete_wire=ref(out/'COMPLETE_WIRE.step'),finite_field=ref(out/'finite_cable_field.json'),rotor_angle_rad=m.eta,rotor_R=m.R.tolist(),actual_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],volume_mm3=v,expected_volume_mm3=float(np.pi*.25**2*m.L),solid_count=solid_count(wire),material_length_mm=m.L,spline_arc_length_mm=float(length),length_error_mm=float(length-m.L),checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual finite smoothtail+exact11.18mmcircularcontact+smoothfreelead at both realnipple ends. Geometry ylift matchesactualsmalltransverseposition/tangent, not3Dmechanicalsolution.','Full finishedmateriallength retained in smooth BVP; any interpolatedlength/volumeerror is measured at unchanged1e-9/1e-6, no lengthfitting or floorclearancechange.','Sameheldrod/carrier source not equilibrated under new floorcontactloads. SourcefinishedEI/metalfill/retention/strength/mesh/time/history/globalenergy/all22 remain unqualified.']));print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},volume=v,length_error_mm=float(length-m.L))),flush=True);sys.exit(0 if all(v for k,v in checks.items() if k!='actual_spatial_force_equilibrium') else 2)
