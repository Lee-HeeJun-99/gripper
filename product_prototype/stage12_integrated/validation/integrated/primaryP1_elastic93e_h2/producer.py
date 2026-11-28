"""Actual whole P1 Front under local40 physical-port traction allocation.
Historical rigid allocation is a conditional Neumann load, NEVER contact capacity.
Finite guard/PET edge load; compressive actual axle/conical head seat allocation;
exact clipped flat tab/interface tractions. No physical fixed nodes.
"""
import sys,json,shutil,time
import numpy as np
from scipy import sparse
from scipy.linalg import qr
from scipy.optimize import linprog
from scipy.sparse.linalg import splu
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import lame_parameters,linear_elasticity
from primary_shoulder_elastic73b import clip,skew
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_gusset92a_compliant_terminal_contact_and_joint93'
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag,mesh_source):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());step=REPO/cad['part_references']['F0_TERMINAL_FRONT']['path'];ms=ROOT/'validation/integrated'/mesh_source/'summary.json';md=json.loads(ms.read_text());assert md['STEP']==ref(step);mf=REPO/md['field']['path'];dat=np.load(mf);p=dat['points_mm'];t=dat['tetra'];tri=dat['boundary_triangles'];N=3*len(p);origin=np.array([50.4,0.,-97.5]);lp=ROOT/'validation/integrated/primaryP1_terminalload92_40n64';rs=lp/'summary.json';portfile=lp/'ports.json';rd=json.loads(rs.read_text());ports=json.loads(portfile.read_text());case=rd['cases'][0];assert rd['candidate_reference']==ref(cp) and case['all_rigid_equations_below_1e8'];loads={};inventory=[]
 def wrench(f):return np.r_[f.sum(0),np.cross(p-origin,f).sum(0)]
 def flat(name,axis,x,bounds,force_density):
  f=np.zeros_like(p);area=0.;other=[j for j in range(3) if j!=axis]
  for nd in tri[np.all(abs(p[tri,axis]-x)<1e-7,axis=1)]:
   poly=list(np.eye(3))
   for j,lo,hi in zip(other,bounds[0],bounds[1]):
    for lim,sg in [(lo,1),(hi,-1)]:
     poly=clip(poly,p[nd],j,lim,sg)
     if not poly:break
    if not poly:break
   if len(poly)<3:continue
   for a,b in zip(poly[1:-1],poly[2:]):
    weights=np.array([poly[0],a,b]);xyz=weights@p[nd];ar=np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))/2
    np.add.at(f,nd,ar*weights.mean(0)[:,None]*force_density);area+=ar
  assert area>1e-10,(name,axis,x,bounds);return f,area
 def edge(name,x,z,yrange,target,expected_length=None):
  f=np.zeros_like(p);es=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0);es=es[np.all(abs(p[es,0]-x)<1e-7,axis=1)&np.all(abs(p[es,2]-z)<1e-7,axis=1)];length=0.
  for a,b in es:
   if p[a,1]>p[b,1]:a,b=b,a
   lo=max(p[a,1],yrange[0]);hi=min(p[b,1],yrange[1]);den=p[b,1]-p[a,1]
   if hi<=lo or den<1e-12:continue
   s=((lo+hi)/2-p[a,1])/den;length+=hi-lo;f[a]+=(hi-lo)*(1-s)*target;f[b]+=(hi-lo)*s*target
  assert abs(length-(yrange[1]-yrange[0] if expected_length is None else expected_length))<1e-6,(name,length);f/=length;inventory.append(dict(name=name,kind='actual_edge_line_uniform',length_mm=length,target_force_N=target.tolist(),six_wrench_N_Nmm=wrench(f).tolist()));return f
 def bearing(name,ids,target,center,cone=False):
  # Positive constant normal pressure per actual boundary triangle; independent
  # six-wrench feasibility, no fitted nodal fixation or applied corrective load.
  cc=p[ids].mean(1);cr=np.cross(p[ids[:,1]]-p[ids[:,0]],p[ids[:,2]]-p[ids[:,0]]);area=np.linalg.norm(cr,axis=1)/2;normal=cr/(2*area[:,None]);rad=cc-center;rad[:,1 if not cone else 0]=0
  desired=rad.copy()
  if cone:desired[:,0]=np.linalg.norm(rad,axis=1)
  normal*=np.where(np.sum(normal*desired,axis=1)>0,1.,-1.)[:,None];fv=normal*area[:,None];W=np.r_[fv.T,np.cross(cc-origin,fv).T];targetW=np.r_[target,np.cross(center-origin,target)];_,rr,piv=qr(W.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];A=np.c_[W[sel],np.zeros(rank)];ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))];obj=np.r_[np.zeros(len(ids)),1.];fit=linprog(obj,A_ub=ub,b_ub=np.zeros(len(ids)),A_eq=A,b_eq=targetW[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success,(name,fit.message);pr=fit.x[:-1];f=np.zeros_like(p)
  for j in range(3):np.add.at(f,ids[:,j],pr[:,None]*fv/3)
  error=float(abs(wrench(f)-targetW).max());assert error<1e-8,(name,error)
  inventory.append(dict(name=name,kind='positive_facet_normal_conditional_minimax_allocation',boundary_triangles=ids.tolist(),area_mm2=float(area.sum()),pressure_MPa=pr.tolist(),maximum_pressure_MPa=float(pr.max()),target_force_N=target.tolist(),target_center_mm=center.tolist(),six_wrench_error_N_Nmm=error,rank=rank,not_contact_law=True));return f
 # Original rigid LP tab distributions on actual planar faces. Reconstruct
 # exact rectangular cells from their grid centroids, no nearest-node loads.
 cells=ports['tab_cells'];groups={}
 for c in cells:groups.setdefault((c['owner'],c['label']),[]).append(c)
 tab=np.zeros_like(p)
 for ci,(c,pressure) in enumerate(zip(cells,case['tab_pressure_MPa'])):
  if c['owner']!='F0_TERMINAL_FRONT':continue
  group=groups[(c['owner'],c['label'])];normal=np.array(c['normal_on_Terminal']);axis=int(np.argmax(abs(normal)));other=[j for j in range(3) if j!=axis];center=np.array(c['centroid_mm']);half=np.array([(max(q['centroid_mm'][j] for q in group)-min(q['centroid_mm'][j] for q in group))/2 for j in other]);assert np.all(half>0);ff,ar=flat('tab'+str(ci),axis,center[axis],(center[other]-half,center[other]+half),normal*pressure);assert abs(ar-c['area_mm2'])<1e-7;tab+=ff
 loads['Rail_tabs']=tab
 interf=np.zeros_like(p)
 # Exact clipped cells are square 1mm2 in this existing 2x2 grid.
 for ci,(c,pressure) in enumerate(zip(ports['exact_clipped_interface_cells'],case['interface_compression_MPa'])):
  center=np.array(c['centroid_mm']);half=np.sqrt(c['area_mm2'])/2;ff,ar=flat('interface'+str(ci),0,center[0],(center[1:]-half,center[1:]+half),np.array([-pressure,0.,0.]));assert abs(ar-c['area_mm2'])<1e-7;interf+=ff
 loads['Back_compression']=interf
 for y,T in zip([-9.5,9.5],case['bolt_axial_tension_N']):
  rad=np.sqrt((p[:,1]-y)**2+(p[:,2]+88)**2);ids=tri[np.all(abs(rad[tri]+p[tri,0]-50.2)<1e-6,axis=1)&np.all((p[tri,0]>=47.2-1e-7)&(p[tri,0]<=48.5+1e-7),axis=1)];assert len(ids)>0;loads['bolt_head_'+str(y)]=bearing('bolt_head_'+str(y),ids,np.array([T,0.,0.]),np.array([49.,y,-88.]),True)
 r=np.sqrt((p[:,0]-43)**2+(p[:,2]+92)**2);ids=tri[np.all(abs(r[tri]-1.1)<1e-6,axis=1)&np.all(((p[tri,1]>=-5.5-1e-7)&(p[tri,1]<=-3.5+1e-7))|((p[tri,1]>=3.5-1e-7)&(p[tri,1]<=5+1e-7)),axis=1)];assert len(ids)>0;loads['axle_cable']=bearing('axle_cable',ids,np.array(case['cable_force_local_N']),np.array([43.,0.,-92.]))
 obj=np.array(case['object_force_local_N']);loads['object_guard']=sum((edge('guard'+str(y),28.,-104.,(y,y+2),obj/2) for y in [-7.7,5.7]),np.zeros_like(p));contact_state=json.loads((REPO/case['load_state']['path']).read_text())[0];half_width_mm=(.024-.12*(contact_state['corner_station_m']+.007))*500;expected_contact_length=2*(min(half_width_mm,7.3)-5.7);loads['PET_corner']=edge('PET_corner',49.,-84.,(-half_width_mm,half_width_mm),np.array(case['PET_on_Front_force_local_N']),expected_contact_length)
 F=sum(loads.values(),np.zeros_like(p));wb=wrench(F);dump(out/'ports.json',dict(inventory=inventory,load_component_wrenches={k:wrench(v).tolist() for k,v in loads.items()},total_six_wrench_N_Nmm=wb.tolist(),origin_mm=origin.tolist()));np.savez_compressed(out/'loads.npz',points_mm=p,tetra=t,boundary_triangles=tri,**loads,total=F);assert float(abs(wb).max())<1e-8,wb
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),mesh_summary=ref(ms),mesh_field=ref(mf),conditional_traction_source=ref(rs),conditional_traction_ports=ref(portfile),dependencies=[ref(ROOT/'scripts'/n) for n in ['primary_shoulder_elastic73b.py','primary_keeper_finite72.py']],actual_PET_contact_half_width_mm=half_width_mm,actual_PET_edge_overlap_mm=expected_contact_length,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,physical_fixed_DOF=0,criteria=dict(force_N=1e-8,energy_absolute_Nmm=1e-10,mesh=.01,time=.001),contact_law='Historical rigid LP tractions prescribed, bore/cone nonnegative pressure minimax allocations NOT actual elastic contact or preload'))
 print(json.dumps(dict(phase='actual_physical_loads',nodes=len(p),tetra=len(t),wrench=wb.tolist(),load_components=list(loads))),flush=True)
 la,mu=lame_parameters(69000,.3);mesh=MeshTet(p.T,t.T);K=sparse.csr_matrix((N,N))
 for a in range(0,len(t),8000):stop();K+=asm(linear_elasticity(la,mu),Basis(mesh,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(a,min(a+8000,len(t)))))
 RB=np.zeros((N,6));RB[:,:3]=np.tile(np.eye(3),(len(p),1))
 for i,pt in enumerate(p):RB[3*i:3*i+3,3:]=-skew(pt-origin)
 xyz=p[t];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6;grad=np.linalg.inv(D)[:,1:,:].transpose(0,2,1);gauge=np.zeros_like(RB);rbt=RB.reshape(len(p),3,6)[t]
 for j in range(4):np.add.at(gauge.reshape(len(p),3,6),t[:,j],vol[:,None,None]/20*(rbt.sum(1)+rbt[:,j]))
 Q=np.linalg.qr(gauge)[0];fac=splu(sparse.bmat([[K,sparse.csc_matrix(Q)],[sparse.csc_matrix(Q.T),None]],format='csc'));ans=fac.solve(np.r_[F.ravel(),np.zeros(6)]);u=ans[:N];greact=Q@ans[N:];del fac;ue=u.reshape(-1,3);dg=np.einsum('tai,taj->tij',ue[t],grad);strain=(dg+dg.transpose(0,2,1))/2;stress=2*mu*strain+la*np.trace(strain,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',stress,grad,vol);internal=np.zeros_like(p)
 for j in range(4):np.add.at(internal,t[:,j],ef[:,j])
 energy=float(u@F.ravel()/2);indenergy=float(np.sum(.5*np.sum(stress*strain,axis=(1,2))*vol));dev=stress-np.trace(stress,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;vm=np.sqrt(1.5*np.sum(dev*dev,axis=(1,2)));res=float(abs(K@u-F.ravel()).max());indres=float(abs(internal-F).max());checks=dict(physical_six_wrench=float(abs(wb).max())<1e-8,zero_gauge_reaction=float(abs(greact).max())<1e-8,original_force=res<1e-8,independent_force=indres<1e-8,independent_energy=abs(indenergy-energy)<1e-10,positive_energy=energy>0,finite=bool(np.isfinite(u).all()))
 # Pair work is invariant to six rigid gauges only for TOTAL equilibrated load.
 # Individual generalized displacement entries retain the declared volume gauge.
 work_by_component={k:float(v.ravel()@u) for k,v in loads.items()};np.savez_compressed(out/'field.npz',points_mm=p,tetra=t,boundary_triangles=tri,displacement_mm=ue,load_N=F,independent_internal_force_N=internal,stress_MPa=stress,element_volume_mm3=vol)
 dump(out/'summary.json',dict(status='ACTUAL_FULL_FRONT_LOCAL40_PHYSICAL_PORT_ELASTIC_REFERENCE' if all(checks.values()) else 'ACTUAL_FULL_FRONT_LOCAL40_PHYSICAL_PORT_ELASTIC_FAIL',task_id=TASK,candidate_reference=ref(cp),STEP=ref(step),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),ports=ref(out/'ports.json'),loads=ref(out/'loads.npz'),field=ref(out/'field.npz'),h_mm=md['h_mm'],nodes=len(p),tetra=len(t),physical_fixed_DOF=0,checks=checks,max_original_force_residual_N=res,max_independent_force_residual_N=indres,gauge_reaction_N=float(abs(greact).max()),static_energy_Nmm=energy,independent_energy_Nmm=indenergy,maximum_displacement_mm=float(np.linalg.norm(ue,axis=1).max()),max_element_vonMises_MPa=float(vm.max()),load_component_work_Nmm=work_by_component,volume_gauge_origin_mm=origin.tolist(),E_ASSUMED_MPa=69000,nu_ASSUMED=.3,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Entire actual ribbed Front, fresh local40 conditional physical-port loads, not an ideal coupon or 1N test. Mesh inherited by exact same STEP hash.','Actual guard/PET edge line loads are singular ideal edges; no converged peak stress/strength. Bore/conicalseat nonnegative finitefacet minimax pressures are a conditional feasible allocation, not actual bearing pressure/contact law or capacity.','Rigid LP tab/interface/bolt allocation prescribed. Elastic compatibility, actual preload, coupled deformed contact/rod/Back and real Root/Motor/fixture laws NOT solved. No physical fixed nodes; volume integral gauges carry zero external load.','Typical E only; source minima/mass/selfgravity, spatial1percent/time.1percent/globalenergy/fullstroke/final3Finger/all22 remain unqualified. Component work entries depend on declared gauge; total strain energy does not.']))
 print(json.dumps(dict(checks=checks,energy=energy,maximum_displacement_mm=float(np.linalg.norm(ue,axis=1).max()),peak_MPa=float(vm.max()),res=res,indres=indres)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
