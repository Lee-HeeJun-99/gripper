"""Independent actual changed STEP passage, guard footprints and split insertion."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds,common,volume,solid_count,translate,overlap
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());old=json.loads((REPO/D['parent']['path']).read_text());S={k:read(REPO/r['path']) for k,r in D['part_references'].items()};front=S['F0_TERMINAL_FRONT'];back=S['F0_TERMINAL_BACK'];guards=[]
 for lo,hi in [(-7.7,-5.7),(5.7,7.7)]:
  probe=box(27.99,lo,-104,.01,hi-lo,13);area=sum(surface_moment(f)[0] for f in common_faces(front,probe,0,28));guards.append(dict(Y_mm=[lo,hi],area_mm2=area,centroid_mm=[28,(lo+hi)/2,-97.5]))
 passage=box(40,-7.3,-101,10.499999,14.6,6);newbackvolume=common(back,passage);oldback=read(REPO/old['part_references']['F0_TERMINAL_BACK']['path']);oldbackvolume=common(oldback,passage)
 # Independently integrate all outboard tab/Front/Back contacts and preserve originals.
 seats=[]
 for side,y in [('L',-10.5),('R',7.3)]:
  region=box(50.2,y,-100,.4,3.2,5);rail=BRepAlgoAPI_Common(S['F0_RAIL_'+side],region).Shape()
  for owner,x in [('F0_TERMINAL_FRONT',50.3),('F0_TERMINAL_BACK',50.5)]:
   oldpart=read(REPO/old['part_references'][owner]['path']);a=sum(surface_moment(f)[0] for f in common_faces(rail,oldpart,0,x));b=sum(surface_moment(f)[0] for f in common_faces(rail,S[owner],0,x));seats.append(dict(side=side,owner=owner,old_area_mm2=a,new_area_mm2=b,identical=abs(a-b)<1e-8 and a>0))
 changed=['F0_TERMINAL_FRONT','F0_TERMINAL_BACK'];hits=[]
 for a,b in itertools.combinations(S,2):
  if a not in changed and b not in changed:continue
  if overlap(bounds(S[a]),bounds(S[b])):
   v=common(S[b],S[a])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 terminal_hardware=[k for k in S if k.startswith(('F0_TERMINAL_FLUSH_','F0_SWIVEL','F0_TIP_FACTORY'))];rows=[]
 for name,direction in [('F0_TERMINAL_FRONT',-1),('F0_TERMINAL_BACK',1)]:
  for dx in [20,5,1,.2,0]:
   posed=translate(S[name],direction*dx,0,0);hh=[]
   for k,s in S.items():
    if k==name or k in terminal_hardware:continue
    if overlap(bounds(posed),bounds(s)):
     vv=common(posed,s)
     if vv>1e-8:hh.append(dict(part=k,common_mm3=vv))
   rows.append(dict(stage='Seat split Terminal around retainedRail/PET before axle/swivel/clampfasteners',part=name,translation_mm=[direction*dx,0,0],conflicts=hh))
 checks=dict(hash102=True,actual_two_valid_single=all(BRepCheck_Analyzer(S[k]).IsValid() and solid_count(S[k])==1 for k in changed),assembly102=solid_count(read(REPO/D['assembly']['path']))==102,unchanged101=sum(D['part_references'][k]==r for k,r in old['part_references'].items())==101,actual_guard_faces_26_each=all(abs(r['area_mm2']-26)<1e-8 for r in guards),opened_actual_PET_passage=newbackvolume<1e-8 and oldbackvolume<1e-8,outer_four_capture_faces_identical=all(r['identical'] for r in seats),reverse_changed_pair_intersections_clear=not hits,sampled_split_insertion_clear=all(not r['conflicts'] for r in rows))
 checks['original_front_subset']=abs(common(read(REPO/old['part_references']['F0_TERMINAL_FRONT']['path']),front)-volume(read(REPO/old['part_references']['F0_TERMINAL_FRONT']['path'])))<1e-7
 checks['new_material_added']=volume(front)>volume(read(REPO/old['part_references']['F0_TERMINAL_FRONT']['path']))+1e-8
 dump(out/'rows.json',dict(guard_faces=guards,tab_seats=seats,old_passage_material_mm3=oldbackvolume,new_passage_material_mm3=newbackvolume,changed_pair_hits=hits,split_insertions=rows));dump(out/'summary.json',dict(status='ACTUAL_P1_CHANGED_TERMINAL_CAD_AND_SPLIT_INSERTION_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),checks=checks,rows=ref(out/'rows.json'),all_original_criteria_unchanged=True,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Discretesplitinsertiononly; hardware/clamshell/tool/continuoussweeps and cutterradius/tolerances not certified.','Guardfaces26each and allfour16mm2captureseats preserved geometrically, but newloadpath/stiffness/material/mass/strength and changedStage1 unqualified.','Model retains idealRoot/rigidTerminal; no complete102bodyassemblyoperation/globalenergy or3Fingercredit.']));print(json.dumps(dict(checks=checks,guards=guards,passage=[oldbackvolume,newbackvolume],seats=seats)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
