"""Actual P1 billet Front flat seat and catalogue M3x12 cap screws.
No retrofit filling process, vendor CAD, installed preload or locking claim.
"""
import sys,json,shutil,itertools,math
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
from primary_standard_root76h import write
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import box,read,cyl,fuse,cut,canonical,export,bounds,overlap,common,solid_count,volume,translate
from mechanisms_stage1 import hex_axis
from build_stage1 import compound
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_flatseat108a/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(ref(REPO/r['path'])==r for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};before=S['F0_TERMINAL_FRONT'];backbefore=S['F0_TERMINAL_BACK'];front=before;back=backbefore;changed=['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']
 def rounded(x,y,z,L,w,h,r):
  q=fuse(box(x,y-w/2+r,z-h/2,L,w-2*r,h),box(x,y-w/2,z-h/2+r,L,w,h-2*r))
  for yy in [y-w/2+r,y+w/2-r]:
   for zz in [z-h/2+r,z+h/2-r]:q=fuse(q,cyl(r,(x,yy,zz),L,(1,0,0)))
  return canonical(q)
 keys=[]
 for y in [-12.5,12.5]:
  male=rounded(50.4,y,-85.,.9,1.,1.2,.25)
  pocket=rounded(50.49,y,-85.,.91,1.1,1.3,.30)
  front=fuse(front,male);back=cut(back,pocket)
  keys.append(dict(center_Y_mm=y,center_Z_mm=-85.,split_X_mm=50.5,male_tip_X_mm=51.3,pocket_end_X_mm=51.4,male_width_Y_mm=1.,male_height_Z_mm=1.2,male_corner_radius_mm=.25,pocket_width_Y_mm=1.1,pocket_height_Z_mm=1.3,pocket_corner_radius_mm=.30,lateral_clearance_per_side_mm=.05,axial_end_clearance_mm=.1,minimum_pad_edge_ligament_mm=.35,pocket_tool_diameter_mm=.6,male_engaged_length_mm=.8,minimum_Back_rear_wall_mm=2.6,manufacturing='New billet Front integral rounded keys and Back axial blind rounded pockets; .6mm endmill nominal envelope, corner radius .30; process/tolerance not qualified'))
 S['F0_TERMINAL_FRONT']=canonical(front);S['F0_TERMINAL_BACK']=canonical(back)
 for k in changed:export(S[k],out/k);S[k]=read(out/(k+'.step'));refs[k]=ref(out/(k+'.step'))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 seats=[];insertion=[];tools=[]
 for y in [-9.5,9.5]:
  bolt='F0_TERMINAL_FLUSH_BOLT_'+str(y);nut='F0_TERMINAL_FLUSH_NUT_'+str(y)
  headfaces=common_faces(S[bolt],S['F0_TERMINAL_FRONT'],0,47.2);nfaces=common_faces(S[nut],S['F0_TERMINAL_BACK'],0,54.)
  ha=sum(surface_moment(f)[0] for f in headfaces);na=sum(surface_moment(f)[0] for f in nfaces)
  seats.append(dict(y_mm=y,head_seat_X_mm=47.2,head_area_mm2=ha,head_analytic_annulus_mm2=math.pi*(2.75**2-1.7**2),head_bearing_inner_outer_r_mm=[1.7,2.75],nut_seat_X_mm=54.,nut_area_mm2=na,grip_mm=6.8,nominal_nut_height_mm=2.4,nominal_major_envelope_engagement_mm=2.4,nominal_tip_projection_mm=2.8,effective_thread_engagement_mm=None,installed_preload_N=None,locking_equivalence=False))
  for k,direction in [(bolt,-1),(nut,1)]:
   for shift in [.05,.5,1.5,3,6,12,20]:
    s=translate(S[k],direction*shift,0,0);conf=[]
    for n,t in S.items():
     if n in [bolt,nut]:continue
     if overlap(bounds(s),bb[n]):
      v=common(s,t)
      if v>1e-8:conf.append(dict(part=n,common_mm3=v))
    insertion.append(dict(part=k,withdrawal_X_mm=direction*shift,conflicts=conf))
  # Straight nominal hex key from socket mouth; outer service envelope on nut.
  # No actual commercial wrench selected, so access is explicitly conditional.
  for name,s in [('2.5AF_key',hex_axis((24.2,y,-88),(1,0,0),2.5,21.3)),('nut_socket_OD8',cut(cyl(4,(54.05,y,-88),20,(1,0,0)),cyl(3.3,(54.,y,-88),2.5,(1,0,0))))]:
   conf=[]
   for n,t in S.items():
    if n in [bolt,nut]:continue
    if overlap(bounds(s),bb[n]):
     v=common(s,t)
     if v>1e-8:conf.append(dict(part=n,common_mm3=v))
   tools.append(dict(y_mm=y,name=name,conflicts=conf,scope='Required nominal service envelope only, not selected tool or tolerance/torque qualification'))
 backwithdraw=[]
 for shift in [.01,.05,.2,.5,.8,1.,2.,5.]:
  moved=translate(S['F0_TERMINAL_BACK'],shift,0,0);conf=[]
  for k,other in S.items():
   if k=='F0_TERMINAL_BACK' or k.startswith(('F0_TERMINAL_FLUSH_BOLT','F0_TERMINAL_FLUSH_NUT')):continue
   if overlap(bounds(moved),bb[k]):
    v=common(moved,other)
    if v>1e-8:conf.append(dict(part=k,common_mm3=v))
  backwithdraw.append(dict(Back_withdrawal_X_mm=shift,conflicts=conf))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  k=row['part_ID'];row['STEP']=refs[k]
  if k in changed:row.update(interface='New billet integral rounded Front shear keys / Back axial pockets at Y+/-12.5 Z-85; .05 lateral/.1 end clearance; no preload/friction or nominal zero-gap shear tie.',material='Conditional original6061 intent; minimum/process/tolerance unqualified')
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(keyed_Back_axial_withdrawal=all(not q['conflicts'] for q in backwithdraw),all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pairs_clear=not hits,unchanged100=sum(refs[k]==r for k,r in old['part_references'].items())==100,finite_flat_annuli=all(abs(q['head_area_mm2']-q['head_analytic_annulus_mm2'])<1e-8 for q in seats),positive_nut_seats=all(q['nut_area_mm2']>0 for q in seats),sampled_fastener_withdrawal_clear=all(not q['conflicts'] for q in insertion),required_nominal_tools_clear=all(not q['conflicts'] for q in tools))
 d=dict(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),task_id=TASK,primary_id='P1',parts=102,product_parts=84,test_fixture_parts=18,part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID=k,STEP=refs[k],STL=ref(out/(k+'.stl'))) for k in changed],changed_CAD_files=[ref(out/(k+ext)) for k in changed for ext in ['.step','.stl']],unchanged_part_STEP_count=100,checks={k:bool(v) for k,v in checks.items()},interferences=hits,exact_pair_queries=queries,standard_stacks=seats,insertion=insertion,tools=tools,Back_withdrawal=backwithdraw,front_billet_material_delta_mm3=dict(added=volume(cut(S['F0_TERMINAL_FRONT'],before)),removed=volume(cut(before,S['F0_TERMINAL_FRONT'])),net=volume(S['F0_TERMINAL_FRONT'])-volume(before)),key_geometry=keys,Back_billet_removed_mm3=volume(cut(backbefore,S['F0_TERMINAL_BACK'])),source_review=ref(ROOT/'models/standard_drive/primary_flatseat_sources108/reviewed.json'),design_change='ONE same102part P1: newbillet integral rounded Front shear keys / finite Back blind pockets on actual top split pads; positive lateral clearance .05mm, end .1mm. Existing standard fasteners/loadpath/cartridge/PETslide/3Finger/jamming preserved; no nominal tie or preload claim.',status='ACTUAL_P1_FLATSEAT_DESIGN_CHECKED_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_P1_FLATSEAT_DESIGN_FAIL',newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Nominal catalogue screw envelope, not supplier exact BRep or thread/strength certificate. Original plainhexnut is NOT captive or selflocking; installed retention remains an independent blocker.','Discrete withdrawal and tool envelopes are necessary access checks, not continuous assembly/torque/tolerance proof.','No arbitrary spinfix/shear tie/infinite bearing surface. Flat seat eliminates cone wedging only, not full nonlinear contact or product equilibrium.','Source materials/finishedcable/actualmass/preload/protectedpeak/duty/fullstroke/mesh1percent/time.1percent/history/globalenergy/Stage1/final3Finger/all22 remain unqualified.'])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,seats=seats,tools=tools)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
