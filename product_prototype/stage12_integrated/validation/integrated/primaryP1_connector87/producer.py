"""Actual P1 M5 finite seats and source dimensional reserve; no thread capacity."""
import json,sys,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds
from primary_anchor_contact38 import common_faces,surface_moment

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values())
 parts={k:read(REPO/d['part_references'][k]['path']) for k in ['PRODUCT_MOUNT','BENCH_SUPPORT']+[f'MOUNT_{kind}_{i}' for kind in ['BOLT','NUT'] for i in range(4)]}
 parts['PRODUCT_MOUNT']=translate(parts['PRODUCT_MOUNT'],.1,0,0);rows=[]
 for i in range(4):
  bolt=parts[f'MOUNT_BOLT_{i}'];nut=parts[f'MOUNT_NUT_{i}'];bb=bounds(bolt);nb=bounds(nut)
  head=[surface_moment(f) for f in common_faces(bolt,parts['PRODUCT_MOUNT'],2,-12)]
  lower=[surface_moment(f) for f in common_faces(nut,parts['BENCH_SUPPORT'],2,-26)]
  assert head and lower
  hs=sum(q[0] for q in head);ns=sum(q[0] for q in lower)
  headcent=sum(q[0]*q[1] for q in head)/hs;nutcent=sum(q[0]*q[1] for q in lower)/ns
  overlap=max(0,min(-12,nb[5])-max(bb[2],nb[2]));projection=nb[2]-bb[2]
  rows.append(dict(bolt_id=f'MOUNT_BOLT_{i}',nut_id=f'MOUNT_NUT_{i}',bolt=ref(REPO/d['part_references'][f'MOUNT_BOLT_{i}']['path']),nut=ref(REPO/d['part_references'][f'MOUNT_NUT_{i}']['path']),bolt_bounds_mm=bb,nut_bounds_mm=nb,head_seat_area_mm2=hs,head_seat_centroid_mm=headcent.tolist(),nut_seat_area_mm2=ns,nut_seat_centroid_mm=nutcent.tolist(),grip_mm=14,major_envelope_overlap_mm=overlap,nominal_tip_projection_mm=projection,nominal_nut_envelope_pitch_intervals=overlap/.8,actual_effective_thread_engagement_mm=None,actual_assembly_preload_N=None,actual_joint_stiffness_bounds_N_mm=None,capacity_qualified=False))
 sources=dict(review_date='2026-11-28',method='Primary supplier pages opened via web tool this cycle. No purchase/downloaded vendor CAD or certificate.',bolt=dict(url='https://www.accu.co.uk/metric-cap-head-screws/3854-SSCF-M5-20-A2',item='SSCF-M5-20-A2',dimensions_mm=dict(length=20,head_diameter=8.5,head_diameter_minus_tolerance=.22,head_height=5,head_height_minus_tolerance=.18,drive_depth=2.5,socket=4,pitch=.8),full_thread=True,material='A2 stainless; no property class assigned on opened specification',strength_minimum_MPa=None),nut=dict(url='https://www.pts-uk.com/products/nuts/hexagon-full-nuts-iso4032/metric-a4/a403205a4',item='A403205A4',source_description='A4-70 ISO4032',dimensions_mm=dict(AF_min=7.78,AF_max=8,height_min=4.4,height_max=4.7,pitch=.8),certificate_received=False),unresolved=['Thread flank/core geometry and end chamfers absent from smooth CAD envelopes','Bolt length tolerance, actual grip/process tolerances and end incomplete-thread lengths unbounded','A2 designation is not a bolt strength class; A4-70 nut label cannot assign bolt strength','Torque friction, tightening procedure, relaxation, locking and head/nut elastic compliance unqualified'])
 dump(out/'sources.json',sources);dump(out/'rows.json',rows)
 checks=dict(all90_input_hashes_unchanged=True,four_real_head_and_nut_seats=all(q['head_seat_area_mm2']>0 and q['nut_seat_area_mm2']>0 for q in rows),nominal_envelope_covers_nut=all(abs(q['major_envelope_overlap_mm']-4.7)<1e-5 for q in rows),nominal_tip_reserve_positive=all(q['nominal_tip_projection_mm']>0 for q in rows))
 dump(out/'summary.json',dict(status='ACTUAL_P1_M5_FINITE_SEAT_AND_NOMINAL_THREAD_ENVELOPE_AUDIT_NOT_CAPACITY',task_id='goal_primary_threadreserve84a_finite_seat_and_source_connector_closure87',candidate_reference=ref(cp),producer=ref(out/'producer.py'),rows=ref(out/'rows.json'),source_review=ref(out/'sources.json'),checks=checks,actual_changed_CAD=[],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual finite BRep seats after explicit .1mm key takeup; nominal geometric audit only.','Nut envelope overlap/pitch is not number of load-bearing threads. Smooth envelope thread exemption remains; no tie or frictionless cylinder capacity introduced.','14/28mm EAs/L and 0/100N rest-shortening are conditional references, not source-backed joint bounds.']))
 print(json.dumps(dict(checks=checks,rows=rows)),flush=True)
 return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
