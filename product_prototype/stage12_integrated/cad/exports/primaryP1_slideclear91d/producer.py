"""Same P1 actual back central sliding passage matching existing X50.5 wall.
Outboard tab seats remain exact. No strength or complete load-path credit.
"""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,fuse,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from primary_standard_root76h import write
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer

def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_indicator90a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};name='F0_TERMINAL_BACK';original=S[name];tool=box(40,-7.3,-101,10.5,14.6,6.00001);new=canonical(cut(original,tool));export(new,out/name);S[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));nv=volume(S[name]);ov=volume(original)
 front_old=S['F0_TERMINAL_FRONT'];front=front_old
 for y in [-5.5,3.5]:front=cut(front,box(27.9,y,-104,12.30001,2,13.00001))
 connections=[]
 for y in [-7.7,5.7]:
  connector=box(40,y,-100,9,2,5);connections.append(dict(y_mm=y,actual_existing_Uland_overlap_mm3=common(connector,front)));front=fuse(fuse(front,connector),box(28,y,-104,12.2,2,13))
 export(canonical(front),out/'F0_TERMINAL_FRONT');S['F0_TERMINAL_FRONT']=read(out/'F0_TERMINAL_FRONT.step');refs['F0_TERMINAL_FRONT']=ref(out/'F0_TERMINAL_FRONT.step');land=[]
 for side,y in [('L',-10.5),('R',7.3)]:
  region=box(49.9,y,-100,4.2,3.2,5);a=BRepAlgoAPI_Common(original,region).Shape();b=BRepAlgoAPI_Common(S[name],region).Shape();land.append(dict(side=side,original_mm3=volume(a),new_mm3=volume(b),common_mm3=common(a,b),identical=abs(volume(a)-volume(b))<1e-8 and abs(common(a,b)-volume(a))<1e-8))
 # Every actual Rail/Back shared face is inventoried; required outboard seats compared.
 seats=[]
 for side,y in [('L',-10.5),('R',7.3)]:
  region=box(50.49,y,-100,.02,3.2,5);rail=S['F0_RAIL_'+side];ar=[]
  for part in [original,S[name]]:
   aa=0.
   for face in common_faces(part,rail,0,50.5):aa+=surface_moment(BRepAlgoAPI_Common(face,region).Shape())[0]
   ar.append(aa)
  seats.append(dict(side=side,original_back_outboard_contact_area_mm2=ar[0],new_back_outboard_contact_area_mm2=ar[1],unchanged=abs(ar[0]-ar[1])<1e-8 and ar[0]>0))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']=='F0_TERMINAL_FRONT':row.update(STEP=refs['F0_TERMINAL_FRONT'],interface='Twin guardrails Y+-[5.7,7.7], same X28 contact faces and 13mm height, lower five-mm connectors to original Uland. Swivel bolt/nut clearances and strength unqualified until audited.')
  if row['part_ID']==name:row.update(STEP=refs[name],interface='Central open PET sliding relief to X50.5 at Y+-7.3,Z-101..-95; actual outer Rail seats unchanged. Process/toolradius/strength unqualified.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,positive_material_removal=ov>nv+1e-8,subset_old_actual_back=abs(common(original,S[name])-nv)<1e-8,outer_land_volumes_exact=all(r['identical'] for r in land),outer_rail_seat_areas_exact=all(r['unchanged'] for r in seats),positive_guard_Uland_connections=all(q['actual_existing_Uland_overlap_mm3']>1e-8 for q in connections),unchanged100=sum(refs[k]==r for k,r in old['part_references'].items())==100)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(k+e)) for k in [name,'F0_TERMINAL_FRONT'] for e in ['.step','.stl']],changed=[dict(part_ID=k,STEP=refs[k],STL=ref(out/(k+'.stl'))) for k in [name,'F0_TERMINAL_FRONT']],removed_back_volume_mm3=ov-nv,outer_land_identity=land,actual_back_rail_seats=seats,unchanged_part_STEP_count=100,guard_connections=connections,guard_contact_faces=dict(X_mm=28,Y_mm=[[-7.7,-5.7],[5.7,7.7]],Z_mm=[-104,-91],area_mm2_each=26),front_volume_change_mm3=volume(S['F0_TERMINAL_FRONT'])-volume(front_old),checks=checks,interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_BACK_CENTRAL_SLIDE_RELIEF_NOT_RELEASE',design_change='Same102partP1 actual Backrelief matchesexisting modelX50.5backwall; twin guardrails moved outward2.2mm with finite lowerconnectors to originalUland, retainactualX28contactheight and planar resultant but alter3Dloadpath/stiffness; outer3.2mmRailcapturelands and sourcebackaxle/fastenerfeatures retained. No strength equivalence inferred from face identity.',limitations=['Central passage realmaterial removal changes terminal stiffness and Stage1manufacturing. No prior strength/globalenergy/mesh/time credit.','Subsetproof preserves any previously clear unchangedpart insertionposition, not proof of complete assembly/CCD or new cutter radius/tolerance.','All22systemgates remain UNQUALIFIED; same conditional loadedmodel requires independent physical BRep/force on thiscandidate.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,removed_mm3=ov-nv,seats=seats,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
