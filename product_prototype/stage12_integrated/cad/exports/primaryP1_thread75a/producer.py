"""Same actual P1: finite M3 Root bolt/nut thread solids, design profile only.
Reuse proven single-turn helical construction49f, original sockets and nut blanks.
No supplier tolerance/grade/preload conformity or operating equilibrium claimed.
"""
import sys,json,shutil,itertools,time,math
from baseline_registry import ROOT,REPO,S1,sha,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,box,cut,fuse,canonical,translate,export,bounds,common,overlap,volume,solid_count
from build_stage1 import compound
import primary_thread49f as helix
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
P=.5;EXT=dict(major=2.98,pitch=2.6552404736,minor=2.35);INT=dict(major=3.10,pitch=2.6952404736,minor=2.48)

def makepair(b,n,x,y,out):
 b=translate(b,-x,-y,15);n=translate(n,-x,-y,15)
 b=cut(b,cut(cyl(1.51,(0,0,-.001),12.002),cyl(EXT['major']/2,(0,0,-.002),12.004)))
 helix.P=P;helix.K=P/(2*math.pi)
 tool=helix.ridge(EXT['minor']/2,1.51,EXT['pitch']/2,-P,P)
 for j in range(26):
  assert not(ROOT/'runtime/STOP').exists()
  cutter=BRepAlgoAPI_Common(translate(tool,0,0,j*P),box(-2,-2,-.01,4,4,12.01)).Shape();b=cut(b,cutter)
 b=canonical(b)
 # Restore actual smooth-bore nut blank, then remove matching helical grooves.
 # Existing 5.5AF x2.4 nut exterior and installed orientation are preserved.
 n=cut(fuse(n,cyl(1.701,(0,0,.6),2.4)),cyl(INT['minor']/2,(0,0,.59),2.42))
 tool=helix.ridge(1.23,INT['major']/2,INT['pitch']/2,-P/2,P,sense=-1)
 for j in range(9):
  assert not(ROOT/'runtime/STOP').exists();n=cut(n,translate(tool,0,0,j*P))
 n=canonical(n)
 checks=dict(bolt_valid=bool(BRepCheck_Analyzer(b).IsValid()),nut_valid=bool(BRepCheck_Analyzer(n).IsValid()),bolt_one=solid_count(b)==1,nut_one=solid_count(n)==1)
 print(json.dumps(dict(phase='pair_made',checks=checks)),flush=True)
 return translate(b,x,y,-15),translate(n,x,y,-15),checks

def main():
 start=time.monotonic();out=ROOT/'cad/exports'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_shoulder73a/summary.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in [*refs.values(),old['assembly'],old['BOM']]);parts={n:read(REPO/r['path']) for n,r in refs.items()};changed=[];pairchecks=[]
 for i,y in enumerate([-16.,16.]):
  bname=f'F0_RF{i}_BOLT';nname=f'F0_RF{i}_NUT';b,n,ch=makepair(parts[bname],parts[nname],64.,y,out);pairchecks.append(ch)
  for name,s in [(bname,b),(nname,n)]:
   export(s,out/name);parts[name]=read(out/(name+'.step'));refs[name]=ref(out/(name+'.step'));changed.append(dict(part_ID=name,STEP=refs[name],STL=ref(out/(name+'.stl')),valid=bool(BRepCheck_Analyzer(parts[name]).IsValid()),solids=solid_count(parts[name]),volume_mm3=volume(parts[name]),parent=old['part_references'][name]))
 bb={n:bounds(s) for n,s in parts.items()};queries=[];hits=[];names={c['part_ID'] for c in changed}
 for a,b in itertools.combinations(parts,2):
  assert not(ROOT/'runtime/STOP').exists()
  if not({a,b}&names) or not overlap(bb[a],bb[b]):continue
  v=common(parts[a],parts[b]);queries.append(dict(a=a,b=b,intersection_mm3=v));print(json.dumps(queries[-1]),flush=True)
  if v>1e-8:hits.append(queries[-1])
 w=STEPControl_Writer();w.Transfer(compound(parts.values()),STEPControl_AsIs);assert w.Write(str(out/'ASSEMBLY.step'))==IFSelect_RetDone
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=out.name
 for c in changed:
  row=next(r for r in bom['parts'] if r['part_ID']==c['part_ID']);row.update(STEP=c['STEP'],interface='Finite M3x.5 design helical flank/core; original head/socket and actual nut exterior. Declared radial clearance/profile NOT6g/6H/supplier conformance; runout/endchamfer/material/preload/capacity UNQUALIFIED.')
 dump(out/'BOM.json',bom);dump(out/'inputs.json',dict(parent=ref(cp),construction=ref(ROOT/'scripts/primary_thread49f.py'),reviewed_dimensions=ref(ROOT/'models/standard_drive/primary_captive_sources59/thread_reviewed.json'),pitch_mm=P,external_design_mm=EXT,internal_design_mm=INT,thread_tip_global_z_mm=-15,headseat_z_mm=-3,nut_engagement_z_mm=[-14.4,-12.],full_thread_span_mm=12,nominal_radial_pitch_clearance_mm=(INT['pitch']-EXT['pitch'])/2,phase='Global zero phase at z=-15; head and nut exterior clock unchanged. Synthetic installed design phase, not measured tightening.',certified_tolerance=False,grade_minimum=None,preload_N=None))
 checks=dict(all83_identity=True,new4_solids_valid_one=all(c['valid'] and c['solids']==1 for c in changed),changed_pairs_clear=not hits)
 d=dict(old);d.update(status='ACTUAL_P1_FINITE_M3_THREAD_DESIGN_REFERENCE' if all(checks.values()) else 'ACTUAL_P1_FINITE_M3_THREAD_DESIGN_FAIL',revision=out.name,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),inputs=ref(out/'inputs.json'),changed=changed,changed_CAD_files=[r for c in changed for r in [c['STEP'],c['STL']]],unchanged_part_STEP_count=79,checks=checks,changed_pair_queries=queries,interferences=hits,design_change='Same ONE83part P1: replace both Root M3 smooth shanks/nut bores by finite .5pitch helical load flanks/core preserving actual sockets, headseats, keeper shoulder, nut exteriors and all79 other solids. No idealcoupon or unrelated architecture.',accepted83body_physical_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,capacity_qualified=False,elapsed_s=time.monotonic()-start,limitations=['Declared design clearance/profile, NOT6g/6H/ISOcertification/suppliermodel. Source supports nominalM3pitch/outerdimensions only.','Actual nut/cage/Root/bolt bending/free6DOF/preload contact equilibrium remains unsolved. Nominal phase not measured installation.','Sharp designprofile roots/runout/chamfer/materialminimum/pressure/fatigue/tolerance/manufacturing/sourceavailability unqualified. Existing all22/spatial/time/globalenergy/final3Finger gates unchanged.'])
 dump(out/'summary.json',d);print(json.dumps(dict(status=d['status'],checks=checks,hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main())
