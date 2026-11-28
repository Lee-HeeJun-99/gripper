"""Constructive source-ball toroidal relief on actual P1 bar/ears; no automatic fillet."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,cut,fuse,canonical,export,bounds,overlap,common,solid_count,volume,box
from build_stage1 import compound
from primary_standard_root76h import write
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepCheck import BRepCheck_Analyzer
from primary_islands92c import stop
TASK='goal_primary_crossbar96d_constructive_toolcompatible_ear_blend_and_objective_contact_coupling97'
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_crossbar96d/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(ref(REPO/r['path'])==r for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};name='F0_TERMINAL_FRONT';original=S[name];shape=original;tools=[]
 # Exact ball swept about bar axis. Inner tangent radius .5 preserves the whole
 # functional cylindrical support; this is subtractive ear-root runout, not fillet.
 for y in [-5.55,5.55]:
  stop();tool=BRepPrimAPI_MakeTorus(gp_Ax2(gp_Pnt(48.5,y,-84.5),gp_Dir(0,1,0)),.85,.35).Shape();tools.append(dict(y_mm=y,major_radius_mm=.85,minor_radius_mm=.35,removed_mm3=common(shape,tool)));shape=cut(shape,tool)
 built=volume(shape);export(canonical(shape),out/name);S[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));bar=cyl(.5,(48.5,-7.3,-84.5),14.6,(0,1,0));bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID']==name:row.update(STEP=refs[name],interface='Constructive R.35 swept-ball ear runout about original R.5 PET support; full diameter1mm bar retained. Ear stiffness/neck/shank access and strength require fresh verification; same stock/standard hardware.')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,entire_actual_continuous_bar_present=abs(common(bar,S[name])-volume(bar))<1e-7,STEP_volume_roundtrip=abs(built-volume(S[name]))<1e-6,subtractive_only=abs(common(original,S[name])-volume(S[name]))<1e-7,positive_actual_removal=volume(original)-volume(S[name])>1e-5,unchanged101=sum(refs[k]==r for k,r in old['part_references'].items())==101)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(name+e)) for e in ['.step','.stl']],changed=[dict(part_ID=name,STEP=refs[name],STL=ref(out/(name+'.stl')))],unchanged_part_STEP_count=101,constructive_relief=tools,removed_volume_mm3=volume(original)-volume(S[name]),checks={k:bool(v) for k,v in checks.items()},interferences=hits,exact_pair_queries=queries,status='ACTUAL_P1_CONSTRUCTIVE_TOROIDAL_EAR_RUNOUT_NOT_RELEASE',design_change='Actual same102part P1: subtract two R.35 swept-ball toroidal ear-root runouts tangent to full R.5bar. No automaticfillet, insertedshaft, idealcoupon or changedmaterial.',inherited_fields_are_historical=True,limitations=['Fresh BRep/assembly/tool/load checks required. Old mesh/operator not current strength evidence.','Toroidal ball sweep is source-sized constructive geometry, not CAM/holder/continuous approach certification.','All22systemgates UNQUALIFIED; no Stage3.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,removed_mm3=d['removed_volume_mm3'],hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
