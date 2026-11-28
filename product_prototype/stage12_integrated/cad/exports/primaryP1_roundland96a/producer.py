"""Actual P1 Terminal convex contact rounds, not pressure/strength certification."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from primary_standard_root76h import write
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp
from OCP.TopAbs import TopAbs_EDGE,TopAbs_FACE
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.BRepCheck import BRepCheck_Analyzer
from primary_islands92c import stop
TASK='goal_primary_gusset92a_finite_contact_land_CAD_and_objective_load_path96'
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};name='F0_TERMINAL_FRONT';original=S[name];mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(original,TopAbs_EDGE,mp);fil=BRepFilletAPI_MakeFillet(original);edges=[]
 for i in range(1,mp.Extent()+1):
  ed=TopoDS.Edge_s(mp.FindKey(i));b=bounds(ed)
  pet=abs(b[0]-49)<1e-8 and abs(b[3]-49)<1e-8 and abs(b[2]+84)<1e-8 and abs(b[5]+84)<1e-8
  guard=abs(b[0]-28)<1e-8 and abs(b[3]-28)<1e-8 and abs(b[2]+104)<1e-8 and abs(b[5]+104)<1e-8
  if pet or guard:fil.Add(.5,ed);edges.append(dict(role='PET' if pet else 'Guard',old_edge_bounds_mm=b,radius_mm=.5))
 assert len(edges)==4;fil.Build();assert fil.IsDone();export(canonical(fil.Shape()),out/name);S[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(S[name],TopAbs_FACE,mp);rounds=[]
 for i in range(1,mp.Extent()+1):
  face=TopoDS.Face_s(mp.FindKey(i));a=BRepAdaptor_Surface(face)
  if a.GetType()==GeomAbs_Cylinder and abs(a.Cylinder().Radius()-.5)<1e-8:
   c=a.Cylinder();p=c.Location();v=c.Axis().Direction();rounds.append(dict(radius_mm=c.Radius(),axis_origin_mm=[p.X(),p.Y(),p.Z()],axis_direction=[v.X(),v.Y(),v.Z()],bounds_mm=bounds(face),angular_span_rad=a.LastUParameter()-a.FirstUParameter()))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']==name:row.update(STEP=refs[name],interface='Same splitFront and gussets with FOUR actual convex R0.5mm contact rounds: PET axes X48.5/Z-84.5, Guard X28.5/Z-103.5, along original Y lands. Subtractive contour machining candidate, not a cylindrical insert or source-rated contact. Capture, bore, countersink, nut paths unchanged. PET contact moves on real quarter circle; old sharp-edge elastic operators invalid.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,actual_four_quarter_cylinders=len(rounds)==4 and all(abs(q['angular_span_rad']-1.5707963267948966)<1e-8 for q in rounds),strict_subtractive_subset=abs(common(original,S[name])-volume(S[name]))<1e-7 and volume(original)>volume(S[name])+1e-8,unchanged101=sum(refs[k]==r for k,r in old['part_references'].items())==101)
 source=ROOT.parent/'stage1_manufacturing/config/RECEIVER_CUTTER_SOURCE.json';dump(out/'manufacturing_scope.json',dict(existing_cutter_source=ref(source),retained_material_and_standard_parts_source=ref(REPO/old['BOM']['path']),radius_mm=.5,radius_basis='Engineering contact geometry choice, not a manufacturer radius rating. Convex contour may be generated in multiple passes with existing R.35 ball tool; .5 is NOT copied from cutter radius.',process='Separate splitFront before assembly; finish both PET upper and Guard lower edges with 3D contour; inspect R and Y runout. No purchase.',unverified=['Complete tool/holder/access sweep, tolerance, surface finish, corner runout, fixture and actual shop process','Material minimum properties/certified stock, contact pressure, wear and PET creep','Finite radius regularizes XZ sharp corner only; Y land-end loading can remain singular. No Hertz/pressure/stress PASS.']))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(name+e)) for e in ['.step','.stl']],changed=[dict(part_ID=name,STEP=refs[name],STL=ref(out/(name+'.stl')))],unchanged_part_STEP_count=101,contact_rounds=rounds,old_contact_edges=edges,removed_volume_mm3=volume(original)-volume(S[name]),manufacturing_scope=ref(out/'manufacturing_scope.json'),checks={k:bool(v) for k,v in checks.items()},interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_R05_CONTACT_ROUND_DESIGN_NOT_RELEASE',design_change='ONE102partP1 same84product18fixture: four finite convexR.5contactrounds on actualsplitFront, retain source-backeddrive/cartridge/gussets/positivecapture/PETslide/3Finger/jamming. Oldsharpcontactoperators invalid, no strength or pressure credit.',limitations=['Same material/source assumptions. Rounded XZ surface still has finite Y ends; no bounded pressure guarantee.','ChangedCAD requires new volume mesh/curvedsurface force/torque/virtualwork trace and elastic feedback. Historical sharpmesh/time/energy results not applicable as PASS.','All22systemgates UNQUALIFIED; no Stage3.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,removed_mm3=d['removed_volume_mm3'],rounds=rounds,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
