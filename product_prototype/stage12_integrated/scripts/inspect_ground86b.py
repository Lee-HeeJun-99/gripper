exec(open('product_prototype/stage12_integrated/scripts/inspect_ground86.py').read().split("for z in")[0])
for a,b,ax,vals in [('PRODUCT_MOUNT','F0_MICRO_MOTOR',2,[14,26]),('PRODUCT_MOUNT','F0_MICRO_MOTOR',0,[-5,5]),('PRODUCT_MOUNT','F0_MICRO_MOTOR',1,[-35.1,-.5]),('BENCH_SUPPORT','EXTERNAL_BENCH_PLATE',2,[-130,-134])]:
 for v in vals:
  fs=common_faces(P[a],P[b],ax,v)
  if fs:print(a,b,ax,v,[(surface_moment(f)[0],bounds(f)) for f in fs])
