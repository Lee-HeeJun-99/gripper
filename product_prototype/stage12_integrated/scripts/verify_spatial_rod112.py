"""Independent nested-clearance circular-arc virtual work and actual rounded product loaded BRep audit."""
import sys,json,shutil,itertools
import primary_gravity_pullback101 as gravity
from baseline_registry import ROOT as _ROOT
gravity.SOURCE=_ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json';gravity.NODES=None
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_tabs_independent80 import independent,sectors
from verify_slidephysics91 import independent_interface
from primary_islands92c import m,t,point,edge,interface,captured_interface,stop
from primary_module_design import tr,Ry,route
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds,overlap,common,export
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.gp import gp_Pnt,gp_Vec

MODEL=None
CARRIER=None
FIELD=None
BASE_R=None
DELTA_FORCE=None
def carrier_potential(v,n,row):
 # A virtual-work functional at THIS measured field, not global storedenergy.
 dd,P,_=independent(v,n);a=dd[0][1][-1];pose=np.array([P[0]*1000,0.,P[1]*1000,a]);geom=MODEL.geometry(np.array(CARRIER['unknowns']),pose=pose);E=geom[4];R=geom[3][2];A=R@BASE_R.T;dtheta=np.array([A[2,1]-A[1,2],A[0,2]-A[2,0],A[1,0]-A[0,1]])/2
 return (MODEL.potential(np.array(CARRIER['unknowns']),pose=pose)-DELTA_FORCE@E-np.array(FIELD['moment_on_terminal_Nmm'])@dtheta)*.001

def main(tag,source):
 global MODEL,CARRIER,FIELD,BASE_R,DELTA_FORCE
 from primary_carrier_potential110 import Model
 MODEL=Model(source);CARRIER=json.loads((ROOT/'validation/integrated'/source/'carrier.json').read_text())
 FIELD=json.loads((ROOT/'validation/integrated'/source/'finite_cable_field.json').read_text());BASE_R=np.array(CARRIER['rotations'][2]);E0=np.array(FIELD['E_mm']);Q0=MODEL.geometry(np.array(CARRIER['unknowns']))[5];DELTA_FORCE=np.array(FIELD['force_on_terminal_N'])-MODEL.T*(Q0-E0)/np.linalg.norm(Q0-E0)
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in D['part_references'].values());src=ROOT/'validation/integrated'/source/'cases.json';row=json.loads(src.read_text())[0];gravity.BINS=row['gravity_bins'];gravity.FACTOR=row['gravity_factor'];MODEL.T=row['tension_N'];n=row['mesh'];shaftshift=np.array(row['shaft_local_shift_XZ_m']);v=np.array(row['state']);s=row['corner_station_m'];data,P,_=independent(v,n);aa=data[0][1][-1];RR=np.array([[np.cos(aa),np.sin(aa)],[-np.sin(aa),np.cos(aa)]]);P=P+RR@shaftshift;guardoff=np.array(row['guard_offset_XZ_m'])
 def primitive(x,ss=s):
  dd,pp,_=independent(x,n);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);end=dd[0][0][-1];B=end+R@guardoff;nodes,angles,e,_=dd[1];h=m.LP/n;i=min(int(float(np.real(ss))/h),n-1);f=(ss-i*h)/h;aa=angles[i];bb=aa+f*(angles[i+1]-aa);mid=(aa+bb)/2;d=bb-aa;ps=nodes[i]-h*f*(1+e[i])*np.sinc(d/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+.00015*np.array([-np.cos(bb),np.sin(bb)]);c=R.T@(ps-end)+[.0504,-.095];return B,c,pp+R@shaftshift
 gravity_gradient=np.zeros(4*n);grad=np.zeros(4*n);JB=np.zeros((2,4*n));JC=JB.copy();JP=JB.copy();J1=np.zeros(4*n);J2=J1.copy();sp=row['secondary_contact_station_m'];sr=row['secondary_rail_station_m'];sp2=row['additional_contact_station_m'];sp3=row['third_contact_station_m'];sr3=row['third_rail_station_m'];J3=np.zeros(4*n)
 for j in range(4*n):
  stop();q=v.astype(complex);q[j]+=1e-25j;gravity_gradient[j]=(gravity.independent_potential(q,n)+carrier_potential(q,n,row)).imag/1e-25;dd,_,_=independent(q,n);grad[j]=sum(d[3] for d in dd).imag/1e-25;b,c,pp=primitive(q);JB[:,j]=b.imag/1e-25;JC[:,j]=c.imag/1e-25;JP[:,j]=pp.imag/1e-25;J1[j]=independent_interface(q,n,sp,sr).imag/1e-25;J2[j]=independent_interface(q,n,sp2,m.L).imag/1e-25;J3[j]=independent_interface(q,n,sp3,sr3).imag/1e-25
 b,c,_=primitive(v);F=np.array(row['corner_force_local_XZ_N']);rad=c-[.0485,-.0845];nhat=rad/np.linalg.norm(rad);ds=primitive(v,s+1e-25j)[1].imag/1e-25;EP=P+(Ry(row['swivel_angle_rad'])@route(0)['t'])[[0,2]]*.016;D0=EP-[0,.020];u=D0/np.linalg.norm(D0);k=.01125/np.linalg.norm(D0);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;direction=(Q-EP)/np.linalg.norm(Q-EP);w=.1*9.80665/3;f=grad+gravity_gradient+w*JB[1]-JB[0]*row['normal_N']-JC.T@F-J1*row['secondary_contact_normal_N']-J2*row['additional_contact_normal_N']-J3*row['third_contact_normal_N'];scale=np.r_[np.full(n,m.L),np.full(n,m.L*1e-4),np.full(n,m.LP),np.full(n,m.LP*1e-4)];force=float(np.linalg.norm(f/scale));ca,jc,dsa=point(v,n,s);ba,jb=edge(v,n,guardoff);j1=interface(v,n,sp)[1];j2=captured_interface(v,n,sp2)[1];j3=interface(v,n,sp3)[1];jacerr=max(float(abs(JC-jc).max()),float(abs(JB-jb).max()),float(abs(J1-j1).max()),float(abs(J2-j2).max()),float(abs(J3-j3).max()));energy=float(sum(q[3] for q in data));normalerr=float(np.linalg.norm(F-nhat*np.linalg.norm(F)));angle=float(np.arctan2(rad[1],rad[0]));cgap=abs(np.linalg.norm(rad)-.0005)

 checks=dict(all_source_checks=all(row['checks'].values()),independent_force=force<1e-8,independent_primitive_Jacobians=jacerr<1e-9,independent_energy=abs(energy-row['stored_energy_J'])<1e-13,real_cylinder_gap=cgap<1e-12,real_cylinder_normal=normalerr<1e-8,material_virtual_work=abs(ds@F)<1e-8,negative_control_drop_contact=float(np.linalg.norm((f+JC.T@F)/scale))>1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_CURRENT_WHOLE_SPATIAL_CONTACT_COUPLED_ROD_INDEPENDENT_VIRTUAL_WORK_NOT_FULL_RELEASE',task_id='goal_primary_locknut110a_finite_bending_drum_departure_and_same_specimen_operating_load112',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),source=ref(src),carrier_source=ref(ROOT/'validation/integrated'/source/'carrier.json'),checks={k:bool(v) for k,v in checks.items()},independent_force_N=force,primitive_Jacobian_error_m=jacerr,energy_error_J=abs(energy-row['stored_energy_J']),circle_gap_m=float(cgap),normal_error_N=normalerr,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Cablework is a local virtual-workfunctional using actual solved finitecable force/moment and rigid rotation differential. NOT total storedenergy.','No unprovideddeparturecouple in currentwholecontactBVP. Actualspatialwholecable equations solved; sourceEA/retention and full3Drod/Frame remain unqualified, so allsourcechecks is FALSE; not fullphysicalproductequilibrium.','Independent complex arc reconstruction and fullenergy/force pullback for planar rod. Carrier potential implementation shared, checked separately by real derivatives and direct6wrench.','Planar rod, idealRoot, rigidTerminal, massivewholecable under explicitplanarprojection, conditional densities/EI. No fullspatialFrame feedback, globalenergy/history/time/mesh/sourceallowables or systemPASS.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},force_N=force,jacerr=jacerr)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
