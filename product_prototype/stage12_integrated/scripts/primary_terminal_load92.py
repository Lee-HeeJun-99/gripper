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
def main(tag,candidate,subdiv,loadtag):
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
 for f in [f for plane in [49.,50.5] for f in common_faces(part['F0_TERMINAL_FRONT'],part['F0_TERMINAL_BACK'],0,plane)]:
  ar,c,cov=surface_moment(f);interfaces.append(dict(area_mm2=float(ar),centroid_mm=c.tolist(),bounds_mm=bounds(f)))
 # Resolve the actual nonrectangular shared face with BRep-clipped cells.
 interface_cells=[]
 for f in [f for plane in [49.,50.5] for f in common_faces(part['F0_TERMINAL_FRONT'],part['F0_TERMINAL_BACK'],0,plane)]:
  bb=np.array(bounds(f));ys=np.linspace(bb[1],bb[4],n+1);zs=np.linspace(bb[2],bb[5],n+1)
  for y0,y1 in zip(ys[:-1],ys[1:]):
   for z0,z1 in zip(zs[:-1],zs[1:]):
    cell=BRepAlgoAPI_Common(f,box(float(bb[0]-.01),float(y0),float(z0),.02,float(y1-y0),float(z1-z0))).Shape();ar,c,cov=surface_moment(cell)
    if ar>1e-10:interface_cells.append(dict(area_mm2=float(ar),centroid_mm=c.tolist(),normal_on_Back=[1.,0.,0.]))
 J=[wrench(q['centroid_mm'],np.array([q['area_mm2'],0.,0.])) for q in interface_cells]
 bolts=[dict(name='F0_TERMINAL_FLUSH_BOLT_'+str(y),axis_point_mm=[49.,y,-88.],force_on_Back_per_N=[-1.,0.,0.]) for y in [-9.5,9.5]]
 for q in bolts:J.append(wrench(q['axis_point_mm'],np.array(q['force_on_Back_per_N'])))
 dump(out/'ports.json',dict(tab_cells=cells,Front_Back_compression_faces=interfaces,exact_clipped_interface_cells=interface_cells,conditional_axial_bolt_connectors=bolts,origin_mm=ORIGIN.tolist(),moment_scale_mm=10))
 C=np.array([c['pressure_wrench_per_MPa'] for c in cells]).T;front=np.array([q['owner']=='F0_TERMINAL_FRONT' for q in cells]);back=~front;J=np.array(J).T
 w=.1*9.80665/3;mu=.4;cases=[];src=ROOT/'validation/integrated'/loadtag/'cases.json';state=json.loads(src.read_text())[0];assert state['conditional_active_branch_accepted'];audit=ROOT/'validation/integrated/primaryP1_islandsaudit92d_40n64/audits.json';arow=json.loads(audit.read_text())[0];assert arow['accepted_local_branch'] and arow['source']==ref(src);from primary_tabs_independent80 import independent
 data,Pm,_=independent(np.array(state['state']),state['mesh']);theta=data[0][1][-1];from primary_module_design import Ry
 R=Ry(theta);D=Pm-[0,.020];u=D/np.linalg.norm(D);kk=.01125/np.linalg.norm(D);nr=kk*u+np.sqrt(1-kk*kk)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;dd=(Q-Pm)/np.linalg.norm(Q-Pm);N=state['normal_N'];G=w;T=state['tension_N'];object_local=R.T@np.array([N,0,-G]);cable_local=R.T@np.array([T*dd[0],0,T*dd[1]]);corner=np.array([state['corner_force_local_XZ_N'][0],0,state['corner_force_local_XZ_N'][1]]);ext_actual=wrench([28,0,-104],object_local)+wrench([43,0,-92],cable_local)-wrench([49,0,-84],corner)
 for label in ['actual_local40_guard_cable_and_PET_corner_conditional']:
  ext=ext_actual
  # Simultaneous whole split assembly and Back equilibrium, all pressure
  # cells >=0, bolt tension >=0. No arbitrary first-stage allocation frozen.
  nc=len(cells);ni=len(interface_cells);npres=nc+ni;nv=npres+2
  whole=np.column_stack([C,np.zeros((6,ni+2))]);backeq=np.column_stack([C*back[None,:],J]);eq=np.column_stack([np.vstack([whole,backeq]),np.zeros(12)])
  ub=np.zeros((npres,nv+1));ub[np.arange(npres),np.arange(npres)]=1;ub[:,-1]=-1
  objective=np.zeros(nv+1);objective[-1]=1;objective[npres:npres+2]=1e-9
  fit=linprog(objective,A_ub=ub,b_ub=np.zeros(npres),A_eq=eq,b_eq=np.r_[-ext,np.zeros(6)],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
  row=dict(label=label,N_N=N,gravity_share_N=G,tendon_N=T,external_wrench_N_10Nmm=ext.tolist(),load_state=ref(src),object_force_local_N=object_local.tolist(),cable_force_local_N=cable_local.tolist(),PET_on_Front_force_local_N=(-corner).tolist(),coupled_rigid_traction_feasible=bool(fit.success),solver_message=fit.message)
  if fit.success:
   p=fit.x[:nc];q=fit.x[nc:nv];wf=ext+C[:,front]@p[front];wb=C[:,back]@p[back];joint=J@q;whole_res=wf+wb;back_res=wb+joint;front_res=wf-joint;res=max(float(abs(x).max()) for x in [whole_res,back_res,front_res]);row.update(maximum_cell_pressure_MPa=float(fit.x[-1]),tab_pressure_MPa=p.tolist(),interface_compression_MPa=q[:ni].tolist(),bolt_axial_tension_N=q[ni:].tolist(),Front_external_plus_Rail_wrench_N_10Nmm=wf.tolist(),Back_Rail_wrench_N_10Nmm=wb.tolist(),joint_on_Back_wrench_N_10Nmm=joint.tolist(),whole_residual_N_10Nmm=whole_res.tolist(),Back_residual_N_10Nmm=back_res.tolist(),Front_residual_N_10Nmm=front_res.tolist(),max_independent_rigid_residual_N_10Nmm=res,all_rigid_equations_below_1e8=bool(res<1e-8))
  cases.append(row)
 dump(out/'summary.json',dict(status='ACTUAL_CHANGED_SPLIT_TERMINAL_FINITE_TAB_ALLOCATION_LOCAL40_NOT_CAPACITY',task_id='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92',candidate_reference=ref(cp),producer=ref(out/'producer.py'),independent_both_Rail_pose_audit=ref(audit),ports=ref(out/'ports.json'),dependencies=[ref(ROOT/'scripts/primary_anchor_contact38.py'),ref(ROOT/'scripts/primary_module_design.py'),ref(S1/'scripts/incremental_stage1.py')],subdivision=n,conditional_friction_mu=mu,conditional_gravity_share_N=w,necessary_normal_N=w/mu,tab_cells=tab_count,actual_interface_compression_area_mm2=sum(q['area_mm2'] for q in interfaces),cases=cases,accepted_actual_operating_equilibria=0,physical_self_gravity=None,preload_N=None,source_strength_minimum=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual tab and split-interface finite-area normal tractions and signed freebody equilibrium only; rigid supports/Terminal and conditional axial bolt connectors are not elasticcontact/qualified thread laws.','Gravity share is hypothetical symmetric three Finger100g balance; single module has no actual object equilibrium. Mu .4 assumed, not measured minimum. Loads are transformed from the actual new local40 state including PET corner reaction, not a complete product operating equilibrium. Rigid allocation only, actual material strengths/preload/elasticity/mesh/time remain unknown.','Front load application combines guard edge and cable/axle resultant; swivel/axle/fastener local distribution, body selfgravity and dynamic reactions remain unqualified.','Minimum maximum cell pressure is a discrete conditional allocation, not a global continuum pressure bound or actual pressure. Exact clipped interface tractions and bolt tension are simultaneous rigid allocations, not actual preload/strength.','No mesh/time/energy/forceclosure/22systemPASS; PET sliding/cartridge/3Finger/jamming interfaces unchanged.']))
 print(json.dumps(dict(cells=tab_count,interface_area=sum(q['area_mm2'] for q in interfaces),cases=[{k:v for k,v in q.items() if k in ['label','maximum_cell_pressure_MPa','bolt_axial_tension_N','coupled_rigid_traction_feasible','all_rigid_equations_below_1e8']} for q in cases])),flush=True)
 return 0 if all(q.get('all_rigid_equations_below_1e8',False) for q in cases) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
