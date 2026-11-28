"""Actual finite tab normal traction and signed split-Terminal transfer requirements.
Rigid equilibrium contrast under explicitly conditional loads; no operating state,
source capacity, preload, thread/bolt law, or whole-system PASS is implied.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds
from primary_anchor_contact38 import common_faces,surface_moment
from primary_motor_bearing_wrenches import faces
from primary_module_design import route
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
ORIGIN=np.array([50.4,0.,-97.5])
def wrench(point,force):return np.r_[force,np.cross(np.array(point)-ORIGIN,force)/10.]
def main(tag,candidate,subdiv):
 n=int(subdiv);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());part={k:read(REPO/cad['part_references'][k]['path']) for k in ['F0_RAIL_L','F0_RAIL_R','F0_TERMINAL_FRONT','F0_TERMINAL_BACK']};cells=[]
 # Pressure is piecewise uniform over actual finite rectangular BRep faces.
 # All wrench columns include their finite area and true area centroid.
 def cells_on(face,normal,owner,label):
  area,c,cov=surface_moment(face);bb=np.array(bounds(face));axis=int(np.argmax(np.abs(normal)));other=[i for i in range(3) if i!=axis];assert abs(np.prod(bb[3:][other]-bb[:3][other])-area)<1e-6
  for i in range(n):
   for j in range(n):
    lo=bb[:3].copy();hi=bb[3:].copy()
    for ax,k in zip(other,[i,j]):lo[ax]=bb[ax]+(bb[ax+3]-bb[ax])*k/n;hi[ax]=bb[ax]+(bb[ax+3]-bb[ax])*(k+1)/n
    ar=float(np.prod((hi-lo)[other]));center=(hi+lo)/2;cells.append(dict(owner=owner,label=label,area_mm2=ar,centroid_mm=center.tolist(),normal_on_Terminal=normal,pressure_wrench_per_MPa=wrench(center,ar*np.array(normal)).tolist()))
 for k,y,outer,ysign in [('F0_RAIL_L',-10.5,-10.5,1),('F0_RAIL_R',7.3,10.5,-1)]:
  rail=BRepAlgoAPI_Common(part[k],box(50.2,y,-100,.4,3.2,5)).Shape()
  for owner in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']:
   for axis,plane,normal in [(0,50.3,[-1,0,0]),(0,50.5,[1,0,0]),(1,outer,[0,-ysign,0]),(2,-100,[0,0,-1]),(2,-95,[0,0,1])]:
    for f in common_faces(rail,part[owner],axis,plane):cells_on(f,normal,owner,k+'_'+str(axis)+'_'+str(plane))
 tab_count=len(cells);interfaces=[]
 # Actual Front/Back finite planar compression seats at the split plane.
 for f in common_faces(part['F0_TERMINAL_FRONT'],part['F0_TERMINAL_BACK'],0,49.):
  ar,c,cov=surface_moment(f);interfaces.append(dict(area_mm2=float(ar),centroid_mm=c.tolist(),bounds_mm=bounds(f)))
 # Interface seats may be perforated: retain their exact area/centroid as one
 # uniform traction functional rather than substituting their bounding box.
 J=[]
 for q in interfaces:J.append(wrench(q['centroid_mm'],np.array([q['area_mm2'],0.,0.])))
 bolts=[dict(name='F0_TERMINAL_FLUSH_BOLT_'+str(y),axis_point_mm=[49.,y,-88.],force_on_Back_per_N=[-1.,0.,0.]) for y in [-9.5,9.5]]
 for q in bolts:J.append(wrench(q['axis_point_mm'],np.array(q['force_on_Back_per_N'])))
 dump(out/'ports.json',dict(tab_cells=cells,Front_Back_compression_faces=interfaces,conditional_axial_bolt_connectors=bolts,origin_mm=ORIGIN.tolist(),moment_scale_mm=10))
 C=np.array([c['pressure_wrench_per_MPa'] for c in cells]).T;front=np.array([q['owner']=='F0_TERMINAL_FRONT' for q in cells]);back=~front;J=np.array(J).T
 w=.1*9.80665/3;mu=.4;P=route(0)['P'];direction=route(0)['t'];cases=[]
 # A geometry-reference pose; T and N are independent inputs, NEVER solved
 # Finger equilibrium. N=w/mu is only a friction necessary condition.
 loads=[('guard_radial_1N',1.,0.,0.),('gravity_share_only',0.,w,0.),('tendon_only_1N',0.,0.,1.)]+[('conditional_mu04_T'+str(T),w/mu,w,float(T)) for T in [0,1,2]]
 for label,N,G,T in loads:
  ext=wrench([28.,0.,-104.],np.array([N,0.,-G]))+wrench(P,T*direction)
  # Minimize maximum cell pressure, exact six wrench equilibrium; positive
  # pressure does not imply any measured limit, compliance or feasible strain.
  eq=np.column_stack([C,np.zeros(6)]);ub=np.column_stack([np.eye(len(cells)),-np.ones(len(cells))]);fit=linprog(np.r_[np.zeros(len(cells)),1.],A_ub=ub,b_ub=np.zeros(len(cells)),A_eq=eq,b_eq=-ext,bounds=(0,None),method='highs');row=dict(label=label,N_N=N,gravity_share_N=G,tendon_N=T,external_wrench_N_10Nmm=ext.tolist(),tab_traction_allocation_feasible=bool(fit.success))
  if fit.success:
   p=fit.x[:-1];wf=ext+C[:,front]@p[front];wb=C[:,back]@p[back];res=float(abs(ext+C@p).max());joint=linprog(np.r_[np.zeros(len(interfaces)),np.ones(2)],A_eq=J,b_eq=-wb,bounds=(0,None),method='highs');row.update(maximum_cell_pressure_MPa=float(fit.x[-1]),tab_pressure_MPa=p.tolist(),Front_external_plus_Rail_wrench_N_10Nmm=wf.tolist(),Back_Rail_wrench_N_10Nmm=wb.tolist(),whole_split_equilibrium_residual_N_10Nmm=res,split_joint_equilibrium_feasible=bool(joint.success))
   if joint.success:
    jr=float(abs(J@joint.x+wb).max());row.update(interface_compression_MPa=joint.x[:len(interfaces)].tolist(),bolt_axial_tension_N=joint.x[len(interfaces):].tolist(),joint_residual_N_10Nmm=jr,all_rigid_equations_below_1e8=bool(max(res,jr)<1e-8),Front_residual_after_joint_N_10Nmm=(wf-J@joint.x).tolist())
   else:row['joint_failure']=joint.message
  else:row['tab_failure']=fit.message
  cases.append(row)
 dump(out/'summary.json',dict(status='ACTUAL_FINITE_TAB_SIGNED_CONDITIONAL_LOAD_AND_SPLIT_JOINT_REFERENCE',task_id='goal_primary_capture82a_bearing_lips_and_admissible_load83',candidate_reference=ref(cp),producer=ref(out/'producer.py'),ports=ref(out/'ports.json'),dependencies=[ref(ROOT/'scripts/primary_anchor_contact38.py'),ref(ROOT/'scripts/primary_module_design.py'),ref(S1/'scripts/incremental_stage1.py')],subdivision=n,conditional_friction_mu=mu,conditional_gravity_share_N=w,necessary_normal_N=w/mu,tab_cells=tab_count,actual_interface_compression_area_mm2=sum(q['area_mm2'] for q in interfaces),cases=cases,accepted_actual_operating_equilibria=0,physical_self_gravity=None,preload_N=None,source_strength_minimum=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual tab and split-interface finite-area normal tractions and signed freebody equilibrium only; rigid supports/Terminal and conditional axial bolt connectors are not elasticcontact/qualified thread laws.','Gravity share is hypothetical symmetric three Finger100g balance; single module has no actual object equilibrium. Mu .4 assumed, not measured minimum. T independent, reference undeformed pose cannot be adopted as Finger/Root/Motor design load.','Front load application combines guard edge and cable/axle resultant; swivel/axle/fastener local distribution, body selfgravity and dynamic reactions remain unqualified.','Minimum maximum cell pressure is a discrete conditional allocation, not a global continuum pressure bound or actual pressure. Interface uniformtractions and least total bolt tension are conditional on chosen tab allocation, not actual preload/strength.','No mesh/time/energy/forceclosure/22systemPASS; PET sliding/cartridge/3Finger/jamming interfaces unchanged.']))
 print(json.dumps(dict(cells=tab_count,interface_area=sum(q['area_mm2'] for q in interfaces),cases=[{k:v for k,v in q.items() if k in ['label','maximum_cell_pressure_MPa','bolt_axial_tension_N','tab_traction_allocation_feasible','split_joint_equilibrium_feasible','all_rigid_equations_below_1e8']} for q in cases])),flush=True)
 return 0
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
