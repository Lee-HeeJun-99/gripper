"""Independent product static branch audit, finite object and actual part BReps."""
import sys,json,shutil
from pathlib import Path
import numpy as np
from scipy.optimize._numdiff import approx_derivative
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_tabs_independent80 import independent,sectors
from incremental_stage1 import read,common,bounds,overlap,export,box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from primary_module_design import tr,Ry
import primary_tabs_rod80 as m
import primary_tabs_tangent80 as t
from primary_material_projection81b import install
m,t=install()
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt,gp_Vec

def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def main(tag,*sources):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py')
 first=json.loads((ROOT/'validation/integrated'/sources[0]/'summary.json').read_text());cp=REPO/first['candidate_reference']['path'];cad=json.loads(cp.read_text());offset=np.array([.028-.0504,(-.104-.091)/2+.095]);half=cad['actual_contact_contract']['half_length_m'];assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values())
 moving=[k for k in cad['part_references'] if k.startswith(('F0_TERMINAL','F0_SWIVEL','F0_TIP_FACTORY'))]
 fixed=[k for k in cad['part_references'] if k not in moving+['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE']]
 parts={k:read(REPO/cad['part_references'][k]['path']) for k in moving+fixed}
 captured=[]
 for name in ['F0_RAIL_L','F0_RAIL_R']:
  original=read(REPO/cad['part_references'][name]['path']);captured.append(BRepAlgoAPI_Common(original,box(50.2,-14,-100,.4,28,5)).Shape())
 dump(out/'inputs.json',dict(candidate_reference=ref(cp),sources=[ref(ROOT/'validation/integrated'/s/'summary.json') for s in sources],verifier=ref(out/'verifier.py'),dependencies=[ref(Path(q)) for q in [m.__file__,t.__file__,ROOT/'scripts/primary_material_projection81b.py',ROOT/'scripts/primary_tabs_independent80.py']],moving_actual_parts=moving,fixed_actual_parts=fixed,omitted_deformed_parts=['F0_TENDON_WIRE','F0_SKIN'],criteria=dict(force_N=1e-8,common_mm3=1e-8,jacobian_m=1e-9,mesh=.01,time=.001)))
 audits=[];meshes={}
 for source in sources:
  src=ROOT/'validation/integrated'/source;summary=json.loads((src/'summary.json').read_text());n=summary['mesh'];rows=json.loads((src/'cases.json').read_text());meshes[n]=rows
  plane=rows[0]['object_plane_X_m'];poly=BRepBuilderAPI_MakePolygon()
  for x,y in [(plane,-np.sqrt(3)*plane),(plane,np.sqrt(3)*plane),(-2*plane,0)]:poly.Add(gp_Pnt(x*1000,y*1000,-120))
  poly.Close();object_=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,100)).Shape()
  if not(out/'OBJECT.step').exists():export(object_,out/'OBJECT')
  for row in rows:
   assert not(ROOT/'runtime/STOP').exists();v=np.array(row['state']);data,P,_=independent(v,n);theta=data[0][1][-1];R=np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
   def ip(x,side):
    dd,pp,_=independent(x,n);a=dd[0][1][-1];r=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    return dd[0][0][-1]+r@(offset+np.array([0,side]))
   grad=np.zeros(4*n);JP=np.zeros((2,4*n));JB=JP.copy();JE=[JP.copy(),JP.copy()]
   for j in range(4*n):
    z=v.astype(complex);z[j]+=1e-25j;dd,pp,_=independent(z,n);grad[j]=sum(d[3] for d in dd).imag/1e-25;JP[:,j]=pp.imag/1e-25;JB[:,j]=ip(z,-half).imag/1e-25
    for k,s in enumerate([-half,half]):JE[k][:,j]=ip(z,s).imag/1e-25
   m.EXTRA_POINTS=row['extra_contact_stations_m'];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None);J=t.constraints_jac(v,n,None);Jn=approx_derivative(lambda x:m.constraints(x,n,None)[0],v,method='3-point');normal=np.array(row['normal_edge_forces_N']);lam=np.array(row['all_multipliers_N']);w=.1*9.80665/3
   D=P-[0,.020];u=D/np.linalg.norm(D);k=.01125/np.linalg.norm(D);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;direction=(Q-P)/np.linalg.norm(Q-P);F=row['tension_N']*direction;B=ip(v,-half);edges=[ip(v,s) for s in [-half,half]]
   f=grad+w*JB[1]-J.T@lam[:-2]-row['tension_N']*(direction@JP)-sum(force*j[0] for force,j in zip(normal,JE));scale=np.r_[np.full(n,.088),np.full(n,.088e-4),np.full(n,.0862),np.full(n,.0862e-4)]
   residual=float(np.linalg.norm(f/scale));RF=-(F+[sum(normal),-w]);RM=-(cross(P-[.0504,-.007],F)+sum(cross(p-[.0504,-.007],[a,0]) for p,a in zip(edges,normal))+cross(B-[.0504,-.007],[0,-w]));MF=F;MM=cross(Q-[0,.020],F)
   loop=cross([.0504,-.007],RF)+RM+cross([0,.020],MF)+MM+sum(cross(p,[a,0]) for p,a in zip(edges,normal))+cross(B,[0,-w]);hits=[]
   rot=Ry(theta);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);shift=end-rot@np.array([50.4,0,-95.])
   transformed={k:tr(s,rot,shift) if k in moving else s for k,s in parts.items()}
   for k,s in transformed.items():
    if overlap(bounds(s),bounds(object_)):
     vv=common(s,object_)
     if vv>1e-8:hits.append(dict(part=k,other='OBJECT',common_mm3=vv))
   geometry_error=None
   try:
    pet=sectors(dict(n=n,state=row['state']));rails=sectors(dict(n=n,state=row['state']),True)[:-1]+[tr(s,rot,shift) for s in captured]
   except Exception as exc:
    geometry_error=type(exc).__name__+': '+str(exc);pet=[];rails=[]
   for i,s in enumerate(pet):
    for j,r in enumerate(rails):
     if overlap(bounds(s),bounds(r)):
      vv=common(s,r)
      if vv>1e-8:hits.append(dict(PET=i,Rail=j,common_mm3=vv))
    for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']:
     vv=common(s,transformed[k])
     if vv>1e-8:hits.append(dict(PET=i,part=k,common_mm3=vv))
   for kind,solids in [('PET',pet),('Rail',rails)]:
    for i,s in enumerate(solids):
     if overlap(bounds(s),bounds(object_)):
      vv=common(s,object_)
      if vv>1e-8:hits.append(dict(part=kind,index=i,other='OBJECT',common_mm3=vv))
   analytic=[]
   zz=t.terminal(v,n)
   for side in [-half,half]:
    JJ=zz[4].copy();JJ[:,n-1]+=zz[3]@(offset+np.array([0,side]));analytic.append(JJ[0])
   gaperr=float(max(np.max(abs(JE[i][0]-analytic[i])) for i in range(2)))
   # Per-module actual cut converted to6components at unchanged datums.
   # XZ planar cross equals negative physical world-Y moment.
   root6=[float(RF[0]),0,float(RF[1]),0,float(-RM),0];motor6=[float(MF[0]),0,float(MF[1]),0,float(-MM),0]
   vertical=sum([-w]*3)+.1*9.80665
   retained_slide=None # Lower grip start is a transverse guide, NOT an invented axial stop.
   accepted=bool(row['conditional_static_branch_accepted'] and residual<1e-8 and np.max(abs(J-Jn))<1e-9 and gaperr<1e-9 and geometry_error is None and not hits and abs(loop)<1e-11)
   audits.append(dict(PET_material_relative_travel_mm=row['PET_material_relative_travel_mm'],PET_to_lower_capture_remaining_mm=row['PET_to_lower_capture_remaining_mm'],PET_tip_before_lower_grip_start=bool(row['PET_to_lower_capture_remaining_mm']>=0),axial_stop_defined=False,mesh=n,command_deg=row['command_angle_deg'],independent_KKT_force_N=residual,independent_energy_error_J=abs(float(sum(q[3] for q in data))-row['stored_energy_J']),internal_contact_jacobian_max_error_m=float(np.max(abs(J-Jn))),gap_normal_virtual_work_error_m=gaperr,root_support_sixwrench_N_Nm=root6,motor_support_sixwrench_N_Nm=motor6,whole_force_N=float(np.linalg.norm(RF+MF+[sum(normal),-w])),whole_moment_Nm=float(loop),conditional_three_equal_contacts_vertical_balance_N=vertical,physical_assembled_three_finger=False,negative_control_drop_gravity_N=float(np.linalg.norm((f-w*JB[1])/scale)),negative_control_drop_normal_N=float(np.linalg.norm((f+sum(a*j[0] for a,j in zip(normal,JE)))/scale)),actual_BRep_construction_error=geometry_error,actual_BRep_intersections=hits,independently_accepted_local_branch=accepted))
   dump(out/'audits.json',audits)
 pairs=[]
 for lo,hi in zip(sorted(meshes),sorted(meshes)[1:]):
  for a,b in zip(meshes[lo],meshes[hi]):
   metrics={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['tension_N','normal_N','stored_energy_J']};metrics['raw_contact_displacement']=float(np.linalg.norm(np.array(a['contact_edge_m'])-b['contact_edge_m'])/max(np.linalg.norm(np.array(b['contact_edge_m'])-[.028,-.104]),1e-30))
   pairs.append(dict(meshes=[lo,hi],command_deg=a['command_angle_deg'],relative=metrics,all_below_1percent=all(x<=.01 for x in metrics.values()),eligible_both_local_branches=bool(a['conditional_static_branch_accepted'] and b['conditional_static_branch_accepted'])))
 dump(out/'summary.json',dict(status='ACTUAL_FINITE_OBJECT_STATIC_BRANCH_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),inputs=ref(out/'inputs.json'),audits=ref(out/'audits.json'),object_STEP=ref(out/'OBJECT.step'),rows=len(audits),accepted_local_branches=sum(a['independently_accepted_local_branch'] for a in audits),mesh_pairs=pairs,accepted_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Finite object exact BRep added to actual posed Terminal/swivel/fixed parts and Rail/PET sectors; cable/skin dynamic geometry omitted, not full90bodyCCD.','Object3Finger force balance conditional on hypothetical identical120degree modules; actualP1 only. No physicalfrictionminimum,edgecontactstress,stickinghistory or globalenergy proof.','IdealRoot/rigidMotor cuts do not certify compliantMount/preload/prying/host or capacity.']))
 return 0 if all(a['independently_accepted_local_branch'] for a in audits) and all(p['all_below_1percent'] for p in pairs) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
