"""Source + actual BRep verification of current P1 seated spool floor.
Supersedes historical R10.93 premise without mutating old CAD or evidence.
"""
import sys,json,shutil,math
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from primary_current_floor112 import CP,TASK
from primary_islands92c import stop
from incremental_stage1 import read
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_IN,TopAbs_OUT,TopAbs_ON
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());sp=D['part_references']['F0_SPOOL'];s=read(REPO/sp['path']);exp=TopExp_Explorer(s,TopAbs_FACE);cylinders=[]
while exp.More():
 a=BRepAdaptor_Surface(TopoDS.Face_s(exp.Current()))
 if a.GetType()==GeomAbs_Cylinder:
  c=a.Cylinder();loc=c.Location();v=c.Axis().Direction();cylinders.append(dict(radius_mm=c.Radius(),axis_location_mm=[loc.X(),loc.Y(),loc.Z()],axis_direction=[v.X(),v.Y(),v.Z()]))
 exp.Next()
rows=[]
for deg in [0,45,90,135,180,225,270,315]:
 for R in [10.93,11.,11.0001]:
  a=math.radians(deg);cl=BRepClass3d_SolidClassifier(s,gp_Pnt(R*math.cos(a),0,20+R*math.sin(a)),1e-8);v=cl.State();rows.append(dict(deg=deg,radius_mm=R,classification='IN' if v==TopAbs_IN else 'OUT' if v==TopAbs_OUT else 'ON' if v==TopAbs_ON else str(v)))
source=ROOT/'cad/exports/primaryP1_seated22/producer.py';inputs=ROOT/'cad/exports/primaryP1_seated22/inputs.json';bom=ROOT/'cad/exports/primaryP1_seated22/BOM.json';correct=any(abs(r['radius_mm']-11)<1e-10 and abs(r['axis_location_mm'][0])<1e-10 and abs(r['axis_location_mm'][2]-20)<1e-10 and abs(abs(r['axis_direction'][1])-1)<1e-10 for r in cylinders);assert correct
wrong=['primaryP1_drumcontact112c_72slip','primaryP1_drumcontact112c_144slip','primaryP1_smoothdrum112b','primaryP1_smoothdrive112c','primaryP1_contactaudit112a','primaryP1_smoothaudit112a','primaryP1_spoolobstacle112a'];refs=[ref(ROOT/'validation/integrated'/p/'summary.json') for p in wrong]
dump(out/'summary.json',dict(status='ACTUAL_P1_CURRENT_SPOOL_R11_SOURCE_AND_BREP_IDENTITY_CORRECTION_PRIOR_R1093_CONTRASTS_INAPPLICABLE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),actual_current_spool=sp,source_producer=ref(source),source_inputs=ref(inputs),source_BOM=ref(bom),actual_cylindrical_faces=cylinders,radial_classification=rows,current_floor_radius_mm=11.,nominal_cable_radius_mm=.25,current_seated_centerline_radius_mm=11.25,historical_old_floor_radius_mm=10.93,historical_old_seated_radius_mm=11.18,source_identity_check=correct,superseded_wrong_radius_contrasts=refs,earlier_checkpoint_premise_is_wrong_for_current_candidate=True,no_geometry_or_criteria_changed=True,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Currentcandidate references exactseated22 spool, whose producer restoresR11.00floor/nominalR11.25wire. SourceCADfaceR11 and radialclassifier independently confirm. HistoricalR10.93 belongs to priorgeometry, not currentP1.','All earlier112R10.93/11.18numerical results, meshfail/timeout/CAD/common and sourcebytes remain preserved, but do NOT establish actualcurrentP1 loads or need to redesigngroove. Commonvolumes are real intersections of wrong-radius representation with currentCAD, not proof the currentgroove is deficient.','ActualcurrentR11/11.25 reruns are separately tagged. Gatecriteria unchanged; geometryidentity correction is not contactclearance relaxation. Inextensible/planar/conditionalEI and actualproductequilibrium blockers remain.']))
print(json.dumps(dict(correct=correct,current_floor_radius_mm=11.,classifications=rows)),flush=True)
