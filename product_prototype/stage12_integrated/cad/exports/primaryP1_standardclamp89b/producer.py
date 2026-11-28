"""Same P1 source-dimensional M5x25 class8.8 / DIN982 class8 stack.
Nominal unchamfered envelopes, not vendor threads or certified clamp force.
"""
import json,sys,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,cut,fuse,canonical,export,bounds,overlap,common,solid_count,volume,translate
from mechanisms_stage1 import hex_axis
from primary_standard_root76h import write
from build_stage1 import compound
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer
PORTS=[(-29,-49),(89,-49),(-29,37),(89,37)]
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_groundlands88c/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());parts={k:read(REPO/r['path']) for k,r in refs.items()};changed=[]
 # Actual underside service scallops for rear nut sockets; retain Z=-26 seats.
 fixture=parts['BENCH_SUPPORT']
 for x,y in PORTS[2:]:fixture=cut(fixture,cyl(7.25,(x,y,-55.5),29.49))
 export(canonical(fixture),out/'BENCH_SUPPORT');parts['BENCH_SUPPORT']=read(out/'BENCH_SUPPORT.step');refs['BENCH_SUPPORT']=ref(out/'BENCH_SUPPORT.step');changed.append('BENCH_SUPPORT')
 for i,(x,y) in enumerate(PORTS):
  bolt=canonical(fuse(hex_axis((x,y,-12),(0,0,1),8,3.5),cyl(2.5,(x,y,-37),25)))
  nut=canonical(cut(hex_axis((x,y,-26),(0,0,-1),8,6.3),cyl(2.5,(x,y,-33),8)))
  for kind,s in [('BOLT',bolt),('NUT',nut)]:
   stop();k=f'MOUNT_{kind}_{i}';export(s,out/k);parts[k]=read(out/(k+'.step'));refs[k]=ref(out/(k+'.step'));changed.append(k)
 bb={k:bounds(s) for k,s in parts.items()};queries=[];excluded=[]
 for a,b in itertools.combinations(parts,2):
  if a not in changed and b not in changed:continue
  if any({a,b}=={f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}'} for i in range(4)):excluded.append([a,b]);continue
  if overlap(bb[a],bb[b]):queries.append(dict(pair=[a,b],common_mm3=common(parts[a],parts[b])))
 hits=[q for q in queries if q['common_mm3']>1e-8];seats=[];tools=[];insertion=[]
 for i,(x,y) in enumerate(PORTS):
  head=common_faces(parts[f'MOUNT_BOLT_{i}'],parts['PRODUCT_MOUNT'],2,-12);nut=common_faces(parts[f'MOUNT_NUT_{i}'],parts['BENCH_SUPPORT'],2,-26)
  seats.append(dict(i=i,grip_mm=14,head_seat_area_mm2=sum(surface_moment(f)[0] for f in head),nut_seat_area_mm2=sum(surface_moment(f)[0] for f in nut),nut_overall_package_mm=6.3,nominal_tip_projection_mm=4.7,nominal_metal_hex_height_mm=4.4,effective_thread_engagement_mm=None,locking_engaged_verified=False))
  # Defined service envelope, NOT a certified commercial tool. Check both sides.
  for side,z,length in [('head',-11.95,23),('nut',-49.35,23.3)]:
   tool=cyl(7,(x,y,z),length);conf=[]
   for k,s in parts.items():
    if k in [f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}']:continue
    if overlap(bounds(tool),bb[k]):
     v=common(tool,s)
     if v>1e-8:conf.append(dict(part=k,mm3=v))
   tools.append(dict(i=i,side=side,OD_mm=14,length_mm=length,conflicts=conf,scope='Required tool clearance envelope only; no actual socket selected.'))
  for kind,direction in [('BOLT',1),('NUT',-1)]:
   k=f'MOUNT_{kind}_{i}'
   for shift in [.25,1,4,8,16,26]:
    s=translate(parts[k],0,0,direction*shift);conf=[]
    for n,t in parts.items():
     if n in [f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}']:continue
     if overlap(bounds(s),bb[n]):
      v=common(s,t)
      if v>1e-8:conf.append(dict(part=n,mm3=v))
    insertion.append(dict(part=k,shift_mm=direction*shift,conflicts=conf))
 write(compound(parts.values()),out/'ASSEMBLY.step');exports={}
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  k=row['part_ID']
  if k=='BENCH_SUPPORT':row.update(STEP=refs[k],interface='Same four integral lands and2.5mm keys; two radius7.25mm underside service scallops Z-55.5to-26.01mm preserve nut seats at-26. New fixture strength/process unqualified.')
  elif k in changed:row.update(STEP=refs[k],material='Zinc plated carbon steel class8.8' if 'BOLT' in k else 'Zinc plated carbon steel class8 / nylon',interface='DIN933 M5x25 WF15393 unchamfered nominal head/thread envelope' if 'BOLT' in k else 'DIN982 M5 HNHN-M5-C8-Z overall6.3mm conservative fullhex package; metalhex4.4mm. No helicalthread/nylon CAD or installed preload.',supplier_url='https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Hex-Bolt-Full-Thread-M5x25-Bright-Zinc-Plate-8.8.html' if 'BOLT' in k else 'https://www.accu.co.uk/high-nylon-locking-nuts/495576-HNHN-M5-C8-Z')
 dump(out/'BOM.json',bom)
 for role in ['product','test_fixture']:
  group={k:s for k,s in parts.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(group),volume_mm3=sum(q['volume_mm3'] for q in rows),physical_mass_kg=None)
 checks=dict(changed_valid_single=all(BRepCheck_Analyzer(parts[k]).IsValid() and solid_count(parts[k])==1 for k in changed),assembly90=solid_count(read(out/'ASSEMBLY.step'))==90,changed_pairs_clear=not hits,actual_four_head_nut_seats=all(q['head_seat_area_mm2']>0 and q['nut_seat_area_mm2']>0 for q in seats),sampled_fastener_insertion_clear=all(not q['conflicts'] for q in insertion),required_tool_envelopes_clear=all(not q['conflicts'] for q in tools))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed=[dict(part_ID=k,STEP=refs[k],STL=ref(out/(k+'.stl'))) for k in changed],changed_CAD_files=[ref(out/(k+ext)) for k in changed for ext in ['.step','.stl']],checks=checks,interferences=hits,changed_pair_queries=queries,excluded_nominal_thread_pairs=excluded,standard_stacks=seats,tools=tools,insertion=insertion,unchanged_part_STEP_count=81,design_change='Two actual underside socket service scallops radius7.25mm, rear nut ports, preserve bearingseats. Same primaryP1 four groundlands and14mmgrip; four M5x20 unclassifiedA2 socket caps and plainA4nuts replaced by source-dimensional M5x25 DIN933class8.8 and DIN982class8 nylon-locking packages. Tipprojection1.3to4.7mm; one90part coherentcandidate, product72/fixture18. Cartridge/3Finger/jamming retained.',status='ACTUAL_STANDARD_CLAMP_PACKAGING_CHECKED_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_STANDARD_CLAMP_PACKAGING_FAIL',whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Sharp fullhex nut6.3mm bounds package; not actual metal/nylon shape or helical threads. No smooth-envelope thread capacity.','Nominal4.7mm projection does not prove effective engagement or locking; length/grip/end tolerance and supplier conformity remain open.','Toolenvelopes and discrete insertion only, no continuous sweep/commercialtool/torque procedure qualification.','Boltclass/nutclass supplier intent changes require Stage1process review; installedclamp interval unqualified.','81unchangedSTEPs and all earlier failures preserved. All22systemgates unqualified.'])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,seats=seats,tools=tools)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
