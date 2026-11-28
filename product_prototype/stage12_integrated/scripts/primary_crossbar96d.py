"""Actual P1 Terminal convex contact rounds, not pressure/strength certification."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,fuse,canonical,export,bounds,overlap,common,solid_count,volume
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
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_roundland96a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};name='F0_TERMINAL_FRONT';original=S[name];bar=cyl(.5,(48.5,-7.3,-84.5),14.6,(0,1,0));baroverlap=common(original,bar);assert baroverlap>1e-8;export(canonical(fuse(original,bar)),out/name);S[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));rounds=[];edges=[];mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(S[name],TopAbs_FACE,mp)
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
  if row['part_ID']==name:row.update(STEP=refs[name],interface='Same splitFront with continuous integral DIAMETER1mm cylindrical PET crossbar, Y-7.3..7.3 axisX48.5/Z-84.5, joining original two ears with positive overlap2.513mm3. GuardR.5 retained. Same-stock CNC contour/undercut accessibility and slenderbar strength unqualified. Slidingcontact not clamped. No inserted or purchasedshaft.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,entire_actual_continuous_bar_present=abs(common(bar,S[name])-volume(bar))<1e-7,actual_cylinder_faces_enumerated=len(rounds)>=3,original_front_subset=abs(common(original,S[name])-volume(original))<1e-7 and volume(S[name])>volume(original)+1e-8,positive_bridge_connections=baroverlap>1e-8,unchanged101=sum(refs[k]==r for k,r in old['part_references'].items())==101)
 source=ROOT.parent/'stage1_manufacturing/config/RECEIVER_CUTTER_SOURCE.json';dump(out/'manufacturing_scope.json',dict(existing_cutter_source=ref(source),retained_material_and_standard_parts_source=ref(REPO/old['BOM']['path']),radius_mm=.5,radius_basis='Integral diameter1mm bar is engineering geometry from same source-stock Front, not a rated standard shaft. Continuous span removes unsupported central11.4mm gap; actual strength/finish/toolaccess unqualified.',process='Separate splitFront before assembly; contour cylindrical integral crossbar and Guardrounds from same stock, inspect underside tool/holder approach and tolerances. No purchase.',unverified=['Complete tool/holder/access sweep, tolerance, surface finish, corner runout, fixture and actual shop process','Material minimum properties/certified stock, contact pressure, wear and PET creep','Continuousbar provides full PET width support and shifts bar Y ends beyond local loaded width. TaperedPETedge pressure remains unresolved. No Hertz/pressure/stress PASS.']))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(name+e)) for e in ['.step','.stl']],changed=[dict(part_ID=name,STEP=refs[name],STL=ref(out/(name+'.stl')))],unchanged_part_STEP_count=101,contact_rounds=rounds,old_contact_edges=edges,added_volume_mm3=volume(S[name])-volume(original),bridge_volume_mm3=volume(bar),positive_bridge_overlap_mm3=baroverlap,continuous_PET_bar=dict(axis_XZ_mm=[48.5,-84.5],radius_mm=.5,Y_mm=[-7.3,7.3],free_span_mm=11.4),manufacturing_scope=ref(out/'manufacturing_scope.json'),checks={k:bool(v) for k,v in checks.items()},interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_CONTINUOUS_INTEGRAL_PET_BAR_DESIGN_NOT_RELEASE',design_change='ONE102partP1 same84product18fixture: integraldiameter1PETbar joins same twoears across central11.4mm, retainsroundedGuards,sourcebackeddrive/cartridge/gussets/capture/PETslide/3Finger/jamming. Continuoussupport removes twodisconnected innerlandingedges; oldsharpoperators invalid, no pressure/strength credit.',limitations=['Same material/source assumptions. ContinuousPETbar has finite Y ends outside localPETwidth; no bounded pressure guarantee.','ChangedCAD requires new volume mesh/curvedsurface force/torque/virtualwork trace and elastic feedback. Historical sharpmesh/time/energy results not applicable as PASS.','All22systemgates UNQUALIFIED; no Stage3.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,added_mm3=d['added_volume_mm3'],rounds=rounds,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
