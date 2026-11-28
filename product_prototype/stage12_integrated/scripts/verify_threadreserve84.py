"""Independent same-P1 source-length delta and actual screw installation audit."""
import sys,json,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,volume,cut,common,translate,overlap,cyl,solid_count
from mechanisms_stage1 import hex_x
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';d=json.loads(cp.read_text());parent=REPO/d['parent']['path'];old=json.loads(parent.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values());parts={k:read(REPO/q['path']) for k,q in d['part_references'].items()};unchanged=[k for k in parts if d['part_references'][k]==old['part_references'][k]];delta=[];paths=[];toolrows=[];maximum_tail=[]
 names=['F0_TERMINAL_FLUSH_BOLT_'+str(y) for y in [-9.5,9.5]]
 for k,y in zip(names,[-9.5,9.5]):
  a=read(REPO/old['part_references'][k]['path']);b=parts[k];add=cut(b,a);rem=cut(a,b);bb=bounds(b);ab=bounds(add)
  delta.append(dict(part_ID=k,added_mm3=volume(add),removed_mm3=volume(rem),added_bounds_mm=ab,new_length_including_head_mm=bb[3]-bb[0],checks=dict(valid_single=bool(BRepCheck_Analyzer(b).IsValid() and solid_count(b)==1),nominal_source12=abs(bb[3]-bb[0]-12)<1e-8,added_only_tail=ab[0]>=57.-1e-6 and ab[3]<=59.+1e-6,expected_cylindrical_delta=abs(volume(add)-2*np.pi*1.5**2)<1e-7,no_removal=volume(rem)<1e-8)))
  # Bare Front/Back installed; other bolt is installed first, nuts installed
  # last. Thus the new full-length shank traverses the real clearance holes.
  fixed=[q for q in parts if q!=k and 'TERMINAL_FLUSH_NUT' not in q]
  for dx in [-20,-10,-5,-2,-1,-.5,-.1,0]:
   assert not(ROOT/'runtime/STOP').exists();s=translate(b,dx,0,0);hits=[]
   for q in fixed:
    if overlap(bounds(s),bounds(parts[q])):
     vv=common(s,parts[q])
     if vv>1e-8:hits.append(dict(part=q,common_mm3=vv))
   paths.append(dict(moving=k,shift_X_mm=dx,hits=hits))
  # Nominal nut delivery along axis; smooth bore/thread envelopes only.
  nk='F0_TERMINAL_FLUSH_NUT_'+str(y)
  for dx in [20,10,5,2,1,.5,.1,0]:
   s=translate(parts[nk],dx,0,0);hits=[]
   for q in parts:
    if q==nk:continue
    if overlap(bounds(s),bounds(parts[q])):
     vv=common(s,parts[q])
     if vv>1e-8:hits.append(dict(part=q,common_mm3=vv))
   paths.append(dict(moving=nk,shift_X_mm=dx,hits=hits))
  tool=hex_x(2,35,13.1,y,-88);hits=[]
  for q in parts:
   if overlap(bounds(tool),bounds(parts[q])):
    vv=common(tool,parts[q])
    if vv>1e-8:hits.append(dict(part=q,common_mm3=vv))
  toolrows.append(dict(bolt=k,tool='Exact2AF hex prism X35..48.1, excludes handle and operator',hits=hits))
  tail=cyl(1.5,(58.9,y,-88),.4,(1,0,0));hits=[]
  for q in parts:
   if q==k:continue
   if overlap(bounds(tail),bounds(parts[q])):
    vv=common(tail,parts[q])
    if vv>1e-8:hits.append(dict(part=q,common_mm3=vv))
  maximum_tail.append(dict(bolt=k,maximum_stock_plus_mm=.30,tail_end_X_mm=59.3,hits=hits))
 checks=dict(exact88unchanged=len(unchanged)==88,onlytwo_source_length_changes=set(parts)-set(unchanged)==set(names),all_CAD_delta_checks=all(all(q['checks'].values()) for q in delta),all_sampled_screw_and_nut_approaches_clear=not any(q['hits'] for q in paths),nominal2AF_driver_clear=not any(q['hits'] for q in toolrows),maximum_stock_tail_clear=not any(q['hits'] for q in maximum_tail))
 dump(out/'summary.json',dict(status='ACTUAL_P1_SOURCE_LENGTH_DELTA_AND_FASTENER_APPROACH_CHECKS' if all(checks.values()) else 'ACTUAL_P1_LENGTH_OR_APPROACH_FAIL',candidate_reference=ref(cp),parent=ref(parent),verifier=ref(out/'verifier.py'),dependencies=[ref(S1/'scripts/incremental_stage1.py'),ref(S1/'scripts/mechanisms_stage1.py')],checks=checks,delta=delta,unchanged_part_IDs=unchanged,installation_paths=paths,tools=toolrows,maximum_stock_tail_checks=maximum_tail,pose_count=len(paths),actual_operating_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Finite straight approaches with real nominal solids, not continuousCCD/thread engagement/helical tightening or incoming inspection. Screw is inserted before nuts; whole inner-module service/locking and socket handle access remain unqualified.','A2-70/BN20 steel source conflict unresolved, no strength/allowable/preload assigned. Tail stock allowance uses existing explicit procurement requirement, not vendor guarantee.','88unchanged geometries preserve interface identity only, not inherited operating loads, FEM, manufacturing or release.']))
 print(json.dumps(dict(checks=checks,delta=delta,failed_paths=[q for q in paths if q['hits']],tools=toolrows)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
