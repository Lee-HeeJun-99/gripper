"""Same P1 actual ground fixture window for the declared finite object.
Preserves guard and standard product; no inherited fixture stiffness certificate.
"""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cut,fuse,box,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from primary_standard_root76h import write
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt,gp_Vec
import math

def main(tag):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_guard79c/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/q['path'])==q['SHA256'] for q in refs.values());parts={k:read(REPO/q['path']) for k,q in refs.items()};ancestor=parts['BENCH_SUPPORT']
 poly=BRepBuilderAPI_MakePolygon()
 for x,y in [(30,-30*math.sqrt(3)),(30,30*math.sqrt(3)),(-60,0)]:poly.Add(gp_Pnt(x,y,-122))
 poly.Close();tool=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,104)).Shape();fixture=cut(ancestor,tool)
 # Outer U bridge routes force around the window and reconnects the isolatedleftMountseat.
 # It stays below product seating and outside the2mm-expanded object prism.
 for x,y,z,dx,dy,dz in [(-36,43.5,-32,8,20.5,10),(-36,56,-32,132,8,10),(88,43.5,-32,8,20.5,10)]:fixture=fuse(fixture,box(x,y,z,dx,dy,dz))
 fixture=canonical(fixture);export(fixture,out/'BENCH_SUPPORT');parts['BENCH_SUPPORT']=read(out/'BENCH_SUPPORT.step');refs['BENCH_SUPPORT']=ref(out/'BENCH_SUPPORT.step');bb={k:bounds(s) for k,s in parts.items()};queries=[]
 for k,s in parts.items():
  if k=='BENCH_SUPPORT':continue
  if overlap(bb[k],bb['BENCH_SUPPORT']):queries.append(dict(other=k,common_mm3=common(parts['BENCH_SUPPORT'],s)))
 hits=[q for q in queries if q['common_mm3']>1e-8];interfaces=[]
 targets=[('Mount_fixture_face','PRODUCT_MOUNT',-20),('fixture_externalplate_face','EXTERNAL_BENCH_PLATE',-130)]+[(f'M5_{i}_nutseat',f'MOUNT_NUT_{i}',-26) for i in range(4)]+[(f'bench{i}_headseat',f'BENCH_THROUGH_BOLT_{i}',-124) for i in range(4)]
 for label,k,z in targets:
  vals=[]
  for s in [ancestor,parts['BENCH_SUPPORT']]:vals.append(sum(surface_moment(f)[0] for f in common_faces(s,parts[k],2,z)))
  interfaces.append(dict(label=label,z_mm=z,original_area_mm2=float(vals[0]),new_area_mm2=float(vals[1]),same_area=bool(abs(vals[0]-vals[1])<1e-6),positive=bool(vals[1]>1e-8)))
 write(compound(parts.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']=='BENCH_SUPPORT':row.update(STEP=refs['BENCH_SUPPORT'],interface='Finite triangular through-accesswindow apothem30mm,z-122..-18mm.10finiteMount/host/fastener seatpairs inspected. Fixturestiffness/strength and machiningaccess UNQUALIFIED.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in parts.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group);rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None,material_minimum_MPa=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 checks=dict(new_fixture_valid_single=bool(BRepCheck_Analyzer(parts['BENCH_SUPPORT']).IsValid() and solid_count(parts['BENCH_SUPPORT'])==1),retained90assembly=solid_count(read(out/'ASSEMBLY.step'))==90,changed_pairs_clear=not hits,all10_interfaces_positive=all(q['positive'] for q in interfaces),all10_interface_areas_preserved=all(q['same_area'] for q in interfaces),finite_window_clear=common(parts['BENCH_SUPPORT'],tool)<1e-8)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID='BENCH_SUPPORT',STEP=refs['BENCH_SUPPORT'],STL=ref(out/'BENCH_SUPPORT.stl'))],changed_CAD_files=[refs['BENCH_SUPPORT'],ref(out/'BENCH_SUPPORT.stl')],checks=checks,interferences=hits,changed_pair_queries=queries,finite_interface_comparison=interfaces,removed_fixture_volume_mm3=volume(ancestor)-volume(parts['BENCH_SUPPORT']),unchanged_part_STEP_count=89,design_change='SameP1guard79c contactTerminalretained. Actualsingle-body fixture accesswindow clears declared apothem28mm finiteobject with2mm planeoffset and2mm verticalmargin, preserves measuredfiniteMount/standardfastener/hostseats. OuterUbridge x[-36,96],y56..64,z-32..-22 and two8mm sideconnections physicallyreconnectleftseat aroundwindow. No newfixity or stiffness claim.',status='P1_FIXTURE_WINDOW_LOCAL_GEOMETRY_PASS_NOT_RELEASE' if all(checks.values()) else 'P1_FIXTURE_WINDOW_DESIGN_FAIL',whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['All old fixtureFEM/gravity/compliance evidence is historical only after newwindow; fresh loadedmesh/hostbound required.','Nominal2mm objectclearance does not certify machining/toolreach/tolerance/stiffness/capacity or fullCCD.','Actual90body operatingequilibrium0;guard6mm2 roots/physicalfriction/positivebranch/internalcontact seams/mesh/time/globalenergy/protectedpeak/final3Finger open.'])
 dump(out/'summary.json',d);dump(out/'definition.json',d);print(json.dumps(dict(checks=checks,interfaces=interfaces,hits=hits)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
