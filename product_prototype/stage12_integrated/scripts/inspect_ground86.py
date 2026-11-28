import sys,json
from baseline_registry import ROOT,REPO,S1
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_motor_bearing_wrenches import faces
from primary_anchor_contact38 import common_faces,surface_moment
D=json.loads((ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json').read_text());P={k:read(REPO/v['path']) for k,v in D['part_references'].items()};print('ports',D['mount_ports_xy_mm'])
for k in ['PRODUCT_MOUNT','BENCH_SUPPORT','EXTERNAL_BENCH_PLATE','F0_ROOT_BACK','MOTOR_FRAME','MOUNT_BOLT_0','MOUNT_NUT_0']:
 if k in P:print(k,bounds(P[k]))
for k in P:
 if 'MOTOR' in k or 'FRAME' in k:print(k,bounds(P[k]))
for z in [-7,-12,-20,-26,-60,-66]:
 for a,b in [('PRODUCT_MOUNT','F0_ROOT_BACK'),('PRODUCT_MOUNT','MOUNT_BOLT_0'),('BENCH_SUPPORT','MOUNT_NUT_0'),('BENCH_SUPPORT','EXTERNAL_BENCH_PLATE')]:
  fs=common_faces(P[a],P[b],2,z)
  if fs:print(a,b,z,[(surface_moment(f)[0],bounds(f)) for f in fs])
