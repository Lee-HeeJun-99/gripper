"""Independent STEP and full 90-part intersection audit for P1 standard clamp."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,box,cut,common,volume,bounds,overlap,solid_count,translate
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_standardclamp89b/definition.json';D=json.loads(cp.read_text());P=json.loads((REPO/D['parent']['path']).read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());S={k:read(REPO/r['path']) for k,r in D['part_references'].items()};old=read(REPO/P['part_references']['BENCH_SUPPORT']['path']);new=S['BENCH_SUPPORT'];removed=cut(old,new);added=cut(new,old);same=[k for k in S if D['part_references'][k]==P['part_references'][k]];rows=[]
 for i,(x,y) in enumerate(D['mount_ports_xy_mm']):
  b=bounds(S[f'MOUNT_BOLT_{i}']);n=bounds(S[f'MOUNT_NUT_{i}']);head=sum(surface_moment(f)[0] for f in common_faces(S[f'MOUNT_BOLT_{i}'],S['PRODUCT_MOUNT'],2,-12));nut=sum(surface_moment(f)[0] for f in common_faces(S[f'MOUNT_NUT_{i}'],new,2,-26));oldnut=sum(surface_moment(f)[0] for f in common_faces(S[f'MOUNT_NUT_{i}'],old,2,-26));rows.append(dict(i=i,bolt_tip_z_mm=b[2],bolt_head_top_z_mm=b[5],nut_tail_z_mm=n[2],tip_projection_mm=n[2]-b[2],head_seat_mm2=head,nut_seat_mm2=nut,old_fixture_same_nut_seat_mm2=oldnut,underhead_length_mm=-12-b[2],nut_metal_height_source_mm=4.4,nut_overall_envelope_mm=6.3,effective_thread_engagement_mm=None))
 def facearea(a,b,axis,v):return sum(surface_moment(f)[0] for f in common_faces(a,b,axis,v))
 top_before=facearea(S['PRODUCT_MOUNT'],old,2,-20);top_after=facearea(S['PRODUCT_MOUNT'],new,2,-20);keybefore=[];keyafter=[]
 for x,y in D['key_centres_xy_mm']:
  keybefore.append(facearea(translate(S['PRODUCT_MOUNT'],.1,0,0),old,0,x+4.1));keyafter.append(facearea(translate(S['PRODUCT_MOUNT'],.1,0,0),new,0,x+4.1))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  assert not(ROOT/'runtime/STOP').exists()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],volume_mm3=v,interpretation='Raw actual intersection; no new blanket exemption or physical acceptance.'))
 dump(out/'raw_intersections.json',hits);dump(out/'standard_stacks.json',rows)
 checks=dict(all90_actual_input_hashes=True,all90_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),all90_assembly_solids=solid_count(read(REPO/D['assembly']['path']))==90,exactly81_unchanged=len(same)==81,no_fixture_added_material=volume(added)<1e-8,service_cut_below_nut_seat=bounds(removed)[5]<-26,original_land_area_preserved=abs(top_before-top_after)<1e-8,original_key_areas_preserved=max(abs(a-b) for a,b in zip(keybefore,keyafter))<1e-8,all_four_nut_seats_preserved=all(abs(r['nut_seat_mm2']-r['old_fixture_same_nut_seat_mm2'])<1e-8 for r in rows),nominal25mm_and_4_7mm_projection=all(abs(r['underhead_length_mm']-25)<1e-5 and abs(r['tip_projection_mm']-4.7)<1e-5 for r in rows))
 dump(out/'summary.json',dict(status='ACTUAL_90_PART_STEP_STANDARD_STACK_AND_SERVICE_CUT_AUDIT_NOT_RELEASE',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),checks=checks,unchanged_parts=same,removed_fixture_volume_mm3=volume(removed),removed_fixture_bounds_mm=bounds(removed),land_before_after_mm2=[top_before,top_after],key_before_after_mm2=[keybefore,keyafter],stack_rows=ref(out/'standard_stacks.json'),all_pair_queries=queries,raw_intersections=ref(out/'raw_intersections.json'),raw_intersection_count=len(hits),whole_assembly_interference_qualified=False,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Full allpair raw intersections saved for physical interpretation; valid solids/count/changedpair checks do not qualify all assembly interactions.','Standard packages omit threads/chamfers/nylon: nominal projections only. Source tolerances, effective thread flank length, preload and actual locking remain unqualified.','Underside service material removal requires fresh fixture structural validation; land/key/seat geometric identity alone gives no strength credit.']))
 print(json.dumps(dict(checks=checks,removed_mm3=volume(removed),hits=hits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
