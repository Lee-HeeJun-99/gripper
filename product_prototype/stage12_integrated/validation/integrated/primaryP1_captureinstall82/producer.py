"""Fresh actual fixture installation and unchanged tool envelopes, no load retagging."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,overlap,common,translate,cyl

def main(tag,candidate):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());parts={n:read(REPO/r['path']) for n,r in d['part_references'].items()};ports=d['mount_ports_xy_mm']
 # Place whole assembled product onto fixture; mounting hardware separately.
 fixture=[n for n in parts if n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE'];body=[n for n in parts if n not in fixture and not n.startswith('MOUNT_')];bb={n:bounds(s) for n,s in parts.items()};inst=[]
 for dz in [40,20,10,5,2,1,0]:
  hits=[]
  for n in body:
   q=translate(parts[n],0,0,dz)
   for m in fixture:
    if overlap(bounds(q),bb[m]):
     v=common(q,parts[m])
     if v>1e-8:hits.append(dict(moving=n,fixed=m,intersection_mm3=v))
  inst.append(dict(stage='assembled_product_vertical_onto_fixture',dz_mm=dz,hits=hits))
 for i,(x,y) in enumerate(ports):
  for name,shifts in [(f'MOUNT_BOLT_{i}',[20,10,3,1,0]),(f'MOUNT_NUT_{i}',[-20,-10,-3,-1,0])]:
   for dz in shifts:
    q=translate(parts[name],0,0,dz);hits=[]
    for m in ['PRODUCT_MOUNT','BENCH_SUPPORT']:
     if overlap(bounds(q),bb[m]):
      v=common(q,parts[m])
      if v>1e-8:hits.append(dict(moving=name,fixed=m,intersection_mm3=v))
    inst.append(dict(stage=name,dz_mm=dz,hits=hits))
 tools=[]
 for x,y in ports:
  for name,r,z,h in [('4AF_driver_envelope',2.4,-9.49,40),('8AF_nut_socket_envelope',6,-60,34)]:
   q=cyl(r,(x,y,z),h);hits=[]
   for m in ['PRODUCT_MOUNT','BENCH_SUPPORT']:
    if overlap(bounds(q),bb[m]):
     v=common(q,parts[m])
     if v>1e-8:hits.append(dict(part=m,intersection_mm3=v))
   tools.append(dict(tool=name,xy_mm=[float(x),float(y)],hits=hits))
 dump(out/'summary.json',dict(status='ACTUAL_WINDOW_FIXTURE_INSTALLATION_AND_TOOL_LOCAL_PASS_NOT_RELEASE' if all(not q['hits'] for q in inst+tools) else 'ACTUAL_WINDOW_FIXTURE_INSTALLATION_OR_TOOL_FAIL',candidate_reference=ref(cp),producer=ref(out/'producer.py'),unchanged_envelope_source=ref(ROOT/'scripts/primary_mount_load76c.py'),installation=inst,tools=tools,pose_count=len(inst),tool_count=len(tools),failed_poses=sum(bool(q['hits']) for q in inst),failed_tools=sum(bool(q['hits']) for q in tools),accepted_physical_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Finite nominal installation samples and6mmradius8AFsocket/2.4mmradius4AFdriver envelopes;notCCD/vendorfulltool/rotation/threadtightening/tolerance/manufacturing proof.','No old183loadallocations recomputed or relabelled as currentphysical loads. Newwindowbridgestiffness/host/strength unknown.']))
 return 0 if all(not q['hits'] for q in inst+tools) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
