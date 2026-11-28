"""Independent circular-arc energy, primitive pullbacks and actual product BReps.
Nonsmooth scalar SDF is not differentiated through a convex corner normal cone.
"""
import sys,json,shutil,itertools
import numpy as np
from scipy.optimize._numdiff import approx_derivative
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
from primary_tabs_independent80 import independent,sectors
from primary_module_design import tr,Ry,route
from primary_material_projection81b import install
m,t=install()
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds,overlap,common,export
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt,gp_Vec,gp_Trsf,gp_Ax2,gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

def independent_interface(v,n,sp,sr):
 data,_,_=independent(v,n)
 def pt(q,L,ss,offset):
  nodes,a,e,_=q;h=L/n
  if float(np.real(ss))>L:
   normal=np.array([-np.cos(a[-1]),np.sin(a[-1])]);return nodes[-1]+(ss-L)*np.array([-np.sin(a[-1]),-np.cos(a[-1])])+offset*normal,normal
  i=min(int(float(np.real(ss))/h),n-1);f=(ss-i*h)/h;aa=a[i];bb=aa+f*(a[i+1]-aa);mid=(aa+bb)/2;d=bb-aa
  return nodes[i]-h*f*(1+e[i])*np.sinc(d/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+offset*np.array([-np.cos(bb),np.sin(bb)]),np.array([-np.cos(bb),np.sin(bb)])
 pp,_=pt(data[1],m.LP,sp,-.00015);pr,nr=pt(data[0],m.L,sr,.0001);return (pp-pr)@nr

def main(tag,*sources):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());moving=[k for k in cad['part_references'] if k.startswith(('F0_TERMINAL','F0_SWIVEL','F0_TIP_FACTORY'))];deformed=['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE'];fixed=[k for k in cad['part_references'] if k not in moving+deformed];parts={k:read(REPO/cad['part_references'][k]['path']) for k in moving+fixed};captured=[]
 for name in ['F0_RAIL_L','F0_RAIL_R']:captured.append(BRepAlgoAPI_Common(read(REPO/cad['part_references'][name]['path']),box(50.2,-14,-100,.4,28,5)).Shape())
 poly=BRepBuilderAPI_MakePolygon()
 for x,y in [(.028,-np.sqrt(3)*.028),(.028,np.sqrt(3)*.028),(-.056,0)]:poly.Add(gp_Pnt(x*1000,y*1000,-120))
 poly.Close();ob=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,100)).Shape();export(ob,out/'OBJECT');audits=[];meshes={}
 for source in sources:
  src=ROOT/'validation/integrated'/source/'cases.json';row=json.loads(src.read_text())[0];n=row['mesh'];v=np.array(row['state']);s=row['corner_station_m'];w=.1*9.80665/3;data,P,_=independent(v,n);theta=data[0][1][-1]
  def points(x,ss=s):
   dd,pp,_=independent(x,n);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);end=dd[0][0][-1];B=end+R@[-.0224,-.009];nodes,angles,e,_=dd[1];h=m.LP/n;i=min(int(float(np.real(ss))/h),n-1);f=(ss-i*h)/h;aa=angles[i];bb=aa+f*(angles[i+1]-aa);mid=(aa+bb)/2;d=bb-aa;point=nodes[i]-h*f*(1+e[i])*np.sinc(d/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+.00015*np.array([-np.cos(bb),np.sin(bb)]);c=R.T@(point-end)+[.0504,-.095];return B,c
  JS=np.zeros(4*n);sp=row['secondary_contact_station_m'];sr=row['secondary_rail_station_m'];JS2=np.zeros(4*n);sp2=row.get('additional_contact_station_m');sr2=row.get('additional_rail_station_m');grad=np.zeros(4*n);JP=np.zeros((2,4*n));JB=JP.copy();JC=JP.copy()
  for j in range(4*n):
   z=v.astype(complex);z[j]+=1e-25j;JS[j]=independent_interface(z,n,sp,sr).imag/1e-25;JS2[j]=independent_interface(z,n,sp2,sr2).imag/1e-25 if sp2 is not None else 0.;dd,pp,_=independent(z,n);grad[j]=sum(q[3] for q in dd).imag/1e-25;JP[:,j]=pp.imag/1e-25;b,c=points(z);JB[:,j]=b.imag/1e-25;JC[:,j]=c.imag/1e-25
  ds=points(v,s+1e-25j)[1].imag/1e-25;m.EXTRA_POINTS=row['extra_contact_stations_m'];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None);J=t.constraints_jac(v,n,None);tip=labels.index(('interface',m.LP));__import__('primary_slidephysics91');from primary_slidephysics91 import interface as direct_tip_interface
  direct_tip_gap_error=abs(direct_tip_interface(v,n,m.LP)[0]-g[tip]);assert direct_tip_gap_error<1e-15
  Jtip=np.asarray(approx_derivative(lambda x:np.array([direct_tip_interface(x,n,m.LP)[0]]),v,method='3-point')).reshape(-1);D=P-[0,.020];u=D/np.linalg.norm(D);k=.01125/np.linalg.norm(D);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;direction=(Q-P)/np.linalg.norm(Q-P);f=grad+w*JB[1]-J[tip]*row['interface_tip_normal_N']-JB[0]*row['normal_N']-row['tension_N']*(direction@JP)-JC.T@row['corner_force_local_XZ_N']-JS*row['secondary_contact_normal_N']-JS2*row.get('additional_contact_normal_N',0.);scale=np.r_[np.full(n,m.L),np.full(n,m.L*1e-4),np.full(n,m.LP),np.full(n,m.LP*1e-4)];res=float(np.linalg.norm(f/scale));from primary_corner84 import point,edge
  c0,jc,ds0=point(v,n,s);B,jb=edge(v,n);from primary_slidephysics91 import captured_interface,interface as flexible_interface
  gs,Js,dsS,srS=(captured_interface if sr>=m.L else flexible_interface)(v,n,sp);additional_err=float(abs(JS2-captured_interface(v,n,sp2)[1]).max()) if sp2 is not None else 0.;secondary_err=float(abs(JS-Js).max());err=max(secondary_err,additional_err,float(abs(JC-jc).max()),float(abs(JB-jb).max()),float(abs(Jtip-J[tip]).max()));rot=Ry(theta);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);shift=end-rot@np.array([50.4,0,-95.]);swivel_rotation=Ry(np.arctan2(direction[0],direction[1])-route(0)['b']);Pmm=np.array([P[0]*1000,0,P[1]*1000]);swivels=[k for k in moving if k.startswith(('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE'))];posed={k:(tr(p,swivel_rotation,Pmm-swivel_rotation@route(0)['P']) if k in swivels else tr(p,rot,shift)) if k in moving else p for k,p in parts.items()};hits=[]
  def check(a,sa,b,sb):
   if overlap(bounds(sa),bounds(sb)):
    vv=common(sa,sb)
    if vv>1e-8:hits.append(dict(a=a,b=b,common_mm3=vv,common_bounds_mm=bounds(BRepAlgoAPI_Common(sa,sb).Shape())))
  for a,b in itertools.combinations(moving,2):check(a,posed[a],b,posed[b])
  for a in moving:
   for b in fixed:check(a,posed[a],b,posed[b])
  for a,sa in posed.items():check(a,sa,'OBJECT',ob)
  error=None
  try:
   pet=sectors(dict(n=n,state=row['state']));right=sectors(dict(n=n,state=row['state']),True)[:-1];mirror=gp_Trsf();mirror.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,1,0)));rails=right+[BRepBuilderAPI_Transform(q,mirror,True).Shape() for q in right]+[tr(q,rot,shift) for q in captured]
  except Exception as exc:error=type(exc).__name__+': '+str(exc);pet=[];rails=[]
  for kind,solids in [('PET',pet),('Rail',rails)]:
   for i,ss in enumerate(solids):
    for b,sb in posed.items():check(kind+str(i),ss,b,sb)
    check(kind+str(i),ss,'OBJECT',ob)
  for i,ss in enumerate(pet):
   for j,rr in enumerate(rails):check('PET'+str(i),ss,'Rail'+str(j),rr)
  gg,ll=m.constraints(v,n,None,100);energy=abs(float(sum(q[3] for q in data))-row['stored_energy_J']);accepted=bool(row['conditional_active_branch_accepted'] and res<1e-8 and err<1e-9 and gg.min()>=-1e-9 and not hits and error is None)
  audits.append(dict(source=ref(src),mesh=n,command_deg=row['command_deg'],independent_force_N=res,primitive_Jacobian_error_m=err,direct_tip_gap_equivalence_error_m=float(direct_tip_gap_error),interface_tip_Jacobian_error_m=float(abs(Jtip-J[tip]).max()),corner_Jacobian_error_m=float(abs(JC-jc).max()),external_edge_Jacobian_error_m=float(abs(JB-jb).max()),secondary_Jacobian_error_m=secondary_err,additional_contact_Jacobian_error_m=additional_err,additional_contact_gap_m=float(independent_interface(v,n,sp2,sr2)) if sp2 is not None else None,independent_secondary_gap_m=float(independent_interface(v,n,sp,sr)),negative_control_drop_secondary_force_N=float(np.linalg.norm((f+JS*row['secondary_contact_normal_N'])/scale)),negative_control_drop_corner_force_N=float(np.linalg.norm((f+JC.T@row['corner_force_local_XZ_N'])/scale)),energy_error_J=energy,corner_position_error_m=float(abs(points(v)[1]-[.049,-.084]).max()),corner_material_tangent_virtual_work_N=float(ds@row['corner_force_local_XZ_N']),corner_ds_error=float(abs(ds-ds0).max()),minimum_dense_gap_m=float(gg.min()),BRep_construction_error=error,BRep_intersections=hits,accepted_local_branch=accepted,swivel_rotation_rad=float(np.arctan2(direction[0],direction[1])-route(0)['b']),kinematics_source=ref(ROOT/'scripts/primary_fixture_loaded.py'),geometry_scope='Both +/-Y flexible Rail sectors included explicitly; earlier one-side audits are limited. All actual moving rigid vs fixed rigid; deformed sectorPET/Rails vs rigid/object/eachother. Skin/tendon deformation not represented; swept variable-width thin-strip sectors remain conditional discretizations. Not full90bodyCCD.'))
  meshes[n]=row;dump(out/'audits.json',audits)
 pairs=[]
 for lo,hi in zip(sorted(meshes),sorted(meshes)[1:]):
  a,b=meshes[lo],meshes[hi];relative={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['normal_N','tension_N','stored_energy_J']};pairs.append(dict(meshes=[lo,hi],relative=relative,below1percent=all(v<=.01 for v in relative.values()),eligible=bool(a['conditional_active_branch_accepted'] and b['conditional_active_branch_accepted'])))
 dump(out/'summary.json',dict(status='ACTUAL_P1_SECONDARY_CONTACT_INDEPENDENT_FORCE_BREP_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),sources=[ref(ROOT/'validation/integrated'/s/'summary.json') for s in sources],audits=ref(out/'audits.json'),rows=len(audits),accepted_local_branches=sum(q['accepted_local_branch'] for q in audits),mesh_pairs=pairs,accepted_physical_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Physicalnormalcone primitivepullbacks checked instead of invalid smoothscalar derivative througha convexcorner. Original material inequalities retained.','Typicalmoduli,idealRoot,no physicalselfgravity/source/preload/host/globalenergy qualification; hypothetical symmetric3Finger objectgravity is not actual3Fingerhardware.','Conservative constant-width BRep sector discretization may overbound a tapered PET outline. Overlap FAIL is preserved and bars load adoption; no removal or tolerance relaxation.']))
 print(json.dumps(dict(audits=audits,mesh_pairs=pairs)),flush=True);return 0 if all(q['accepted_local_branch'] for q in audits) and all(q['below1percent'] for q in pairs) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
