"""Same P1: finite conical indicator stacks, hardened seat design and standard M5x30.
Geometry at nominal 75% compression, not measured preload or a vendor CAD model.
"""
import sys,json,shutil,itertools,math
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,cut,fuse,canonical,export,bounds,overlap,common,solid_count,volume,translate
from mechanisms_stage1 import hex_axis
from primary_standard_root76h import write
from build_stage1 import compound
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.BRepCheck import BRepCheck_Analyzer

def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def disc(x,y,z,H):
 p=BRepBuilderAPI_MakePolygon()
 for r,dz in [(5,0),(2.6,H-.4),(2.6,H),(5,.4)]:p.Add(gp_Pnt(x+r,y,z+dz))
 p.Close();return canonical(BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Ax1(gp_Pnt(x,y,z),gp_Dir(0,0,1)),2*math.pi).Shape())
def main(tag):
 stop();out=ROOT/'cad/exports'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_standardclamp89b/definition.json';old=json.loads(cp.read_text());refs=dict(old['part_references']);assert all(sha(REPO/r['path'])==r['SHA256'] for r in refs.values());S={k:read(REPO/r['path']) for k,r in refs.items()};changed=[];new=[];stacks=[];insertions=[];tools=[]
 H=.475;offset=2+H
 for i,(x,y) in enumerate(old['mount_ports_xy_mm']):
  geometries={f'MOUNT_BOLT_{i}':canonical(fuse(hex_axis((x,y,-12+offset),(0,0,1),8,3.5),cyl(2.5,(x,y,-12+offset-30),30))),f'MOUNT_DISC_{i}':disc(x,y,-11,H),f'MOUNT_SEAT_LO_{i}':canonical(cut(cyl(5,(x,y,-12),1),cyl(2.6,(x,y,-12.01),1.02))),f'MOUNT_SEAT_HI_{i}':canonical(cut(cyl(5,(x,y,-11+H),1),cyl(2.6,(x,y,-11+H-.01),1.02)))}
  for k,s in geometries.items():
   stop();export(s,out/k);S[k]=read(out/(k+'.step'));refs[k]=ref(out/(k+'.step'));changed.append(k)
   if k not in old['part_references']:new.append(k)
  stacks.append(dict(port=i,nominal_disc_installed_height_mm=H,nominal_disc_free_height_mm=.7,nominal_deflection_mm=.225,nominal_s_over_h0=.75,total_seats_plus_disc_mm=offset,nominal_tip_projection_mm=7.225,nominal_reference_force_N=209,source_reference_force_tolerance_N=[209*.925,209*1.25],installed_force_interval_N=None,source_tolerance_scope='Source load tolerance only at s=.75h0 under specified test supports. Actual height/calibration/hysteresis/seat compliance not certified.',effective_metal_thread_engagement_mm=None))
 bb={k:bounds(s) for k,s in S.items()};hits=[];queries=0
 for a,b in itertools.combinations(S,2):
  stop()
  if overlap(bb[a],bb[b]):
   queries+=1;v=common(S[a],S[b])
   if v>1e-8:hits.append(dict(pair=[a,b],common_mm3=v))
 for i,(x,y) in enumerate(old['mount_ports_xy_mm']):
  own=[f'MOUNT_BOLT_{i}',f'MOUNT_NUT_{i}',f'MOUNT_DISC_{i}',f'MOUNT_SEAT_LO_{i}',f'MOUNT_SEAT_HI_{i}']
  for side,z,L in [('head',-12+offset+.05,23),('nut',-49.35,23.3)]:
   tool=cyl(7,(x,y,z),L);conf=[]
   for k,s in S.items():
    if k not in own and overlap(bounds(tool),bb[k]):
     v=common(tool,s)
     if v>1e-8:conf.append(dict(part=k,mm3=v))
   tools.append(dict(port=i,side=side,conflicts=conf,scope='Required OD14 clearance only, not selected socket.'))
  # Stack insertion from above before bolt; opposing nut installed below.
  for k,d in [(k,1) for k in own if 'NUT' not in k]+[(f'MOUNT_NUT_{i}',-1)]:
   for shift in [.25,1,4,8,16,32]:
    shape=translate(S[k],0,0,d*shift);conf=[]
    for n,s in S.items():
     if n not in own and overlap(bounds(shape),bb[n]):
      v=common(shape,s)
      if v>1e-8:conf.append(dict(part=n,mm3=v))
    insertions.append(dict(part=k,shift_mm=d*shift,conflicts=conf))
 write(compound(S.values()),out/'ASSEMBLY.step');bom=json.loads((REPO/old['BOM']['path']).read_text());bom['revision']=tag
 for row in bom['parts']:
  if row['part_ID'].startswith('MOUNT_BOLT_'):row.update(STEP=refs[row['part_ID']],interface='DIN933 M5x30 class8.8 nominal envelope WF15395; thread/fillet omitted',supplier_url='https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Hex-Bolt-Full-Thread-M5x30-Bright-Zinc-Plate-8.8.html')
 for k in new:bom['parts'].append(dict(part_ID=k,STEP=refs[k],material='C67S carbon spring steel, zinc phosphate/oil' if 'DISC' in k else 'Custom bearing-steel seat: through hardened, ground and polished; grade/process/flatness proof required',interface='SPIROL DSC10x5.2x0.4BR nominal loaded conical envelope; not supplier original CAD' if 'DISC' in k else '10OD/5.2ID/1thick annular pressure seat; spring contact at edge; strength unqualified',physical_mass_kg=None))
 dump(out/'BOM.json',bom);exports={}
 for role in ['product','test_fixture']:
  group={k:s for k,s in S.items() if (not(k.startswith('BENCH_') or k=='EXTERNAL_BENCH_PLATE'))==(role=='product')};write(compound(group.values()),out/(role+'.step'));rows=[dict(part_ID=k,STEP=refs[k],volume_mm3=volume(s),physical_mass_kg=None) for k,s in group.items()];dump(out/(role+'_BOM.json'),dict(role=role,parts=rows,physical_mass_kg=None));exports[role]=dict(assembly=ref(out/(role+'.step')),BOM=ref(out/(role+'_BOM.json')),parts=len(rows),physical_mass_kg=None)
 checks=dict(all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(out/'ASSEMBLY.step'))==102,all_pair_clear=not hits,tool_envelopes_clear=all(not q['conflicts'] for q in tools),sampled_stack_insertion_clear=all(not q['conflicts'] for q in insertions),unchanged86=sum(refs[k]==r for k,r in old['part_references'].items())==86)
 d=dict(old);d.update(revision=tag,parent=ref(cp),producer=ref(out/'producer.py'),part_references=refs,part_bounds_mm=bb,assembly=ref(out/'ASSEMBLY.step'),BOM=ref(out/'BOM.json'),exports=exports,changed_CAD_files=[ref(out/(k+e)) for k in changed for e in ['.step','.stl']],changed=[dict(part_ID=k,STEP=refs[k]) for k in changed],standard_stacks=stacks,tools=tools,insertion=insertions,interferences=hits,checks=checks,parts=102,product_parts=84,test_fixture_parts=18,unchanged_part_STEP_count=86,status='ACTUAL_P1_INDICATOR_STACK_GEOMETRY_CHECKED_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_P1_INDICATOR_STACK_GEOMETRY_FAIL',design_change='Same P1, four conical standard disc springs plus eight hardened seat designs and four M5x30 nominal bolts. Ground lands/keys, nuts, fixture and original cartridge/3Finger/jamming preserved. Loaded stack height is design only.',limitations=['Source tolerance at75percent deflection is not calibrated installed clamp. Grade/hardness/ground seats, local bearing, guidance, friction/hysteresis and tolerances require validation.','Nominal axial-thickness conical polygon omits rounded spring edges; no spring FEM/delivered vendor identity claimed.','New spring compliance invalidates previous ground operators. Prior positivepreload fields remain rejected.','All22 gates UNQUALIFIED; no protectedpeak, fullstroke force, time/mesh/globalenergy or hardware claim.'],whole_system_release=False,newly_qualified_system_gate_ids=[])
 dump(out/'definition.json',d);dump(out/'summary.json',d);print(json.dumps(dict(checks=checks,hits=hits,stacks=stacks)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
