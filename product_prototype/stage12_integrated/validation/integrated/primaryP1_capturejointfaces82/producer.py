"""Actual same90part standardjoint/loadpath finite commonface audit."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_anchor_contact38 import common_faces,surface_moment

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());parts={n:read(REPO/r['path']) for n,r in d['part_references'].items()};defs=[]
 for i in range(2):defs.extend([(f'RF{i}_headseat',f'F0_RF{i}_BOLT','F0_ROOT_BACK',-3),(f'RF{i}_nutseat',f'F0_RF{i}_NUT','PRODUCT_MOUNT',-12)])
 defs.extend([('Root_Mount_land','F0_ROOT_BACK','PRODUCT_MOUNT',-7),('Mount_fixture_face','PRODUCT_MOUNT','BENCH_SUPPORT',-20),('fixture_externalplate_face','BENCH_SUPPORT','EXTERNAL_BENCH_PLATE',-130)])
 for i in range(4):defs.extend([(f'M5_{i}_headseat',f'MOUNT_BOLT_{i}','PRODUCT_MOUNT',-12),(f'M5_{i}_nutseat',f'MOUNT_NUT_{i}','BENCH_SUPPORT',-26),(f'bench{i}_headseat',f'BENCH_THROUGH_BOLT_{i}','BENCH_SUPPORT',-124),(f'bench{i}_nutseat',f'BENCH_THROUGH_NUT_{i}','EXTERNAL_BENCH_PLATE',-138)])
 rows=[]
 for label,a,b,z in defs:
  assert not(ROOT/'runtime/STOP').exists();fs=common_faces(parts[a],parts[b],2,z);rr=[]
  for f in fs:
   ar,c,cov=surface_moment(f);rr.append(dict(area_mm2=float(ar),centroid_mm=c.tolist(),bounds_mm=bounds(f)))
  rows.append(dict(label=label,part_pair=[a,b],z_mm=z,finite_patches=rr,total_area_mm2=sum(r['area_mm2'] for r in rr)))
 root=ROOT/'validation/integrated/primaryP1_rootconnector77/summary.json';r=json.loads(root.read_text());axial=r['max_additional_axial_N'];metrics=[dict(label=q['label'],minimum_possible_peak_pressure_from_branch_MPa=axial/q['total_area_mm2'],scope='Lowerboundonpeakpressureforoneconditionalaxialallocation,NOTactualuniformpressureorcapacitymargin') for q in rows if q['label'].startswith('RF') and q['total_area_mm2']>0]
 checks=dict(all90hashes=True,all23finite_seats_positive=all(q['total_area_mm2']>1e-8 for q in rows),exact_seat_count=len(rows)==23)
 dump(out/'summary.json',dict(status='ACTUAL90_FINITE_ROOT_MOUNT_FIXTURE_SEATS_COMPLETE_NOT_RELEASE' if all(checks.values()) else 'ACTUAL90_FINITE_SEAT_AUDIT_FAIL',task_id='goal_primary_standard76h_root_joint_mount_stiffness77',candidate_reference=ref(cp),producer=ref(out/'producer.py'),conditional_root_result=ref(root),checks=checks,parts=90,finite_seat_pairs=len(rows),rows=rows,conditional_axial_pressure_lowerbounds=metrics,nominal_grip_mm=9,nominal_projection_mm=3,nominal_projection_pitches=6,effective_metal_engagement_mm=None,actual_peak_pressure_MPa=None,accepted_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['ExactnominalBRepcommonfaces doNOTprovetolerance/preload/contactpressures orlocking/strength.','Crown/nylon/threadunmodeled;4mmnutheightisNOT4mmmetalengagement. Catalogmetalhexheight2mmnotcertifiedeffectivefulllength.','1percentmesh/.1percenttime/source-minimum/globalenergy/physicalhost remainunqualified.']))
 print(json.dumps(dict(checks=checks,areas=[(r['label'],r['total_area_mm2']) for r in rows])));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
