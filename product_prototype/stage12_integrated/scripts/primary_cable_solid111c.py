"""Finite P1 loaded cable representation from the actual massive BVP field.
No cutting/shortening gap: exact endpoint tangent constraints, full route length.
"""
import json,math
import numpy as np
from baseline_registry import ROOT,ref,dump
from primary_module_design import Ry,tr,route
from primary_islands92c import stop
from primary_finite_cable111b import solve
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from OCP.gp import gp_Pnt,gp_Vec,gp_Ax2,gp_Dir,gp_Circ
from incremental_stage1 import cyl,export,volume,solid_count
from build_stage1 import fuse

def build(E,Q,rot,T,out,label):
 stop();g=route(0);t0=rot@g['t'];rad=Q-[0,0,20];d=(Q-E)/np.linalg.norm(Q-E);t1=np.cross([0,1,0],rad);t1/=np.linalg.norm(t1)
 if t1@d<0:t1=-t1
 src=ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json';mass=next(x for x in json.loads(src.read_text())['parts'] if x['part_ID']=='F0_TENDON_WIRE')['conditional_mass_kg'];mu=mass/(g['free']+6);EI=49*193000*np.pi*(.5/9)**4/64 if label=='slip' else 193000*np.pi*.5**4/64
 r=solve(E,Q,t0,t1,T,EI,mu);xyz=np.array(r.pop('curve_mm'));r.pop('tangents');np.savez_compressed(out/'finite_curve.npz',curve_mm=xyz)
 # End tangent loading prevents replacing physical continuity by an angled cap.
 coords=xyz[::20];arr=TColgp_HArray1OfPnt(1,len(coords))
 for i,q in enumerate(coords,1):arr.SetValue(i,gp_Pnt(*q))
 interp=GeomAPI_Interpolate(arr,False,1e-9);interp.Load(gp_Vec(*t0),gp_Vec(*t1),True);interp.Perform();assert interp.IsDone();print('SPLINE_DONE',flush=True);curve=interp.Curve();spine=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(curve).Edge()).Wire();circle=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*E),gp_Dir(*t0)),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(spine);pipe.SetMode(gp_Dir(0,1,0));pipe.SetTolerance(1e-9,1e-9,1e-9);pipe.Add(circle,False,False);print('SWEEP_BUILD',flush=True);pipe.Build();assert pipe.IsDone();assert pipe.MakeSolid();lead=pipe.Shape();print('SWEEP_DONE',flush=True);export(lead,out/'FINITE_FREE_CABLE');print('LEAD_EXPORTED',flush=True)
 C=np.array([0.,0.,20.]);phi=math.atan2(rad[2],rad[0]);free=11.25*(np.pi/2-phi)+r['length_mm'];eta=(free-g['free'])/11.25;start=np.pi/2-eta;ax=gp_Ax2(gp_Pnt(*C),gp_Dir(0,1,0),gp_Dir(math.cos(start),0,math.sin(start)));arc=BRepPrimAPI_MakeTorus(ax,11.25,.25,start-phi).Shape();rr=Ry(eta);tail=tr(cyl(.25,(-6,0,31.25),6,(1,0,0)),rr,C-rr@C);print('FUSE_START',flush=True);wire=fuse(fuse(arc,lead),tail);print('FUSE_DONE',flush=True)
 r.update(case=label,finite_curve=ref(out/'finite_curve.npz'),finite_free_cable=ref(out/'FINITE_FREE_CABLE.step'),whole_route_length_mm=r['length_mm']+11.25*(start-phi)+6,original_whole_route_length_mm=g['free']+6,whole_route_length_error_mm=r['length_mm']+11.25*(start-phi)-g['free'],wire_solid_count=solid_count(wire),lead_volume_mm3=volume(lead),lead_expected_volume_mm3=np.pi*.25**2*r['length_mm'],world_gravity_included=True,arc_floor_radius_is_archived_convention_mm=11.25,source_finished_EI=None,source_minimum_bend_radius_mm=None,old_string_force_change_N=(np.array(r['force_on_terminal_N'])-T*d).tolist(),missing_terminal_couple_Nmm=r['moment_on_terminal_Nmm'],unprovided_wrap_couple_Nmm=float(EI*np.linalg.norm(np.array(r['endpoint_curvatures'][1])+rad/np.linalg.norm(rad)**2)),product_equilibrium=False)
 dump(out/'finite_cable_field.json',r)
 return wire,rr,eta
