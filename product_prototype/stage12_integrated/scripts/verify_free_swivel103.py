"""Independent nested-clearance circular-arc virtual work and actual rounded product loaded BRep audit."""
import sys,json,shutil,itertools
import primary_gravity_pullback101 as gravity
from baseline_registry import ROOT as _ROOT
gravity.SOURCE=_ROOT/'validation/integrated/primaryP1_materialgravity103a/quadratures.json';gravity.NODES=None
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

def carrier_potential(v,n,row):
 dd,P,_=independent(v,n);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);P=P+R@np.array(row['actual_swivel_shift_XZ_m']);angle=row['swivel_angle_rad'];RS=np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]]);U=0.
 ledger=json.loads((ROOT/'validation/integrated/primaryP1_materialgravity103a/material_ledger.json').read_text())
 for r in ledger['parts']:
  k=r['part_ID'];c=np.array(r['centroid_mm'])[[0,2]]*.001
  if k.startswith(('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE')):x=P+RS@(c-route(0)['P'][[0,2]]*.001)
  elif k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER','F0_SWIVEL_SLEEVE')):x=dd[0][0][-1]+R@(c-[.0504,-.095]+np.array(row['actual_sleeve_shift_XZ_m'] if k=='F0_SWIVEL_SLEEVE' else row['actual_axle_shift_XZ_m']))
  else:continue
  U+=r['conditional_mass_kg']*9.80665*x[1]
 return U

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in D['part_references'].values());src=ROOT/'validation/integrated'/source/'cases.json';row=json.loads(src.read_text())[0];gravity.BINS=row['gravity_bins'];gravity.FACTOR=row['gravity_factor'];n=row['mesh'];shaftshift=np.array(row['shaft_local_shift_XZ_m']);v=np.array(row['state']);s=row['corner_station_m'];data,P,_=independent(v,n);aa=data[0][1][-1];RR=np.array([[np.cos(aa),np.sin(aa)],[-np.sin(aa),np.cos(aa)]]);P=P+RR@shaftshift;guardoff=np.array(row['guard_offset_XZ_m'])
 def primitive(x,ss=s):
  dd,pp,_=independent(x,n);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);end=dd[0][0][-1];B=end+R@guardoff;nodes,angles,e,_=dd[1];h=m.LP/n;i=min(int(float(np.real(ss))/h),n-1);f=(ss-i*h)/h;aa=angles[i];bb=aa+f*(angles[i+1]-aa);mid=(aa+bb)/2;d=bb-aa;ps=nodes[i]-h*f*(1+e[i])*np.sinc(d/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+.00015*np.array([-np.cos(bb),np.sin(bb)]);c=R.T@(ps-end)+[.0504,-.095];return B,c,pp+R@shaftshift
 gravity_gradient=np.zeros(4*n);grad=np.zeros(4*n);JB=np.zeros((2,4*n));JC=JB.copy();JP=JB.copy();J1=np.zeros(4*n);J2=J1.copy();sp=row['secondary_contact_station_m'];sr=row['secondary_rail_station_m'];sp2=row['additional_contact_station_m'];sp3=row['third_contact_station_m'];sr3=row['third_rail_station_m'];J3=np.zeros(4*n)
 for j in range(4*n):
  stop();q=v.astype(complex);q[j]+=1e-25j;gravity_gradient[j]=(gravity.independent_potential(q,n)+carrier_potential(q,n,row)).imag/1e-25;dd,_,_=independent(q,n);grad[j]=sum(d[3] for d in dd).imag/1e-25;b,c,pp=primitive(q);JB[:,j]=b.imag/1e-25;JC[:,j]=c.imag/1e-25;JP[:,j]=pp.imag/1e-25;J1[j]=independent_interface(q,n,sp,sr).imag/1e-25;J2[j]=independent_interface(q,n,sp2,m.L).imag/1e-25;J3[j]=independent_interface(q,n,sp3,sr3).imag/1e-25
 b,c,_=primitive(v);F=np.array(row['corner_force_local_XZ_N']);rad=c-[.0485,-.0845];nhat=rad/np.linalg.norm(rad);ds=primitive(v,s+1e-25j)[1].imag/1e-25;EP=P+(Ry(row['swivel_angle_rad'])@route(0)['t'])[[0,2]]*.016;D0=EP-[0,.020];u=D0/np.linalg.norm(D0);k=.01125/np.linalg.norm(D0);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*nr;direction=(Q-EP)/np.linalg.norm(Q-EP);w=.1*9.80665/3;f=grad+gravity_gradient+w*JB[1]-JB[0]*row['normal_N']-row['tension_N']*(direction@JP)-JC.T@F-J1*row['secondary_contact_normal_N']-J2*row['additional_contact_normal_N']-J3*row['third_contact_normal_N'];scale=np.r_[np.full(n,m.L),np.full(n,m.L*1e-4),np.full(n,m.LP),np.full(n,m.LP*1e-4)];force=float(np.linalg.norm(f/scale));ca,jc,dsa=point(v,n,s);ba,jb=edge(v,n,guardoff);j1=interface(v,n,sp)[1];j2=captured_interface(v,n,sp2)[1];j3=interface(v,n,sp3)[1];jacerr=max(float(abs(JC-jc).max()),float(abs(JB-jb).max()),float(abs(J1-j1).max()),float(abs(J2-j2).max()),float(abs(J3-j3).max()));energy=float(sum(q[3] for q in data));normalerr=float(np.linalg.norm(F-nhat*np.linalg.norm(F)));angle=float(np.arctan2(rad[1],rad[0]));cgap=abs(np.linalg.norm(rad)-.0005)
 # Direct BRep geometry, actual part poses. Sector width is a conservative
 # envelope of tapered material, retained as such if overlap is found.
 moving=[k for k in D['part_references'] if k.startswith(('F0_TERMINAL','F0_SWIVEL','F0_TIP_FACTORY'))];deformed=['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE'];fixed=[k for k in D['part_references'] if k not in moving+deformed];parts={k:read(REPO/D['part_references'][k]['path']) for k in moving+fixed};rot=Ry(data[0][1][-1]);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);shift=end-rot@np.array([50.4,0,-95.]);swivel=Ry(row['swivel_angle_rad']);Pmm=np.array([P[0]*1000,0,P[1]*1000]);swivels=[k for k in moving if k.startswith(('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE'))];posed={k:(tr(p,swivel,Pmm-swivel@route(0)['P']) if k in swivels else tr(p,rot,shift)) if k in moving else p for k,p in parts.items()};shaft_group=[k for k in moving if k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER','F0_SWIVEL_SLEEVE'))];shaftworld=rot@np.array([shaftshift[0]*1000,0,shaftshift[1]*1000]);posed.update({k:tr(posed[k],np.eye(3),rot@np.array([row['actual_axle_shift_XZ_m'][0]*1000,0,row['actual_axle_shift_XZ_m'][1]*1000])) for k in shaft_group});posed['F0_SWIVEL_SLEEVE']=tr(parts['F0_SWIVEL_SLEEVE'],rot,shift+rot@np.array([row['actual_sleeve_shift_XZ_m'][0]*1000,0,row['actual_sleeve_shift_XZ_m'][1]*1000]));export(posed['F0_SWIVEL_AXLE'],out/'LOADED_SHAFT');from build_stage1 import compound;export(compound([posed[k] for k in moving]),out/'LOADED_TERMINAL');poly=BRepBuilderAPI_MakePolygon()
 for x,y in [(28,-np.sqrt(3)*28),(28,np.sqrt(3)*28),(-56,0)]:poly.Add(gp_Pnt(x,y,-120))
 poly.Close();obj=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,100)).Shape();export(obj,out/'OBJECT');hits=[];queries=0
 def check(a,sa,b,sb):
  nonlocal queries
  stop()
  if overlap(bounds(sa),bounds(sb)):
   queries+=1;vol=common(sa,sb)
   if vol>1e-8:hits.append(dict(a=a,b=b,common_mm3=vol,common_bounds_mm=bounds(BRepAlgoAPI_Common(sa,sb).Shape())))
 for a,b in itertools.combinations(moving,2):check(a,posed[a],b,posed[b])
 for a in moving:
  for b in fixed:check(a,posed[a],b,posed[b])
 for a,p in posed.items():check(a,p,'OBJECT',obj)
 error=None;pet=[];rails=[]
 try:
  pet=sectors(dict(n=n,state=row['state']));rails=sectors(dict(n=n,state=row['state']),True)[:-1]
  for k in ['F0_RAIL_L','F0_RAIL_R']:rails.append(tr(BRepAlgoAPI_Common(read(REPO/D['part_references'][k]['path']),box(50.2,-14,-100,.4,28,5)).Shape(),rot,shift))
 except Exception as exc:error=type(exc).__name__+': '+str(exc)
 for kind,solids in [('PET',pet),('Rail',rails)]:
  for i,p in enumerate(solids):
   for b,q in posed.items():check(kind+str(i),p,b,q)
   check(kind+str(i),p,'OBJECT',obj)
 for i,p in enumerate(pet):
  for j,q in enumerate(rails):check('PET'+str(i),p,'Rail'+str(j),q)
 actualguardnormal=-data[0][1][-1];guardlocal=np.array([.0504,-.095])+guardoff;guardworldnormal=Ry(data[0][1][-1])@np.array([(guardlocal[0]-.0285)/.0005,0,(guardlocal[1]+.1035)/.0005]);guarderr=float(np.linalg.norm(guardworldnormal-[-1,0,0]));m.EXTRA_POINTS=row['extra_contact_stations_m'];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();gg,ll=m.constraints(v,n,None,100);mingap=float(min(x for x,l in zip(gg,ll) if l[0]=='interface'));gravity_analytic,gravity_potential,_=gravity.analytic(v,n,t);import primary_free_swivel103 as fs; carrier_grad=fs.loads(v,n,np.array(row['free_swivel_unknowns']))[0]; gravity_error=float(abs(gravity_gradient-gravity_analytic-carrier_grad).max());gravity_drop_residual=float(np.linalg.norm((f-gravity_gradient)/scale));checks=dict(source_all_branch_checks=all(row['checks'].values()),independent_gravity_pullback=gravity_error<1e-12,independent_gravity_potential=abs(gravity_potential-gravity.independent_potential(v,n))<1e-13,negative_control_drop_gravity=gravity_drop_residual>1e-8,all_actual_material_Rail_gaps=mingap>=-1e-9,actual_rotated_Guard_tangent=guarderr<1e-8,hashes102=True,independent_force=force<1e-8,independent_primitive_Jacobians=jacerr<1e-9,independent_energy=abs(energy-row['stored_energy_J'])<1e-13,real_cylinder_gap=cgap<1e-12,real_cylinder_normal=normalerr<1e-8,quarter_arc=0<=angle<=np.pi/2,material_virtual_work=abs(ds@F)<1e-8,negative_control_drop_contact=float(np.linalg.norm((f+JC.T@F)/scale))>1e-8,BRep_construction=error is None,actual_loaded_BRep_clear=not hits)
 dump(out/'geometry.json',dict(exact_pair_queries=queries,BRep_construction_error=error,intersections=hits,scope='Actual moving/fixed rigid parts, conservative constant-width circular-arc PET/Rail sectors, actual capture cuts, finite triangular object. Skin and cable deformed shapes absent; discrete pose, not continuous fullstroke.'))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FREE_SWIVEL_CARRIER_GRAVITY_INDEPENDENT_FORCE_AND_LOADED_BREP_NOT_RELEASE',gravity_error_generalized=gravity_error,gravity_drop_residual_N=gravity_drop_residual,gravity_potential_J=gravity_potential,gravity_scope='Actual material skin/rails/FramefixedTerminal plus free carrier/swivel; massless cable, conditional densities, not full physical selfweight',task_id='goal_primary_relief97a_finite_wire_exit_and_vector_carrier_feedback103',shaft_local_shift_XZ_mm=(shaftshift*1000).tolist(),shaft_group_shifted=shaft_group,candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),source=ref(src),checks={k:bool(x) for k,x in checks.items()},independent_force_N=force,primitive_Jacobian_error_m=jacerr,actual_material_Rail_gap_m=mingap,Guard_normal_error=guarderr,Guard_virtual_work_scope='Complex derivative holds actual material contact point fixed for tangent force; full closest-position derivative would omit contact torque. Normal support location follows actual rotated cylinder. Tangent weight is prescribed, not a conservative potential or proved Coulomb stick history.',energy_error_J=abs(energy-row['stored_energy_J']),circle_gap_m=float(cgap),normal_error_N=normalerr,material_tangent_virtual_work_N=float(ds@F),PET_contact_local_mm=(c*1000).tolist(),PET_axis_XZ_mm=[48.5,-84.5],PET_radius_mm=.5,geometry=ref(out/'geometry.json'),exact_pair_queries=queries,intersections=len(hits),newly_qualified_system_gate_ids=[],accepted_complete_product_equilibria=0,whole_system_release=False,limitations=['Independent complex-step cableport includes frozen actualshafttranslation in Terminal frame; seating direction checked separately. Fullshaft axialtilt/elasticbearingpressure not solved. Independent local arc force/work/actual nominal curvedcontact only. Variablewidthboundary derivative, transversePET/Guardcounterbody and elasticFramefeedback not qualified.','Conservative sector overlap is a retained rejection, not proof of exact tapered shape overlap. No strength/pressure/time/globalenergy/physicalmass or fullstroke certification.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},force_N=force,jacerr=jacerr,gap_m=cgap,normal_error_N=normalerr,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
