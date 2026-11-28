"""Same P1 actual outboard Terminal gussets; preserve original sliding and guard faces.
Finite triangular ribs connect existing relocated guards to Uland, not a coupon.
"""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,fuse,canonical,export,bounds,overlap,common,solid_count,volume
from build_stage1 import compound
from primary_standard_root76h import write
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt,gp_Vec
from OCP.BRepCheck import BRepCheck_Analyzer
TASK='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92'
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_slideclear91d/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};name='F0_TERMINAL_FRONT';original=S[name];front=original;ribs=[]
 for side,y in [('L',-9.7),('R',7.5)]:
  poly=BRepBuilderAPI_MakePolygon()
  for x,z in [(32,-100),(49,-100),(49,-91)]:poly.Add(gp_Pnt(x,y,z))
  poly.Close();rib=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,2.2,0)).Shape();ribs.append(dict(side=side,Y_mm=[y,y+2.2],triangle_XZ_mm=[[32,-100],[49,-100],[49,-91]],rib_volume_mm3=volume(rib),positive_overlap_old_mm3=common(rib,original)));front=fuse(front,rib)
 export(canonical(front),out/name);S[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']==name:row.update(STEP=refs[name],interface='Two actual triangular outboard gussets X32..49/Z-100..-91/Y+-[7.5,9.7] join guards to Uland. Original X28 guard faces and central sliding passage retained. Material/process/notch/elastic capacity and manufacturing remain unqualified.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,positive_rib_connections=all(r['positive_overlap_old_mm3']>1e-8 for r in ribs),original_front_subset=abs(common(original,S[name])-volume(original))<1e-7,unchanged101=sum(refs[k]==r for k,r in old['part_references'].items())==101)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(name+e)) for e in ['.step','.stl']],changed=[dict(part_ID=name,STEP=refs[name],STL=ref(out/(name+'.stl')))],unchanged_part_STEP_count=101,actual_gussets=ribs,front_volume_change_mm3=volume(S[name])-volume(original),checks=checks,interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_FINITE_OUTBOARD_GUSSET_DESIGN_NOT_RELEASE',design_change='Same102partP1 actual finiteoutboardtriangularribs connectrelocatedguards to Uland; originalX28contactfaces,splitcapture,centralPETpassage/sourceparts/cartridge/3Finger/jamming retained. No equivalent stiffness or oldstresscredit.',limitations=['New rib corners/3D stiffness/material/process/Stage1 and mass require validation. No source allowable or fullbody load capacity.','All22systemgates remain UNQUALIFIED; same conditional loadedmodel requires independent physical BRep/force and compliance feedback.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,added_mm3=d['front_volume_change_mm3'],ribs=ribs,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
