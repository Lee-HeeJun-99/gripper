"""One P1 route revision: real integral fork, standard UP pulley and fasteners.
Nominal + previous loaded-pose geometry; no transferred operating equilibrium.
"""
import sys,json,shutil,math,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import Ry,tr,route
from primary_tabs_independent80 import independent,sectors
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,export,bounds,overlap,common,volume,solid_count,translate
from build_stage1 import fuse,compound
from mechanisms_stage1 import hex_axis
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus,BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Transform
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Circ,gp_Vec,gp_Trsf
from OCP.BRepCheck import BRepCheck_Analyzer
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
CI=np.array([19.,0.,-6.]);CD=np.array([0.,0.,20.]);RI=11.5;RD=11.25
SW=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE')
def routing(P,finished=None):
 d=P-CI;u=d[[0,2]]/np.linalg.norm(d[[0,2]]);k=RI/np.linalg.norm(d[[0,2]]);n=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);QA=CI+RI*np.array([n[0],0,n[1]]);t=(QA-P)/np.linalg.norm(QA-P);E=P+16*t;thetaA=math.atan2(n[1],n[0]);dd=(CD-CI)[[0,2]];u=dd/np.linalg.norm(dd);k=(RI-RD)/np.linalg.norm(dd);n=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);
 if n[1]<0:n=k*u-np.sqrt(1-k*k)*np.array([-u[1],u[0]])
 thetaB=math.atan2(n[1],n[0]);QB=CI+RI*np.array([n[0],0,n[1]]);QD=CD+RD*np.array([n[0],0,n[1]]);other=6+np.linalg.norm(QA-E)+RI*(thetaB-thetaA)+np.linalg.norm(QB-QD);start=np.pi/2 if finished is None else thetaB+(finished-other)/RD;eta=np.pi/2-start;L=other+RD*(start-thetaB)
 return dict(P=P,E=E,QA=QA,QB=QB,QD=QD,t=t,thetaA=thetaA,thetaB=thetaB,start=start,eta=eta,length=L,drum_wrap=RD*(start-thetaB),idler_wrap=RI*(thetaB-thetaA))
def wire(g):
 def arc(C,R,a,b):return BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(gp_Pnt(*(C+R*np.array([np.cos(a),0,np.sin(a)]))),gp_Pnt(*(C+R*np.array([np.cos((a+b)/2),0,np.sin((a+b)/2)]))),gp_Pnt(*(C+R*np.array([np.cos(b),0,np.sin(b)])))).Value()).Edge()
 rr=Ry(g['eta']);A=CD+rr@np.array([-6.,0,RD]);B=CD+rr@np.array([0.,0,RD]);mw=BRepBuilderAPI_MakeWire()
 for e in [BRepBuilderAPI_MakeEdge(gp_Pnt(*A),gp_Pnt(*B)).Edge(),arc(CD,RD,g['start'],g['thetaB']),BRepBuilderAPI_MakeEdge(gp_Pnt(*g['QD']),gp_Pnt(*g['QB'])).Edge(),arc(CI,RI,g['thetaB'],g['thetaA']),BRepBuilderAPI_MakeEdge(gp_Pnt(*g['QA']),gp_Pnt(*g['E'])).Edge()]:mw.Add(e)
 assert mw.IsDone();profile=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*A),gp_Dir(*(rr@np.array([1.,0,0])))),.25)).Edge()).Wire();pipe=BRepOffsetAPI_MakePipeShell(mw.Wire());pipe.SetMode(False);pipe.Add(profile,False,False);pipe.Build();assert pipe.IsDone() and pipe.MakeSolid();return pipe.Shape()
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');parent=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(parent.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());refs=dict(D['part_references']);parts={k:read(REPO/r['path']) for k,r in refs.items()};new={};g0=routing(route(0)['P']);L=g0['length'];beta=math.atan2(g0['t'][0],g0['t'][2]);rot=Ry(beta-route(0)['b']);P=route(0)['P']
 for k in parts:
  if k.startswith(SW):new[k]=tr(parts[k],rot,P-rot@P)
 # Integral double-shear fork grows from actual existing product Mount top beam.
 fork=[]
 for y in [-8.8,4.8]:
  cheek=fuse(box(12,y,-13,14,4,11),box(18,y,-3,12,4,38));cheek=cut(cheek,cyl(2.15,(19,y-.1,-6),4.2,(0,1,0)));fork.append(cheek)
 new['PRODUCT_MOUNT']=fuse(fuse(parts['PRODUCT_MOUNT'],fork[0]),fork[1])
 # UP UM000047 dimensional envelope. Internal ball/race shape is not published.
 pulley=cyl(13.5,(19,-3.2,-6),6.4,(0,1,0));groove=fuse(cut(cyl(14,(19,-.6,-6),1.2,(0,1,0)),cyl(11.85,(19,-.7,-6),1.4,(0,1,0))),BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(*CI),gp_Dir(0,1,0)),11.85,.6).Shape());pulley=cut(pulley,groove,cyl(2.4,(19,-3.3,-6),6.6,(0,1,0)))
 new['F0_GUIDE_UP_UM000047']=pulley
 # Source DIN912 M4x35,20mm thread: smooth15mm begins at underside y=-8.8.
 bolt=fuse(cyl(2,(19,-8.8,-6),35,(0,1,0)),cyl(3.5,(19,-12.8,-6),4,(0,1,0)));new['F0_GUIDE_AXLE_M4x35']=cut(bolt,hex_axis((19,-12.9,-6),(0,1,0),3,2.6))
 for y in [-4.8,4.0]:new['F0_GUIDE_WASHER_'+str(y)]=cut(cyl(4.5,(19,y,-6),.8,(0,1,0)),cyl(2.15,(19,y-.1,-6),1.,(0,1,0)))
 new['F0_GUIDE_NUT_M4']=cut(hex_axis((19,8.8,-6),(0,1,0),7,5),cyl(2,(19,8.7,-6),5.2,(0,1,0)))
 new['F0_TENDON_WIRE']=wire(g0)
 for k,s in new.items():export(s,out/k);parts[k]=s;refs[k]=ref(out/(k+'.step'))
 roles={r['part_ID']:r['role'] for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts']};roles.update({k:'product' for k in new if k not in roles});assert len(parts)==107
 bb={k:bounds(s) for k,s in parts.items()};hits=[];queries=0
 for a,b in itertools.combinations(parts,2):
  if a not in new and b not in new:continue
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(parts[a],parts[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 # Explicit assembly samples: pulley inserted from below before cable/object,
 # axle from-Y; other actual hardware remains. This is not continuous CCD.
 assembly=[]
 for name,offsets,axis in [('F0_GUIDE_UP_UM000047',[-45,-25,-10,-2,0],2),('F0_GUIDE_AXLE_M4x35',[-40,-20,-5,0],1)]:
  for v in offsets:
   shift=np.zeros(3);shift[axis]=v;s=translate(parts[name],*shift);conf=[]
   for k,p in parts.items():
    if k==name or k=='F0_TENDON_WIRE' or (name=='F0_GUIDE_UP_UM000047' and k.startswith(('F0_GUIDE_AXLE','F0_GUIDE_NUT','F0_GUIDE_WASHER'))):continue
    if overlap(bounds(s),bb[k]):
     z=common(s,p)
     if z>1e-8:conf.append(dict(part=k,common_mm3=z))
   assembly.append(dict(part=name,offset_mm=float(v),axis=axis,conflicts=conf))
 product=[k for k in parts if roles[k]=='product'];fixture=[k for k in parts if roles[k]!='product']
 from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
 from OCP.IFSelect import IFSelect_RetDone
 for name,keys in [('ACTUAL_PRODUCT',product),('TEST_FIXTURE',fixture)]:
  w=STEPControl_Writer();assert w.Transfer(compound([parts[k] for k in keys]),STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(out/(name+'.step')))==IFSelect_RetDone
 def serial(g):return {k:v.tolist() if isinstance(v,np.ndarray) else float(v) for k,v in g.items()}
 checks=dict(valid_new_solids=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in new.values()),integral_Mount_one_solid=solid_count(new['PRODUCT_MOUNT'])==1,nominal_changed_pairs_clear=not hits,assembly_samples_clear=all(not r['conflicts'] for r in assembly),wire_fixed_finished_length_volume=abs(volume(new['F0_TENDON_WIRE'])/(np.pi*.25**2*L)-1)<1e-6,source_groove_diameter_rule=22.2>=42*.52,source_drum_diameter_rule=22.0>=42*.52)
 meta=dict(revision=tag,parts=107,product_parts=89,test_fixture_parts=18,parent_candidate=ref(parent),part_references=refs,part_bounds_mm=bb,assembly={'product':ref(out/'ACTUAL_PRODUCT.step'),'fixture':ref(out/'TEST_FIXTURE.step')},route=serial(g0),finished_cable_length_mm=L,product_parts_ids=product,fixture_parts_ids=fixture,changed_parts=list(new),manufacturer_model='Nominal drawing-based standard envelopes, NOT vendor STEP. Internal bearing/washer inner-ring clamping and delivered shaft fit unresolved.',source_receipt=ref(ROOT/'validation/integrated/primary_cycle113_record/idler_source_review.json'),retained_functions=['same replaceable keyedRoot/cartridge','distal PET axial slide','3Finger mounting extension','future layer jamming'],whole_system_release=False)
 dump(out/'definition.json',meta);dump(out/'BOM.json',dict(parts=[dict(part_ID=k,role=roles[k],STEP=refs[k],source_part=('CarlStahlUM000047' if k=='F0_GUIDE_UP_UM000047' else 'VitalPartsHSC912-M4-35-A4' if k=='F0_GUIDE_AXLE_M4x35' else 'DIN125A-M4-A2' if 'GUIDE_WASHER' in k else 'DIN985-M4-A4' if k=='F0_GUIDE_NUT_M4' else None),manufacturing_status='UNQUALIFIED',changed=k in new) for k in parts],finished_cable_length_mm=L,nominal_only=True))
 meta.update(BOM=ref(out/'BOM.json'),producer=ref(out/'producer.py'),task_id=TASK,primary_id='P1',status='PRIMARY_DESIGN_NOT_RELEASE',changed_CAD_files=[ref(q) for q in sorted(out.iterdir()) if q.suffix in ['.step','.stl']],checks={k:bool(v) for k,v in checks.items()});dump(out/'definition.json',meta)
 dump(out/'summary.json',dict(status='ACTUAL_P1_INTEGRAL_GUIDE_FORK_AND_STANDARD_PULLEY_ROUTE_DESIGN_NOT_RELEASE',task_id=TASK,candidate_reference=ref(out/'definition.json'),parent_candidate=ref(parent),producer=ref(out/'producer.py'),actual_new_CAD=[ref(q) for q in sorted(out.iterdir()) if q.suffix in ['.step','.stl']],checks={k:bool(v) for k,v in checks.items()},nominal_intersections=hits,exact_changed_pair_queries=queries,assembly_samples=assembly,parts=107,product_parts=89,test_fixture_parts=18,finished_cable_length_mm=L,source_pose_transfer=False,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Real integral fork is part of actual productMount, not a fixed ideal coupon. Existing full Root/fixture interface remains source-preserved. Machining/access/stiffness/strength and Stage1 revalidation remain open.','New finished cable length is explicitly declared; prior124.046mm cable and its equilibrium/command calibration are NOT transferred. New route is a frictionless massless geometric contrast; finite bending/EA/pressure/friction/dynamic recoupling absent.','Standard pulley envelope includes nominal groove/bore/width, not actual internal bearing races.150N dynamic catalogue rating is not installed static/axial capacity, delivered tolerances, drag or life qualification.','M4 smooth journal within nominal4.8mm bore has radial takeup0.4mm; no hidden radial fixation or spinfix certified. Bolt preload/inner-ring grip, axial float, thread engagement/retention and exact catalog groove interpretation unqualified.','Nominal geometry samples do not certify actual loaded trajectory, continuous assembly/tool motion or all22system gates.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},hits=hits,finished_length=L)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
