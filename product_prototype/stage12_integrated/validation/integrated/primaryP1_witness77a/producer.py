"""Independent actual90body .1mm key takeup CAD rejection/witness audit.
Necessary pose only; no compliant contact, fastener equilibrium or fixity.
"""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds,overlap,common,solid_count
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN,TopAbs_ON
from OCP.gp import gp_Pnt

def inside(s,p):return BRepClass3d_SolidClassifier(s,gp_Pnt(*p),1e-8).State()==TopAbs_IN

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'summary.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());parts={n:read(REPO/r['path']) for n,r in d['part_references'].items()};fixture=[n for n in parts if n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE'];product=[n for n in parts if n not in fixture];posed={n:translate(s,.1,0,0) if n in product else s for n,s in parts.items()};bb={n:bounds(s) for n,s in posed.items()};queries=[]
 for n,m in itertools.product(product,fixture):
  assert not(ROOT/'runtime/STOP').exists()
  if overlap(bb[n],bb[m]):queries.append(dict(pair=[n,m],intersection_mm3=common(posed[n],posed[m])))
 hits=[r for r in queries if r['intersection_mm3']>1e-8];w=[];eps=.001;M=posed['PRODUCT_MOUNT'];F=posed['BENCH_SUPPORT']
 for x,y in d['key_centres_xy_mm']:
  p=[x+4.1,y,-21.5];w.append(dict(point_mm=p,product_inside_minus_normal=inside(M,[p[0]-eps,p[1],p[2]]),fixture_inside_plus_normal=inside(F,[p[0]+eps,p[1],p[2]]),product_outside_plus_normal=not inside(M,[p[0]+eps,p[1],p[2]]),fixture_outside_minus_normal=not inside(F,[p[0]-eps,p[1],p[2]]),centred_product_has_gap_at_seated_point=not inside(parts['PRODUCT_MOUNT'],[p[0]-eps,p[1],p[2]])))
 face=[]
 for x in [-32,30,92]:
  for y in [-53,40]:face.append(dict(point_mm=[x,y,-20],product_above=inside(M,[x,y,-20+eps]),fixture_below=inside(F,[x,y,-20-eps])))
 checks=dict(posed90body_cross_interface_no_interference=not hits,key_opposing_material_witnesses=all(all(v for k,v in r.items() if k!='point_mm') for r in w),face_material_witnesses=all(r['product_above'] and r['fixture_below'] for r in face))
 dump(out/'summary.json',dict(status='ACTUAL90_P1_KEY_TAKEUP_CAD_WITNESSES_COMPLETE_NOT_EQUILIBRIUM' if all(checks.values()) else 'ACTUAL90_P1_KEY_TAKEUP_CAD_FAIL',candidate=ref(cp),producer=ref(out/'producer.py'),parts=len(parts),product_parts=len(product),test_fixture_parts=len(fixture),shift_mm=[.1,0,0],checks=checks,key_witnesses=w,face_witnesses=face,queries=queries,interferences=hits,tolerance_mm=1e-8,material_probe_mm=eps,intersection_limit_mm3=1e-8,all_part_hashes_verified=True,accepted_physical_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Necessary nominalrigid90bodypose only; no elastic deformation or source-minimum strength.','AllM5bolt/nut members translate together within .25mmradialclearance; no rigidbolt throughfixednut pose. No M5bending/contactpressure/locking/preload solved.','Connectors supply hypotheticalaxialforce only. No friction,ultimatehostfixednodes,materialallowables or globalenergy certification.']))
 print(json.dumps(dict(checks=checks,hits=hits)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
