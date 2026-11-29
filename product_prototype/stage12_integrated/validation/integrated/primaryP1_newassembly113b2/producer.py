"""Actual finite tilted carrier CAD at fixed-rod vector-land contrast.
New exact solidposes; no assertion of coupledrod or elasticbearing equilibrium.
"""
import sys,json,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import Ry,tr,route
from primary_tabs_independent80 import independent
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds as original_bounds,overlap,common as original_common,export,box,cyl,volume
from build_stage1 import fuse
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeTorus
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir,gp_Vec
import math,os,time,hashlib
BLOCK=int(os.environ['P1_BLOCK']); BLOCKS=int(os.environ.get('P1_BLOCKS','8'))
QUERY=0; DONE=[]
BOUND_CACHE={}
def bounds(shape):
 key=id(shape)
 if key not in BOUND_CACHE:BOUND_CACHE[key]=(shape,original_bounds(shape))
 return BOUND_CACHE[key][1]
JOURNAL=ROOT/'validation/integrated'/sys.argv[1]/'query_journal.jsonl'
def common(a,b):
 global QUERY
 i=QUERY; QUERY+=1
 signature=hashlib.sha256(json.dumps([list(bounds(a)),list(bounds(b))]).encode()).hexdigest()
 if i%BLOCKS!=BLOCK:return 0.
 with JOURNAL.open('a') as f:f.write(json.dumps(dict(index=i,signature=signature,state='START'))+'\n')
 t=time.monotonic();v=original_common(a,b)
 row=dict(index=i,signature=signature,state='DONE',common_mm3=v,seconds=time.monotonic()-t)
 with JOURNAL.open('a') as f:f.write(json.dumps(row)+'\n')
 DONE.append(row);return v

from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer

def tilt(s):
 target=np.array([s[0],1.,s[1]]);target/=np.linalg.norm(target);base=np.array([0.,1.,0.]);v=np.cross(base,target);K=np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]]);return np.eye(3)+K+K@K/(1+base@target)
def main(tag,rodtag,landtag,buildtag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated'/rodtag/'cases.json';r=json.loads(src.read_text())[0];ls=ROOT/'validation/integrated'/landtag/'carrier.json';land=json.loads(ls.read_text());r['swivel_angle_rad']=land['absolute_swivel_angle_rad'];eta_axial=land['common_axial_translation_mm'];dd,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(dd[0][1][-1]);end=np.array([dd[0][0][-1,0]*1000,0,dd[0][0][-1,1]*1000]);d=end-R@np.array([50.4,0,-95]);nom=route(0)['P'];P0=np.array([P[0]*1000,0,P[1]*1000]);sh=np.array(land['cumulative_shift_XZ_mm']);sl=np.array(land['cumulative_centerline_slope']);swprefix=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE');posed={};moving=[];groups={}
 for k,rr in D['part_references'].items():
  stop();p=read(REPO/rr['path'])
  if k.startswith(swprefix):i=2
  elif k=='F0_SWIVEL_SLEEVE':i=1
  elif k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')):i=0
  else:i=None
  if i is not None:
   rr=R@tilt(sl[i])@R.T@Ry(r['swivel_angle_rad']) if i==2 else R@tilt(sl[i]);center=P0+R@np.array([sh[i,0],eta_axial,sh[i,1]]);p=tr(p,rr,center-rr@nom);moving.append(k);groups[k]=i
  elif k.startswith('F0_TERMINAL'):p=tr(p,R,d);moving.append(k)
  if k in ('F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE'):continue
  posed[k]=p
 hits=[];queries=0
 for a,b in itertools.combinations(posed,2):
  if a not in moving and b not in moving:continue
  stop()
  if overlap(bounds(posed[a]),bounds(posed[b])):
   queries+=1;v=common(posed[a],posed[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 # Reconstruct deformed PET/Rail and object independently; actual Terminal capture cuts retained.
 flex=[];pet=__import__('primary_tabs_independent80',fromlist=['sectors']).sectors(dict(n=r['mesh'],state=r['state']));rail=__import__('primary_tabs_independent80',fromlist=['sectors']).sectors(dict(n=r['mesh'],state=r['state']),True)[:-1]
 from OCP.gp import gp_Trsf
 from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
 mirror=gp_Trsf();mirror.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,1,0)));rail=rail+[BRepBuilderAPI_Transform(x,mirror,True).Shape() for x in rail]
 for k in ['F0_RAIL_L','F0_RAIL_R']:rail.append(tr(BRepAlgoAPI_Common(read(REPO/D['part_references'][k]['path']),box(50.2,-14,-100,.4,28,5)).Shape(),R,d))
 poly=BRepBuilderAPI_MakePolygon()
 for x,y in [(28,-np.sqrt(3)*28),(28,np.sqrt(3)*28),(-56,0)]:poly.Add(gp_Pnt(x,y,-120))
 poly.Close();obj=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,100)).Shape()
 def check(a,sa,b,sb):
  nonlocal queries
  stop()
  if overlap(bounds(sa),bounds(sb)):
   queries+=1;v=common(sa,sb)
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 for kind,seq in [('PET',pet),('RAIL',rail)]:
  for i,x in enumerate(seq):
   for k,s in posed.items():check(kind+str(i),x,k,s)
   check(kind+str(i),x,'OBJECT',obj)
 for i,x in enumerate(pet):
  for j,y in enumerate(rail):check('PET'+str(i),x,'RAIL'+str(j),y)
 for k,s in posed.items():check(k,s,'OBJECT',obj)
 # Whole finite cable at the ACTUAL tilted stem exit. Planar drum contact convention is
 # explicit: resulting lateral traction is measured, NOT accepted spatial equilibrium.
 g0=route(0);rot=R@tilt(sl[2])@R.T@Ry(r['swivel_angle_rad']);center=P0+R@np.array([sh[2,0],eta_axial,sh[2,1]]);E=center+rot@(16*g0['t']);C=np.array([0.,0.,20.]);de=E-C;uxz=de[[0,2]]/np.linalg.norm(de[[0,2]]);kk=11.25/np.linalg.norm(de[[0,2]]);nr=kk*uxz+np.sqrt(1-kk*kk)*np.array([-uxz[1],uxz[0]]);Q=C+11.25*np.array([nr[0],0,nr[1]]);direction=(Q-E)/np.linalg.norm(Q-E);phi=math.atan2(nr[1],nr[0]);free=11.25*(np.pi/2-phi)+np.linalg.norm(Q-E);eta=-(g0['free']-free)/11.25;start=np.pi/2-eta
 buildpath=ROOT/'cad/exports'/buildtag/'summary.json';built=json.loads(buildpath.read_text());assert built['source_carrier']==ref(ls);wire=read(REPO/built['complete_wire']['path']);rr=np.array(built['rotor_R']);eta=built['rotor_angle_rad'];start=np.pi/2-eta
 fieldpath=REPO/built['finite_field']['path'];shutil.copyfile(fieldpath,out/'finite_cable_field.json')
 # Motor casing stays fixed, only its actual output shaft region rotates.
 shaft_region=cyl(2,(0,-8.8,20),10,(0,1,0));motor=read(REPO/D['part_references']['F0_MICRO_MOTOR']['path']);shaft=BRepAlgoAPI_Common(motor,shaft_region).Shape();from incremental_stage1 import cut
 posed['F0_MICRO_MOTOR']=cut(motor,shaft_region);rotor=[]
 for k in list(posed):
  if k.startswith(('F0_STOCK_HUB','F0_SET_SCREW','F0_SPOOL','F0_DRUM')):posed[k]=tr(posed[k],rr,C-rr@C);rotor.append(k)
 posed['ACTUAL_D_SHAFT']=tr(shaft,rr,C-rr@C);rotor.append('ACTUAL_D_SHAFT')
 for k,s in posed.items():check('WIRE',wire,k,s)
 check('WIRE',wire,'OBJECT',obj)
 for kind,seq in [('PET',pet),('RAIL',rail)]:
  for i,s in enumerate(seq):check('WIRE',wire,kind+str(i),s)
 for k in rotor:
  for name,s in posed.items():
   if name not in rotor:check(k,posed[k],name,s)
  for kind,seq in [('PET',pet),('RAIL',rail)]:
   for i,s in enumerate(seq):check(k,posed[k],kind+str(i),s)
 # Required actual service socket includes entire protruding bolt;6mm blind
 # cavity reachesX60 vs nominaltip59.2, not the inherited2.5/4.2mm cavity.
 from mechanisms_stage1 import hex_axis
 from incremental_stage1 import cut
 services=[]
 for y in [-9.5,9.5]:
  ownnut='F0_TERMINAL_FLUSH_NUT_'+str(y);ownbolt='F0_TERMINAL_FLUSH_BOLT_'+str(y)
  tools=[('socket_OD8_depth6',cut(cyl(4,(54.05,y,-88),20,(1,0,0)),cyl(3.3,(54.,y,-88),6.,(1,0,0))),[]),('hexkey_AF2.5',hex_axis((24.2,y,-88),(1,0,0),2.5,21.3),[]),('nut_allturn_and_axialtransit',cut(cyl(5.5/np.sqrt(3),(54.,y,-88),24,(1,0,0)),cyl(1.5,(54.,y,-88),24,(1,0,0))),[ownnut,ownbolt])]
  for name,tool,excluded in tools:
   tool=tr(tool,R,d);conf=[]
   def servicecheck(k,s):
    if k in excluded:return
    if overlap(bounds(tool),bounds(s)):
     v=common(tool,s)
     if v>1e-8:conf.append(dict(part=k,common_mm3=v))
   for k,s in posed.items():servicecheck(k,s)
   servicecheck('WIRE',wire);servicecheck('OBJECT',obj)
   for kind,seq in [('PET',pet),('RAIL',rail)]:
    for i,s in enumerate(seq):servicecheck(kind+str(i),s)
   export(tool,out/('SERVICE_'+str(y)+'_'+name));services.append(dict(y_mm=y,name=name,excluded=excluded,conflicts=conf,scope='Required geometric envelope, not selected commercialtool or torque capability; all actual loadedhardware/wholewire included, no screw exclusion for socket/key'))
 export(wire,out/'TILTED_COMPLETE_WIRE');export(obj,out/'OBJECT')
 wiremetrics=dict(old_tangent_Q_is_not_actual_free_boundary=True,source_true_free_boundary=ref(fieldpath),actual_exit_mm=E.tolist(),drum_contact_mm=Q.tolist(),lateral_cable_force_N=float(r['tension_N']*direction[1]),exit_tangent_angle_rad=float(np.arccos(np.clip(direction@(rot@g0['t']),-1,1))),wire_volume_mm3=volume(wire),wire_expected_volume_mm3=float(np.pi*.25**2*(g0['free']+6)),finite_bending_field=ref(out/'finite_cable_field.json'),conditional_cable_force_N=(r['tension_N']*direction).tolist(),drum_contact_is_frozen_planar_convention=True,spatial_force_equilibrium=False)
 actualmeta=json.loads(fieldpath.read_text());actualfield=json.loads((REPO/actualmeta['source_actual_spatial_contact']['path']).read_text());ys=np.array(actualfield['spatial_fields']);th=ys[14,-1];ycontact=ys[15,-1];aa,bb=ys[10,-1],ys[11,-1];tc=-np.array([np.cos(bb)*np.cos(aa),np.sin(bb),np.cos(bb)*np.sin(aa)]);stem=rot@g0['t'];wiremetrics.update(conditional_cable_force_N=actualfield['force_on_terminal_N'],drum_contact_mm=[11.25*np.cos(th),ycontact,20+11.25*np.sin(th)],drum_contact_is_frozen_planar_convention=False,exit_tangent_angle_rad=float(np.arccos(np.clip(tc@stem/(np.linalg.norm(tc)*np.linalg.norm(stem)),-1,1))),spatial_force_equilibrium=bool(actualfield['actual_spatial_cable_equilibrium']),source_spatial_whole_cable=actualmeta['source_actual_spatial_contact'],source_EA_EI_unknown=True)
 export(compound([posed[k] for k in groups]),out/'TILTED_CARRIER');export(compound([posed[k] for k in moving]),out/'TILTED_TERMINAL')
 dump(out/'block_coverage.json',dict(block=BLOCK,blocks=BLOCKS,total_enumerated_queries=QUERY,owned_completed=DONE,source_nominal=ref(cp),source_rod=ref(src),source_carrier=ref(ls),source_wire=ref(buildpath),scope='Subset only; requires union of all identical enumeration blocks, not full assembly PASS. Static-static nominal hardware pairs rely on prior source candidate audits; PET/Rail sector continuity is not smooth-surface CCD.'))
 checks=dict(partition_is_not_full_assembly=False,finite_cable_recoupled_product_equilibrium=False,source_finite_wire_volume=bool(built['checks']['wholevolume']),required_loaded_service_envelopes_clear=all(not q['conflicts'] for q in services),source_branch=all(r['checks'].values()),source_land_reduction=all(json.loads((ROOT/'validation/integrated'/landtag/'summary.json').read_text())['checks'].values()),proper_rotations=max(np.linalg.norm(tilt(s).T@tilt(s)-np.eye(3)) for s in sl)<1e-12,valid_exact_solids=all(BRepCheck_Analyzer(posed[k]).IsValid() for k in moving),actual_discrete_all_included_BRep_clear=not hits,complete_wire_valid=BRepCheck_Analyzer(wire).IsValid(),complete_wire_volume=abs(wiremetrics['wire_volume_mm3']/wiremetrics['wire_expected_volume_mm3']-1)<1e-6)
 dump(out/'summary.json',dict(status='ACTUAL_P1_PARTITIONED_ASSEMBLY_BLOCK_NOT_RELEASE',task_id='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113',candidate_reference=ref(cp),rod_source=ref(src),land_source=ref(ls),finite_wire_source=ref(buildpath),producer=ref(out/'producer.py'),actual_loaded_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],loaded_service_envelopes=services,wire_metrics=wiremetrics,actual_tilt_slope=sl.tolist(),exact_queries=queries,intersections=hits,checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Current112wholecable spatialfree/contact/free BVP includes tail/wrap/free span on actual11.25mmcenterlinefloor, no artificialdeparturecouple. Actual3Dendpoint/tangent forces/moments and pressure resolved; sourceEI/EA/full3DFrame still unknown. Original1e-9length/defaultvolume tests and heldproduct equilibrium remain unqualified; exactBRep conflicts preserved.','Current source seated22 uses11.00mmfloor and nominal11.25mmwirecenter. New spatial wholecable BVP contact and actual cableCAD use thiscurrentfloor; earlier10.93/11.18contrasts are source-inapplicable and preserved separately.','New rigid exact tiltedposes from coupled planarrod/14DOFcarrier/KKT. No full3Drod/elasticFrame pressure equilibrium at these poses.','Actual tilted rigid, PET/Rail conservative sectors, finite object, complete finite wire/rotor checked together at frozenrod pose. Crosssections and skin taper are envelopes; continuous CCD absent.','Nominal candidate actual endfloat103a. Spatialcarrier/freeangle/axialsettling and planarrod recoupled; full3DFrame/rod and finitecable bend law remain unresolved. Axialretention/preload/material/sourceallowables and all22 remain.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},queries=queries,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
