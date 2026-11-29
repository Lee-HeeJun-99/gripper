"""Actual107part guide candidate at newly computed conditional rod/carrier pose.
Full required moving/guide/rotor/flex/object/wire exact queries, cached bounds.
"""
import json,sys,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import Ry,tr,route
from primary_tabs_independent80 import independent,sectors
import primary_idler_route113e as design
from primary_idler_route113e import wire,CD,RI,RD
CI=None
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,export,bounds as oldbounds,overlap,common,volume,solid_count,translate
from build_stage1 import compound
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.gp import gp_Pnt,gp_Dir,gp_Vec,gp_Ax2,gp_Trsf
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'
CACHE={}
def bounds(s):
 k=id(s)
 if k not in CACHE:CACHE[k]=(s,oldbounds(s))
 return CACHE[k][1]
def main(tag,source,wiretag,finite_source):
 global CI
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in D['part_references'].values());src=ROOT/'validation/integrated'/source;r=json.loads((src/'cases.json').read_text())[0];c=json.loads((src/'carrier.json').read_text());f=json.loads((src/'finite_cable_field.json').read_text());CI=np.array(f['guide_center_mm']);design.CI=CI;data,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(data[0][1][-1]);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);d=end-R@np.array([50.4,0,-95]);nom=route(0)['P'];R0=Ry(np.arctan2(*np.array(D['route']['t'])[[0,2]])-route(0)['b']);wm=json.loads((ROOT/'cad/exports'/wiretag/'summary.json').read_text());eta=wm['rotor_angle_rad'];ffpath=ROOT/'validation/integrated'/finite_source/('field.json' if (ROOT/'validation/integrated'/finite_source/'field.json').exists() else 'finite_cable_field.json');ff=json.loads(ffpath.read_text());f['guide_force_N']=(-np.array(next(a for a in ff['contacts'] if a['name']=='guide')['force_on_cable_N'])).tolist();rr=Ry(eta);posed={};der={};moving=[];rotor=[];sw=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE')
 for k,source_ref in D['part_references'].items():
  p=read(REPO/source_ref['path']);i=2 if k.startswith(sw) else 1 if k=='F0_SWIVEL_SLEEVE' else 0 if k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')) else None
  if i is not None:
   rot=np.array(c['rotations'][i])@(R0.T if i==2 else np.eye(3));center=np.array(c['centers_mm'][i]);trans=center-rot@nom;p=tr(p,rot,trans);moving.append(k);der[k]=dict(source=source_ref,rotation=rot.tolist(),translation_mm=trans.tolist(),old_material_frame_to_new_nominal_correction=R0.T.tolist() if i==2 else None)
  elif k.startswith('F0_TERMINAL'):p=tr(p,R,d);moving.append(k);der[k]=dict(source=source_ref,rotation=R.tolist(),translation_mm=d.tolist())
  elif k.startswith(('F0_STOCK_HUB','F0_SET_SCREW','F0_SPOOL','F0_DRUM')):p=tr(p,rr,CD-rr@CD);rotor.append(k);der[k]=dict(source=source_ref,rotation=rr.tolist(),translation_mm=(CD-rr@CD).tolist())
  elif k=='F0_GUIDE_UP_UM000047':
   shift=CI-np.array([19.,0.,-6.]);p=translate(p,*shift);der[k]=dict(source=source_ref,translation_mm=shift.tolist(),representation='actual nominal bore/axle radial seating from same-command coupled contrast')
  else:der[k]=dict(source=source_ref,representation='unchanged nominal pose; no elastic host solution')
  posed[k]=p
 pet=sectors(dict(n=r['mesh'],state=r['state']));rail=sectors(dict(n=r['mesh'],state=r['state']),True)[:-1];mirror=gp_Trsf();mirror.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,1,0)));other=[BRepBuilderAPI_Transform(x,mirror,True).Shape() for x in rail];posed['F0_SKIN']=compound(pet)
 for k in ['F0_RAIL_L','F0_RAIL_R']:
  cap=tr(BRepAlgoAPI_Common(read(REPO/D['part_references'][k]['path']),box(50.2,-14,-100,.4,28,5)).Shape(),R,d);positive=np.mean(np.array(D['part_bounds_mm'][k])[[1,4]])>0;posed[k]=compound((rail if positive else other)+[cap]);der[k].update(representation='conservative deformed arc sectors; not smoothmanufacturing solid')
 der['F0_SKIN'].update(representation='conservative deformed arc sectors; not smoothmanufacturing solid')
 E=np.array(f['E_mm']);posed['F0_TENDON_WIRE']=read(REPO/wm['complete_wire']['path']);export(posed['F0_TENDON_WIRE'],out/'ACTUAL_GUIDED_WIRE');der['F0_TENDON_WIRE']=dict(actual_loaded_CAD=ref(out/'ACTUAL_GUIDED_WIRE.step'),source_model=ref(ffpath),wire_interpolation=ref(ROOT/'cad/exports'/wiretag/'summary.json'),actual_spatial_finitebending=True,source_EA_EI_unqualified=True)

 shaftregion=cyl(2,(0,-8.8,20),10,(0,1,0));motor=read(REPO/D['part_references']['F0_MICRO_MOTOR']['path']);shaft=BRepAlgoAPI_Common(motor,shaftregion).Shape();posed['F0_MICRO_MOTOR']=compound([cut(motor,shaftregion),tr(shaft,rr,CD-rr@CD)]);rotor.append('F0_MICRO_MOTOR')
 poly=BRepBuilderAPI_MakePolygon()
 for x,y in [(28,-np.sqrt(3)*28),(28,np.sqrt(3)*28),(-56,0)]:poly.Add(gp_Pnt(x,y,-120))
 poly.Close();obj=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,100)).Shape();export(obj,out/'TEST_OBJECT')
 # Actual initial nominal guide route changes are included in every loaded query;
 # static-static parent pairs remain their separate source evidence.
 selected=set(moving+rotor+['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TENDON_WIRE','PRODUCT_MOUNT']+[k for k in posed if k.startswith('F0_GUIDE')]);hits=[];queries=[]
 def check(a,sa,b,sb):
  stop()
  if overlap(bounds(sa),bounds(sb)):
   v=common(sa,sb);queries.append(dict(a=a,b=b,common_mm3=v))
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 for a,b in itertools.combinations(posed,2):
  if a in selected or b in selected:check(a,posed[a],b,posed[b])
 for k,s in posed.items():check(k,s,'OBJECT',obj)
 expected=np.array(c['centers_mm'][2])+np.array(c['rotations'][2])@R0.T@(np.array(D['route']['E'])-nom);exit_error=float(abs(expected-E).max());L=D['finished_cable_length_mm'];wirev=volume(posed['F0_TENDON_WIRE']);guideF=np.array(f['guide_force_N']);T=r['tension_N'];beam=dict(guide_force_N=guideF.tolist(),resultant_N=float(np.linalg.norm(guideF)),pressure_string_N_mm=T/RI,catalogue_dynamic_N=150.,installed_capacity_margin=None,assumed_symmetric_cheek_force_N=(guideF/2).tolist(),nominal_axle_radial_clearance_mm=.4,source_branch_all_checks=all(r['checks'].values()),not_actual_complete_product_load=True)
 for label,keys in [('ACTUAL_PRODUCT',D['product_parts_ids']),('TEST_FIXTURE',D['fixture_parts_ids'])]:
  w=STEPControl_Writer();assert w.Transfer(compound([posed[k] for k in keys]),STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(out/(label+'.step')))==IFSelect_RetDone
 dump(out/'loaded_definition.json',dict(candidate=ref(cp),part_derivation=der,parts=107,product_parts=D['product_parts_ids'],fixture_parts=D['fixture_parts_ids'],rod_source=ref(src/'cases.json'),carrier_source=ref(src/'carrier.json'),product_CAD=ref(out/'ACTUAL_PRODUCT.step'),fixture_CAD=ref(out/'TEST_FIXTURE.step'),guide_model=ref(ffpath),whole_system_release=False));dump(out/'exact_queries.json',queries);dump(out/'guide_loads.json',beam)
 checks=dict(all107_source_identity=True,all_shapes_valid=all(BRepCheck_Analyzer(s).IsValid() for s in posed.values()),new_nominal_to_loaded_exit_matches=exit_error<1e-9,actual_loaded_pairs_clear=not hits,actual_guide_bore_seated=abs(np.linalg.norm(CI-[19.,0.,-6.])-.4)<1e-9,wire_single_valid=BRepCheck_Analyzer(posed['F0_TENDON_WIRE']).IsValid() and solid_count(posed['F0_TENDON_WIRE'])==1,wire_fixed_length_volume=abs(wirev/(np.pi*.25**2*L)-1)<1e-6,source_complete_product_equilibrium=False,original_command=abs(eta-f['rotor_angle_rad'])<1e-12)
 dump(out/'summary.json',dict(status='ACTUAL107PART_FINITE_BENDING_GUIDE_PRODUCT89_FIXTURE18_SAME_POSE_GEOMETRY_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),checks={k:bool(v) for k,v in checks.items()},source=ref(src/'summary.json'),loaded_definition=ref(out/'loaded_definition.json'),guide_loads=ref(out/'guide_loads.json'),exact_queries=len(queries),intersections=hits,wire_volume_mm3=wirev,wire_length_mm=L,exit_error_mm=exit_error,actual_loaded_CAD=[ref(out/(k+ext)) for k in ['ACTUAL_PRODUCT','TEST_FIXTURE','ACTUAL_GUIDED_WIRE','TEST_OBJECT'] for ext in (['.step'] if k in ['ACTUAL_PRODUCT','TEST_FIXTURE'] else ['.step','.stl'])],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual entire107part candidate derived from new source identities;89product18fixture separated. Conservative PET/Rail sectors, rigid hardware and masslessgeometric cable are explicit.','Idealguide load is conditional on localrod branch; source failed domain/contact checks prohibit use as actual operating demand until corrected. No finitebending/sourceEA/EI/physicalbearing/drag/stroke/current/protection/energy/strength/Stage1 or all22PASS.','All required actual moving/guide/rotor/flex/object/wholewire pairs queried with original1e-8mm3. Parent static-static nominal evidence remains separate. No continuousCCD or real service torque/device qualification.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},hits=hits,guide=beam,queries=len(queries))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
