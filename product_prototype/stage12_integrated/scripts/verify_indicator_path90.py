"""Actual 102-part P1 free-to-installed stack compression envelope samples."""
import sys,json,math,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,overlap,common,translate,canonical
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.BRepCheck import BRepCheck_Analyzer
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_indicator90a/definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());S={k:read(REPO/r['path']) for k,r in d['part_references'].items()};rows=[]
for h in [.475,.55,.625,.7]:
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();Q=dict(S);changed=[]
 for i,(x,y) in enumerate(d['mount_ports_xy_mm']):
  k=f'MOUNT_DISC_{i}';p=BRepBuilderAPI_MakePolygon()
  for r,z in [(5,-11),(2.6,-11+h-.4),(2.6,-11+h),(5,-10.6)]:p.Add(gp_Pnt(x+r,y,z))
  p.Close();Q[k]=canonical(BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Ax1(gp_Pnt(x,y,0),gp_Dir(0,0,1)),2*math.pi).Shape());changed.append(k)
  for k in [f'MOUNT_BOLT_{i}',f'MOUNT_SEAT_HI_{i}']:Q[k]=translate(S[k],0,0,h-.475);changed.append(k)
 bb={k:bounds(s) for k,s in Q.items()};hits=[];queries=0
 for a,b in itertools.combinations(Q,2):
  if a not in changed and b not in changed:continue
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(Q[a],Q[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 rows.append(dict(disc_height_mm=h,nominal_compression_mm=.7-h,minimum_nominal_tip_projection_mm=min(bounds(Q[f'MOUNT_NUT_{i}'])[2]-bounds(Q[f'MOUNT_BOLT_{i}'])[2] for i in range(4)),changed_valid=all(BRepCheck_Analyzer(Q[k]).IsValid() for k in changed),queries=queries,interferences=hits))
checks=dict(all_sampled_compression_states_clear=all(not r['interferences'] for r in rows),all_sampled_solids_valid=all(r['changed_valid'] for r in rows),all_nominal_tipreserve_ge4_7=all(r['minimum_nominal_tip_projection_mm']>=4.7 for r in rows))
dump(out/'rows.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_FREE_TO_INSTALLED_INDICATOR_COMPRESSION_SAMPLE_AUDIT',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),rows=ref(out/'rows.json'),checks=checks,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Four nominalfree-to-loaded height samples, not continuouscollisionproof, tolerancedvendorCAD, actualelastic springdeflection or measuredload.','Guidance, tiltedspring, edgecurvature/radialexpansion, seatsupportstrength and realtooldetails unqualified.']))
print(json.dumps(dict(checks=checks,rows=rows)));sys.exit(0 if all(checks.values()) else 2)
