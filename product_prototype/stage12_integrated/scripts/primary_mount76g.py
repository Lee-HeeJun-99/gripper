"""Same P1: finite compact product Mount and separate keyed fixture interface.
No implicit host fixation, strength qualification or invented thread contact.
"""
import json,sys,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,cut,fuse,canonical,export,common,bounds,overlap,solid_count,volume,translate
from build_stage1 import compound
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
PORTS=[(-29,-49),(89,-49),(-29,37),(89,37)]
def intersect(a,b):return BRepAlgoAPI_Common(a,b).Shape()
def write(s,p):
 w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);assert w.Write(str(p))==IFSelect_RetDone

def main(tag):
 assert not(ROOT/'runtime/STOP').exists();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_shoulder73a/summary.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());parts={n:read(REPO/r['path']) for n,r in refs.items()};original=parts.pop('BENCH_SUPPORT');refs.pop('BENCH_SUPPORT')
 # Keep real motor/root bearing datums, delete remote stand wings and legs.
 mount=intersect(original,box(-22,-42,-12,104,72,80));mount=fuse(mount,box(-36,-56,-20,132,100,8))
 # Existing base, lower keyed bench interface and through stacks stay fixture.
 base=intersect(original,box(-200,-200,-200,500,500,90));fixture=fuse(base,box(10,-55,-110.01,40,16,84.02));fixture=fuse(fixture,box(-36,-56,-26,132,100,6))
 for x,ky in [(0,-43),(60,35)]:
  mount=fuse(mount,box(x-4,ky,-23,8,8,3.01));fixture=cut(fixture,box(x-4.1,ky-.1,-23.1,8.2,8.2,3.2))
 window=box(-36.1,-26,-109.9,110.1,60,97.9)
 mount=cut(mount,window);fixture=cut(fixture,window)
 for y,h in [(-28.5,8),(20.5,16)]:mount=fuse(mount,box(56,y,-20,18,h,13))
 for y in [-22,10]:mount=fuse(mount,intersect(original,box(58,y,-16,12,12,16)))
 new={'PRODUCT_MOUNT':mount,'BENCH_SUPPORT':fixture}
 for i,(x,y) in enumerate(PORTS):
  new['PRODUCT_MOUNT']=cut(new['PRODUCT_MOUNT'],cyl(2.75,(x,y,-20.1),8.3));new['BENCH_SUPPORT']=cut(new['BENCH_SUPPORT'],cyl(2.75,(x,y,-26.1),6.3))
  new[f'MOUNT_BOLT_{i}']=translate(parts['BENCH_THROUGH_BOLT_0'],x+65,y+35,112)
  new[f'MOUNT_NUT_{i}']=translate(parts['BENCH_THROUGH_NUT_0'],x+65,y+35,112)
 changed=[]
 for n,s in new.items():
  s=canonical(s);export(s,out/n);parts[n]=read(out/(n+'.step'));refs[n]=ref(out/(n+'.step'));changed.append(dict(part_ID=n,STEP=refs[n],STL=ref(out/(n+'.stl')),valid=bool(BRepCheck_Analyzer(parts[n]).IsValid()),solids=solid_count(parts[n]),volume_mm3=volume(parts[n])))
 bb={n:bounds(s) for n,s in parts.items()};queries=[];excluded=[]
 for n,m in itertools.combinations(parts,2):
  if n not in new and m not in new:continue
  assert not(ROOT/'runtime/STOP').exists()
  # Original explicit nominal-thread envelope exemption only; no capacity inferred.
  if any({n,m}=={f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}'} for i in range(4)):
   excluded.append([n,m]);continue
  if overlap(bb[n],bb[m]):queries.append(dict(pair=[n,m],intersection_mm3=common(parts[n],parts[m])))
 hits=[q for q in queries if q['intersection_mm3']>1e-8]
 # Verify retained interface material: original contact neighbourhoods cannot be removed.
 retained=[]
 for n,s in parts.items():
  if n in new or n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE':continue
  # 0.01mm dilation of part bounds is a conservative witness, not exact contact area.
  b=bb[n];w=box(b[0]-.01,b[1]-.01,b[2]-.01,b[3]-b[0]+.02,b[4]-b[1]+.02,b[5]-b[2]+.02)
  a=intersect(original,w);lost=cut(a,parts['PRODUCT_MOUNT']);retained.append(dict(part_ID=n,original_neighbourhood_volume_mm3=volume(a),removed_neighbourhood_volume_mm3=volume(lost)))
 write(compound(parts.values()),out/'ASSEMBLY.step');assert solid_count(read(out/'ASSEMBLY.step'))==len(parts)
 product={n:s for n,s in parts.items() if not(n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE')};fixture={n:s for n,s in parts.items() if n not in product}
 exports={}
 for role,group in [('product',product),('test_fixture',fixture)]:
  write(compound(group.values()),out/(role+'.step'));assert solid_count(read(out/(role+'.step')))==len(group)
  rows=[]
  for n,s in group.items():
   g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g,1e-10);c=g.CentreOfMass();rows.append(dict(part_ID=n,STEP=refs[n],volume_mm3=g.Mass(),centroid_mm=[c.X(),c.Y(),c.Z()],physical_mass_kg=None,material_minimum_MPa=None))
  dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(group),volume_mm3=sum(r['volume_mm3'] for r in rows),physical_mass_kg=None)
 bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for n in new:
  row=next((r for r in bom['parts'] if r['part_ID']==n),None)
  if row is None:row=dict(part_ID=n);bom['parts'].append(row)
  row.update(STEP=refs[n],material='Source minimum unassigned',interface='M5x20 ISO4762/ISO4032 dimensional continuation;14mm grip,4.7mm nominal engagement;locking/preload unqualified' if n.startswith('MOUNT_') else 'Finite compact mount or separate keyed fixture; no hidden fixation')
 dump(out/'BOM.json',bom)
 checks=dict(new_solids_valid_single=all(r['valid'] and r['solids']==1 for r in changed),changed_pairs_clear=not hits,original_product_interface_neighbourhoods_preserved=all(r['removed_neighbourhood_volume_mm3']<1e-8 for r in retained))
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),parts=len(parts),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),changed=changed,changed_CAD_files=[r[k] for r in changed for k in ['STEP','STL']],unchanged_part_STEP_count=82,checks=checks,interferences=hits,changed_pair_queries=queries,excluded_nominal_thread_pairs=excluded,retained_interface_neighbourhoods=retained,exports=exports,mount_ports_xy_mm=PORTS,mount_plane_z_mm=-20,key_centres_xy_mm=[[0,-39],[60,39]],design_change='Same primary P1 compact132x100 product Mount preserving motor/root datums; open-left Uflange with opposing-y keys and frontpedestal fixture, four translated proven M5x20 stacks. Original lower bench keys/hardware/plate retained. No Root keeper removed without equivalence.',status='P1_MOUNT_DESIGN_LOCAL_CHECKS_PASS_NOT_RELEASE' if all(checks.values()) else 'P1_MOUNT_DESIGN_FAIL',load_path=['Motor','Drum','Tendon','Finger','Root','PRODUCT_MOUNT','finite face/key/M5 interface','BENCH_SUPPORT fixture','existing bench attachments','EXTERNAL_BENCH_PLATE','UNQUALIFIED host'],whole_system_release=False,capacity_qualified=False,newly_qualified_system_gate_ids=[],accepted83body_physical_equilibria=0,limitations=['No strength,locking,preload,source minimum,actual100g field,ultimate host or global energy qualification.','Key clearance .1mm per side; nominal centred keys do not instantly transmit shear. Slip/contact solution required.','132x100 mount is one module envelope, not full3Finger Palm; extensions preserved.'])
 dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,parts=len(parts),volumes=exports)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
