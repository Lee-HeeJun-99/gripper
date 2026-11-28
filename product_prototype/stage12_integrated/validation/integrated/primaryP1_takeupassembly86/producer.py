"""Same90part P1 finite .1mm keytakeup with Mount fasteners held onfixtureaxes.
Sampled actualBRep interference and declared tool envelopes, not CCD/tightening.
"""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds,common,overlap,cyl
from OCP.BRepCheck import BRepCheck_Analyzer

def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());product=json.loads((cp.parent/'product_BOM.json').read_text())['parts'];fixture=json.loads((cp.parent/'test_fixture_BOM.json').read_text())['parts'];P={k:read(REPO/r['path']) for k,r in D['part_references'].items()};hardware={f'MOUNT_{kind}_{i}' for kind in ['BOLT','NUT'] for i in range(4)};moving={r['part_ID'] for r in product}-hardware;fixed=set(P)-moving;assert len(moving)==64 and len(fixed)==26;bb={k:bounds(v) for k,v in P.items()};poses=[];count=0
 for dx in [0.,.025,.05,.075,.1]:
  stop();hits=[];queries=[]
  for k in sorted(moving):
   s=translate(P[k],dx,0,0);b=bounds(s)
   for j in sorted(fixed):
    if overlap(b,bb[j]):
     v=common(s,P[j]);count+=1;queries.append(dict(pair=[k,j],intersection_mm3=v))
     if v>1e-8:hits.append(queries[-1])
  poses.append(dict(dx_mm=dx,queries=queries,hits=hits))
 seated={k:translate(s,.1,0,0) if k in moving else s for k,s in P.items()};tools=[]
 for i,(x,y) in enumerate(D['mount_ports_xy_mm']):
  for name,r,z,h in [('M5_4AF_driver_envelope',2.4,-6.99,40),('M5_8AF_nut_socket_envelope',6.,-60.,29.29)]:
   q=cyl(r,(x,y,z),h);qb=bounds(q);hits=[];queries=[]
   for k,s in seated.items():
    if k in {f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}'}:continue
    if overlap(qb,bounds(s)):
     v=common(q,s);queries.append(dict(part=k,intersection_mm3=v))
     if v>1e-8:hits.append(queries[-1])
   tools.append(dict(tool=name,at_M5=i,xy_mm=[x,y],radius_mm=r,z_mm=z,length_mm=h,hits=hits,queries=queries))
 checks=dict(all90hashes=True,all90valid=all(BRepCheck_Analyzer(s).IsValid() for s in P.values()),sampled_takeup_clear=all(not q['hits'] for q in poses),declared_tools_clear=all(not q['hits'] for q in tools),unchanged_product_fixture_separation=len(product)==72 and len(fixture)==18)
 dump(out/'assembly.json',dict(moving64_ids=sorted(moving),fixed26_ids=sorted(fixed),poses=poses,tools=tools,interference_threshold_mm3=1e-8,sampled_only_not_CCD=True,fixture_bolt_axes_unchanged=True));dump(out/'summary.json',dict(status='ACTUAL_P1_TAKEUP_ASSEMBLY_CHECKS_PASS_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_P1_TAKEUP_ASSEMBLY_FAIL',task_id='goal_primary_threadreserve84a_seated_product_ground_compliance86',candidate_reference=ref(cp),producer=ref(out/'producer.py'),assembly=ref(out/'assembly.json'),checks=checks,exact_BRep_queries=count,poses=len(poses),declared_tool_envelopes=len(tools),actual_changed_CAD=[],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual90bodyreimport andfiveposes across.1mm only. Notcontinuouscollisiondetection, tightening, deformedassembly, measuredtolerances orstage1qualification.','M5bolts/nuts held atfixtureaxes,64otherproductbodies translate; actualsignedsourcecut loads stillnotfull90bodycontactequilibrium.','Declared4AFdriver/8AFnutsocketenvelopes only; exactchosencommercialtoolbody/procurementidentity unknown. No manufacturedhardware orpurchase.']))
 print(json.dumps(dict(checks=checks,queries=count)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
