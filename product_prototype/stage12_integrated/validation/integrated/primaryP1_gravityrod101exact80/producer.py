"""Actual CAD nested radial-clearance seating added to existing P1 rod/cable equations.
Rigid Terminal contrast on actual continuous PETbar. Correct Guard tangent and third materialcontact island required by measured17nm gap failure. Old sharp Terminal FEM is deliberately not reused.
"""
import sys,json,shutil,time,os
import primary_gravity_pullback101 as gravity
gravity.BINS=os.environ.get("REGRIP_GRAVITY_BINS","40");gravity.FACTOR=float(os.environ.get("REGRIP_GRAVITY_FACTOR","1"))
import numpy as np
from scipy.optimize import root
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import m,t,point,edge,interface,captured_interface,stop
from primary_module_design import route
TASK='goal_primary_relief97a_density_owned_loaded_host_and_carrier_equilibrium101'
CP=ROOT/'cad/exports/primaryP1_relief97a/definition.json'
# Actual current CAD axle radius1mm inside Front bore radius1.1mm.
# Two local shaft translation unknowns; no fictitious zero-clearance tie.
SHIFT=np.zeros(2);CLEARANCE=.00013
_original_terminal=t.terminal
_original_state=m.state

def cable(P):
 C=np.array([0.,.020]);u=(P-C)/np.linalg.norm(P-C);k=.01125/np.linalg.norm(P-C);normal=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=C+.01125*normal;tt=(Q-P)/np.linalg.norm(Q-P);free=.01125*(np.pi/2-np.arctan2(normal[1],normal[0]))+np.linalg.norm(P-Q)-.016
 return tt,free

def shifted_terminal(v,n):
 q=list(_original_terminal(v,n));R=q[2];dR=q[3];q[5]=q[5]+R@SHIFT;q[6]=q[6].copy();q[6][:,n-1]+=dR@SHIFT;q[9]=cable(q[5])[0];return tuple(q)

def shifted_state(v,n):
 q=list(_original_state(v,n));q[7]=q[7]+q[6]@SHIFT;q[9],q[10]=cable(q[7]);return tuple(q)
t.terminal=shifted_terminal;m.state=shifted_state
CENTER=np.array([.0485,-.0845]);RAD=.0005;GUARD=np.array([-.0224,-.0085])
def guard(v,n):
 q=t.terminal(v,n);off=np.array([-.0219,-.0085])-.0005*(q[2].T@np.array([1.,0.]));B,J=edge(v,n,off);return B,J,off

def evaluate(z,n):
 v=z[:4*n];N,T,fx,fz=z[4*n:4*n+4];s=z[4*n+4]*m.LP;lc,sc,lc2,sc2=z[4*n+5:4*n+9].copy();sc*=m.LP;sc2*=m.LP;c,Jc,ds=point(v,n,s);B,JB,_=guard(v,n);q=t.terminal(v,n);gc,J1,ds1,sr=interface(v,n,sc);gc2,J2,ds2,sr2=captured_interface(v,n,sc2);grad=t.gradient(v,n,0,m.E_RAIL,m.E_PET,m.width)+gravity.analytic(v,n,t)[0]+(.1*9.80665/3)*JB[1];gc3,J3,ds3,sr3=interface(v,n,z[4*n+10]*m.LP);res=grad-JB[0]*N-q[9]@q[6]*T-Jc.T@np.array([fx,fz])-J1*lc-J2*lc2-J3*z[4*n+9]
 return res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,Jc,J1,J2,gc3,ds3,sr3

def main(tag,deg='40',seedtag='primaryP1_reliefrod97_40',mesh=None,third='ACTIVE'):
 global SHIFT
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());assert all(ref(REPO/q['path'])==q for q in D['part_references'].values());src=ROOT/'validation/integrated'/seedtag/'cases.json';old=json.loads(src.read_text())[0];n=old['mesh'];v=np.array(old['state']);deg=float(deg)
 if mesh is not None and int(mesh)!=n:
  newn=int(mesh);blocks=v.reshape(4,n);ox=np.linspace(0,1,n+1);nx=np.linspace(0,1,newn+1);v=np.concatenate([np.interp(nx[1:],ox,np.r_[0.,blocks[i]]) if i%2==0 else np.interp((nx[:-1]+nx[1:])/2,(ox[:-1]+ox[1:])/2,blocks[i]) for i in range(4)]);n=newn
 z=np.r_[v,old['normal_N'],old['tension_N'],old['corner_force_local_XZ_N'],old['corner_station_m']/m.LP,old['secondary_contact_normal_N'],old['secondary_contact_station_m']/m.LP,old['additional_contact_normal_N'],old['additional_contact_station_m']/m.LP,old.get('third_contact_normal_N',.01),old.get('third_contact_station_m',.08121)/m.LP];z=np.r_[z,0.,0.];
 if third=='RELEASE':z[4*n+9]=0.
 fixed_third_station=float(z[4*n+10]);SHIFT=np.zeros(2);target=m.state(np.zeros(4*n),n)[-1]-(route(0)['free']-route(deg)['free'])*.001;scale=np.r_[np.full(n,m.L),np.full(n,m.ES*m.L),np.full(n,m.LP),np.full(n,m.ES*m.LP)]
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(CP),seed=ref(src),command_deg=deg,mesh=n,radius_m=RAD,PET_axis_center_XZ_m=CENTER.tolist(),guard_axis_offset_m=[-.0219,-.0085],guard_contact_rule='Actual world-X support tangent of R.5 cylinder, moving local normal. Force pullback holds material contact parameter fixed; derivative of closest-position alone is invalid for tangent gravity.',criteria=dict(force_N=1e-8,gap_m=-1e-9,cable_m=1e-9,contact_position_m=1e-12,mesh=.01,time=.001),dependencies=[ref(ROOT/'scripts'/k) for k in ['primary_islands92c.py','primary_motion90.py','primary_material_projection81b.py','primary_tabs_tangent80.py','primary_tabs_rod80.py','primary_module_design.py']],scope='Actual rounded geometry in existing nonlinear arc rod and three material-owned Rail contact islands. PET c=C+R*f/|f| and ds.f=0. Guard at actual rotated circle support tangent; fixed-material virtual-work pullback for normal and prescribed tangential weight. Rigid Terminal, no historical sharp FEM/pressure/elastic feedback. Conditional100g3way, typicalmaterials, idealRoot, no installedfriction/physicalselfgravity.'))
 def eq(z):
  global SHIFT
  stop();SHIFT=z[-2:]*CLEARANCE;res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,_,_,_,_,gc3,ds3,sr3=evaluate(z,n);F=z[4*n+2:4*n+4];return np.r_[res/1e-4,(B[0]-.028)/m.GS,(m.state(z[:4*n],n)[-1]-target)/m.GS,(c-CENTER-RAD*F/np.linalg.norm(F))/m.GS,ds@F,gc/m.GS,ds1,gc2/m.GS,ds2,(gc3/m.GS if third=='ACTIVE' else z[4*n+9]),(ds3 if third=='ACTIVE' else z[4*n+10]-fixed_third_station),z[-2:]-(q[2].T@q[9])]
 if third=='RELEASE':
  # Eliminate the inactive multiplier exactly; do not compare floating root noise to a negative reaction tolerance.
  idx=4*n+9
  sol=root(lambda y:np.delete(eq(np.insert(y,idx,0.)),idx),np.delete(z,idx),tol=1e-10,options={'maxfev':1800});sol.x=np.insert(sol.x,idx,0.)
 else:sol=root(eq,z,tol=1e-10,options={'maxfev':1800})
 z=sol.x;SHIFT=z[-2:]*CLEARANCE;v=z[:4*n];res,c,ds,B,gc,ds1,sr,gc2,ds2,sr2,q,JB,JC,J1,J2,gc3,ds3,sr3=evaluate(z,n);F=z[4*n+2:4*n+4];force=float(np.linalg.norm(res/scale));contacterr=float(abs(c-CENTER-RAD*F/np.linalg.norm(F)).max());w=.1*9.80665/3
 m.EXTRA_POINTS=sorted(set(m.feature_stations(v,n)+[m.LP,z[4*n+4]*m.LP,z[4*n+6]*m.LP,z[4*n+8]*m.LP,z[4*n+10]*m.LP]));t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None,100);interfaceg=np.array([x for x,l in zip(g,labels) if l[0]=='interface'])
 checks=dict(actual_shaft_seating=abs(np.linalg.norm(SHIFT)-CLEARANCE)<1e-12,shaft_force_alignment=abs(z[-2:]-(q[2].T@q[9])).max()<1e-8,solver=bool(sol.success),force=force<1e-8,object=abs(B[0]-.028)<1e-9,cable=abs(m.state(v,n)[-1]-target)<1e-9,actual_cylinder_contact=contacterr<1e-12,actual_quarter_arc=np.all(c-CENTER>=0),nonnegative=min(z[4*n],z[4*n+1],z[4*n+2],z[4*n+3],z[4*n+5],z[4*n+7],z[4*n+9])>=0,material_stationarity=max(abs(ds@F),abs(ds1),abs(ds2),abs(ds3) if third=='ACTIVE' else 0.)<1e-8,contact_island_gaps=max(abs(gc),abs(gc2),abs(gc3) if third=='ACTIVE' else 0.)<1e-9,all_dense_Rail_interface=interfaceg.min()>=-1e-9,domains=0<z[4*n+4]*m.LP<m.LP and 0<sr<m.L and m.L<=sr2<=.093 and 0<sr3<m.L,assumed_friction_share=w<=.4*z[4*n],branch=max(abs(v[:n]))<1.399 and max(abs(v[2*n:3*n]))<1.399)
 gravity_grad,gravity_U,gravity_positions=gravity.analytic(v,n,t)
 dump(out/'gravity_positions.json',dict(nodes=gravity_positions,potential_J=gravity_U,scope='Partial material-owned gravity only; nested carrier/swivel/cable not included.'))
 row=dict(old);row.update(gravity_factor=gravity.FACTOR,gravity_bins=gravity.BINS,gravity_potential_J=gravity_U,gravity_source=ref(gravity.SOURCE),third_contact_active=(third=='ACTIVE'),third_release_equation='zero multiplier and fixed unused probe station; all physical dense Rail gaps retained' if third=='RELEASE' else None,legacy_port_shift_alias_is_swivel_not_axle=True, shaft_local_shift_XZ_m=SHIFT.tolist(), actual_axle_shift_XZ_m=(SHIFT*(.1/.13)).tolist(), actual_sleeve_shift_XZ_m=(SHIFT*(.11/.13)).tolist(), actual_swivel_shift_XZ_m=SHIFT.tolist(),actual_shaft_radius_mm=1.,actual_bore_radius_mm=1.1,mesh=n,command_deg=deg,state=v.tolist(),normal_N=float(z[4*n]),tension_N=float(z[4*n+1]),corner_force_local_XZ_N=F.tolist(),corner_station_m=float(z[4*n+4]*m.LP),secondary_contact_normal_N=float(z[4*n+5]),secondary_contact_station_m=float(z[4*n+6]*m.LP),secondary_rail_station_m=sr,additional_contact_normal_N=float(z[4*n+7]),additional_contact_station_m=float(z[4*n+8]*m.LP),additional_rail_station_m=sr2,third_contact_normal_N=float(z[4*n+9]),third_contact_station_m=float(z[4*n+10]*m.LP),third_rail_station_m=sr3,port_shift_XZ_m=np.zeros((3,2)).tolist(),extra_contact_stations_m=m.EXTRA_POINTS,corner_local_XZ_m=c.tolist(),guard_offset_XZ_m=guard(v,n)[2].tolist(),stored_energy_J=float(m.energy(v,n,0)[0]),force_N=force,checks={k:bool(x) for k,x in checks.items()},conditional_active_branch_accepted=False,conditional_rigid_rounded_equations_pass=bool(all(checks.values())))
 dump(out/'cases.json',[row]);np.savez_compressed(out/'state.npz',unknowns=z,rod_state=v)
 dump(out/'summary.json',dict(status='ACTUAL_P1_PARTIAL_MATERIAL_SELFWEIGHT_REEQUILIBRIUM_NOT_RELEASE',gravity_factor=gravity.FACTOR,gravity_bins=gravity.BINS,gravity_positions=ref(out/'gravity_positions.json'),gravity_source=ref(gravity.SOURCE),gravity_producer=ref(ROOT/'scripts/primary_gravity_pullback101.py'),actual_swivel_shift_XZ_mm=(SHIFT*1000).tolist(),actual_axle_shift_XZ_mm=(SHIFT*1000*.1/.13).tolist(),actual_sleeve_shift_XZ_mm=(SHIFT*1000*.11/.13).tolist(),actual_shaft_radius_mm=1.,actual_bore_radius_mm=1.1,seating_rule='Three rigid coaxial bodies: Front1.1/shaft1, sleeve1.01/shaft1, swivel1.52/sleeve1.5. Local translation unknown aligns with actual cableforce and touches bore; ideal rigidthinshaft/no axialroll contrast, NOT elasticbearingpressure solution.',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),cases=ref(out/'cases.json'),state=ref(out/'state.npz'),checks=row['checks'],normal_N=row['normal_N'],tendon_N=row['tension_N'],stored_energy_J=row['stored_energy_J'],force_N=force,contact_error_m=contacterr,contact_local_XZ_mm=(c*1000).tolist(),contact_force_XZ_N=F.tolist(),contact_angle_rad=float(np.arctan2(F[1],F[0])),legacy_sharp_dense_minimum_m=float(g.min()),legacy_sharp_worst_witness=labels[int(g.argmin())],actual_dense_Rail_gap_m=float(interfaceg.min()),legacy_sharp_constraints_are_geometry_contrast_only=True,root_nfev=int(sol.nfev),root_message=str(sol.message),physical_fixed_DOF=0,actual_CAD_changed=[],historical_changed_CAD=D['changed_CAD_files'],newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Actual nested 100+10+20micrometre clearances now seat under cable load; nominal zero-clearance owner97c bore primitive is excluded as actual hardwarecontact evidence. No elasticshaft/tilt/finiteYpatch/friction proof.', 'Actual R.5quartercircle loadnormal and material station updated. Full taperedPET/transverse pressure/elasticFrame contact not solved. Finite Y ends remain.','All original unchanged physical gap/force/mesh/time criteria apply; old sharp-wall SDF reported as contrast, cannot qualify or reject changed curved geometry alone. Independent actual BRep/arc audit required.','Old sharpFront elastic condensedoperator deliberately NOT reused for newCAD. Partial selfweight of actual skin/rails/FramefixedTerminal only; free carrier/swivel/cable mass feedback omitted. Densities are sensitivities. No Terminalelasticfeedback/globalenergy/physicalmass/strength/fullstroke/Stage1/3Finger qualification.']))
 print(json.dumps(dict(checks=row['checks'],normal_N=row['normal_N'],tendon_N=row['tension_N'],force_N=force,contact_mm=(c*1000).tolist(),legacy_gap=float(g.min()))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
