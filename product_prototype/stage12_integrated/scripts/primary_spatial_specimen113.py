"""Reviewable whole P1 loaded product and fixture CAD, distinct logical BOMs.
Same physical representation as fresh exact assembly audit, refined actual spatial wire at same mechanical equilibrium; no new equilibrium.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_drum_contact112c import CP
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
from primary_module_design import tr,Ry,route
from primary_carrier_cad110 import tilt
from primary_tabs_independent80 import independent,sectors
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,bounds,volume
from build_stage1 import compound
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.gp import gp_Trsf,gp_Ax2,gp_Pnt,gp_Dir
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());src=ROOT/'validation/integrated/primaryP1_spatialrod112a';r=json.loads((src/'cases.json').read_text())[0];c=json.loads((src/'carrier.json').read_text());builtpath=ROOT/'cad/exports/primaryP1_spatialwire113a/summary.json';b=json.loads(builtpath.read_text());data,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(data[0][1][-1]);end=np.array([data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000]);d=end-R@np.array([50.4,0,-95]);nom=route(0)['P'];posed={};derivation={};C=np.array([0,0,20]);rr=np.array(b['rotor_R']);moving=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE')
for k,source in D['part_references'].items():
 stop();p=read(REPO/source['path']);i=2 if k.startswith(moving) else 1 if k=='F0_SWIVEL_SLEEVE' else 0 if k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')) else None
 if i is not None:
  rot=np.array(c['rotations'][i]);center=np.array(c['centers_mm'][i]);p=tr(p,rot,center-rot@nom);derivation[k]=dict(source=source,rotation=rot.tolist(),translation_mm=(center-rot@nom).tolist())
 elif k.startswith('F0_TERMINAL'):
  p=tr(p,R,d);derivation[k]=dict(source=source,rotation=R.tolist(),translation_mm=d.tolist())
 elif k.startswith(('F0_STOCK_HUB','F0_SET_SCREW','F0_SPOOL','F0_DRUM')):
  p=tr(p,rr,C-rr@C);derivation[k]=dict(source=source,rotation=rr.tolist(),translation_mm=(C-rr@C).tolist())
 else:derivation[k]=dict(source=source,representation='same nominal rigid pose as exact assembly; no elastic Frame deformation certificate')
 posed[k]=p
pet=sectors(dict(n=r['mesh'],state=r['state']));rail=sectors(dict(n=r['mesh'],state=r['state']),True)[:-1];mirror=gp_Trsf();mirror.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(0,1,0)));other=[BRepBuilderAPI_Transform(x,mirror,True).Shape() for x in rail]
posed['F0_SKIN']=compound(pet)
for k in ['F0_RAIL_L','F0_RAIL_R']:
 cap=tr(BRepAlgoAPI_Common(read(REPO/D['part_references'][k]['path']),box(50.2,-14,-100,.4,28,5)).Shape(),R,d);positive=np.mean(np.array(D['part_bounds_mm'][k])[[1,4]])>0;posed[k]=compound((rail if positive else other)+[cap])
for k in ['F0_SKIN','F0_RAIL_L','F0_RAIL_R']:derivation[k].update(representation='same conservative circular-arc sectors and exact terminal capture cuts as111 loaded assembly, not a new smooth physicalsolid',rod_source=ref(src/'cases.json'))
posed['F0_TENDON_WIRE']=read(REPO/b['complete_wire']['path']);derivation['F0_TENDON_WIRE']=dict(actual_loaded_CAD=b['complete_wire'],finite_field=b['finite_field'],unprovided_drum_departure_clamp=False,actual_spatial_contact_solved=True,interpolation_must_be_independently_checked=True)
shaftregion=cyl(2,(0,-8.8,20),10,(0,1,0));motor=read(REPO/D['part_references']['F0_MICRO_MOTOR']['path']);shaft=BRepAlgoAPI_Common(motor,shaftregion).Shape();posed['F0_MICRO_MOTOR']=compound([cut(motor,shaftregion),tr(shaft,rr,C-rr@C)]);derivation['F0_MICRO_MOTOR'].update(shaft_rotation=rr.tolist(),casing_fixed=True)
roles={r['part_ID']:r['role'] for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts']};product=[k for k in posed if roles[k]=='product'];fixture=[k for k in posed if roles[k]!='product'];assert len(product)==84 and len(fixture)==18
for label,parts in [('ACTUAL_PRODUCT',product),('TEST_FIXTURE',fixture)]:
 shape=compound([posed[k] for k in parts]);writer=STEPControl_Writer();assert writer.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone;assert writer.Write(str(out/(label+'.step')))==IFSelect_RetDone
checks=dict(all102_source_identities=True,logical_product84=len(product)==84,logical_fixture18=len(fixture)==18,all_derived_shapes_valid=all(BRepCheck_Analyzer(v).IsValid() for v in posed.values()))
dump(out/'loaded_definition.json',dict(primary_nominal_candidate=ref(CP),nominal_part_references=D['part_references'],parts=102,product_parts=product,fixture_parts=fixture,product_CAD=ref(out/'ACTUAL_PRODUCT.step'),fixture_CAD=ref(out/'TEST_FIXTURE.step'),pose_source=ref(src/'carrier.json'),rod_source=ref(src/'cases.json'),part_derivation=derivation,checks=checks,whole_system_release=False))
dump(out/'summary.json',dict(status='ACTUAL102PART_P1_LOADED_PRODUCT84_AND_FIXTURE18_CAD_PACK_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),loaded_definition=ref(out/'loaded_definition.json'),actual_loaded_CAD=[ref(out/'ACTUAL_PRODUCT.step'),ref(out/'TEST_FIXTURE.step')],logical_product_parts=84,logical_fixture_parts=18,checks=checks,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Reviewable whole sameP1 product and fixture are separate CAD/BOM groups; no testfixture tripled into product. Export only, no new equilibrium or nominalpart redesign.','Uses currentR11floor/R11.25centerline wholecontactcable, sourceidentityverifiedseated22; new112commandcoupledplanarrod/14DOFcarrier; actualspatialwholecable force/all3moments already coupled at thispose. Refinedwire113a passes original interpolationlength/defaultvolume tests; full3DFrame/Root elasticfeedback missing. No full3Delastic/continuousstroke qualification.','Logical84product parts include compoundPET/Railsectors and separated motor shaft/casing representations; not84newmanufacturable singlesolids.','WholeproductSTEP is actualloaded CAD for review, NOT release; original102sourceparts/BOM and all failures preserved.']))
print(checks,flush=True)
