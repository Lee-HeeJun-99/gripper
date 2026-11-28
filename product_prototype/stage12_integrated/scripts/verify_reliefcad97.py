"""Independent actual rounded P1 captures, seats and assembly approach audit."""
import sys,json,shutil,itertools
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds,common,volume,solid_count,translate,overlap
from primary_anchor_contact38 import common_faces,surface_moment
from primary_islands92c import stop
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from mechanisms_stage1 import hex_x

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());old=json.loads((REPO/D['parent']['path']).read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values());S={k:read(REPO/r['path']) for k,r in D['part_references'].items()};O={k:read(REPO/old['part_references'][k]['path']) for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']};contacts=[]
 for k,y,outer in [('F0_RAIL_L',-10.5,-10.5),('F0_RAIL_R',7.3,10.5)]:
  rail=BRepAlgoAPI_Common(S[k],box(50.2,y,-100,.4,3.2,5)).Shape()
  for owner in O:
   for axis,plane in [(0,50.3),(0,50.5),(1,outer),(2,-100),(2,-95)]:
    aa=[sum(surface_moment(f)[0] for f in common_faces(rail,p,axis,plane)) for p in [O[owner],S[owner]]]
    if max(aa)>1e-8:contacts.append(dict(rail=k,owner=owner,axis=axis,plane_mm=plane,old_area_mm2=aa[0],new_area_mm2=aa[1],identical=abs(aa[0]-aa[1])<1e-8))
 split=[]
 for plane in [49,50.5]:
  vals=[sum(surface_moment(f)[0] for f in common_faces(q['F0_TERMINAL_FRONT'],q['F0_TERMINAL_BACK'],0,plane)) for q in [O,S]];split.append(dict(plane_mm=plane,old_area_mm2=vals[0],new_area_mm2=vals[1],unchanged=abs(vals[0]-vals[1])<1e-8))
 # Entire bolt/bore/nut neighbourhoods must be identical sets, not just bounds.
 zones=[('axle',box(40,-6,-94,6,12,4)),('left_head_nut',box(27,-13,-91,27,7,6)),('right_head_nut',box(27,6,-91,27,7,6)),('PET_slide',box(49.5,-7.3,-101,1.,14.6,6))];features=[]
 for name,region in zones:
  a=BRepAlgoAPI_Common(O['F0_TERMINAL_FRONT'],region).Shape();b=BRepAlgoAPI_Common(S['F0_TERMINAL_FRONT'],region).Shape();va=volume(a);vb=volume(b);ab=common(a,b) if va>1e-10 and vb>1e-10 else 0.;features.append(dict(name=name,old_volume_mm3=va,new_volume_mm3=vb,common_mm3=ab,identical=abs(va-vb)<1e-7 and abs(va-ab)<1e-7))
 rows=[]
 def hits(shape,omit):
  stop();bb=bounds(shape);ans=[]
  for k,p in S.items():
   if k not in omit and overlap(bb,bounds(p)):
    v=common(shape,p)
    if v>1e-8:ans.append(dict(part=k,common_mm3=v))
  return ans
 terminal_hardware=[k for k in S if k.startswith(('F0_TERMINAL_FLUSH_','F0_SWIVEL','F0_TIP_FACTORY'))]
 for name,sign in [('F0_TERMINAL_FRONT',-1),('F0_TERMINAL_BACK',1)]:
  for dx in [20,5,1,.2,0]:rows.append(dict(stage='split_halves_before_axle_swivel_fasteners',part=name,dx_mm=sign*dx,hits=hits(translate(S[name],sign*dx,0,0),[name]+terminal_hardware)))
 for y in [-9.5,9.5]:
  for kind,sign in [('BOLT',-1),('NUT',1)]:
   name=f'F0_TERMINAL_FLUSH_{kind}_{y}'
   for dx in [20,5,1,.2,0]:rows.append(dict(stage='hardware_axial_envelope_not_helical',part=name,dx_mm=sign*dx,hits=hits(translate(S[name],sign*dx,0,0),[name])))
  tool=hex_x(2.,18.,30.1,y,-88)
  for dx in [20,5,1,.2,0]:rows.append(dict(stage='nominal_2AF_straight_driver',part='tool_'+str(y),dx_mm=-dx,hits=hits(translate(tool,-dx,0,0),[])))
 checks=dict(all102_hashes=True,all102_valid_single=all(BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 for s in S.values()),assembly102=solid_count(read(REPO/D['assembly']['path']))==102,unchanged101=sum(D['part_references'][k]==r for k,r in old['part_references'].items())==101,all10_capture_faces_identical=len(contacts)==10 and all(q['identical'] for q in contacts),full8mm2_split_identical=abs(sum(q['new_area_mm2'] for q in split)-8)<1e-8 and all(q['unchanged'] for q in split),bore_head_nut_slide_neighbourhoods_identical=all(q['identical'] for q in features),relieved_front_subset_of_parent=abs(common(O['F0_TERMINAL_FRONT'],S['F0_TERMINAL_FRONT'])-volume(S['F0_TERMINAL_FRONT']))<1e-7,sampled40_approaches_clear=len(rows)==40 and all(not q['hits'] for q in rows))
 dump(out/'rows.json',dict(capture_faces=contacts,split_faces=split,protected_neighbourhoods=features,approaches=rows));dump(out/'summary.json',dict(status='ACTUAL_P1_ROUNDED_FRONT_CAPTURE_AND_ASSEMBLY_AUDIT_NOT_RELEASE',task_id=D['task_id'],candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),checks={k:bool(v) for k,v in checks.items()},rows=ref(out/'rows.json'),sampled_approaches=len(rows),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Finite axial sampled approaches and nominal straight driver only; not full continuous CCD/commercial handle/helical torque/actual machining/toolholder access certification.','Unchanged10faces/full8mm2split and bore neighbourhood identity are geometric, not stiffness/capacity/preload equivalence. All22systemgates remain unqualified.']))
 print(json.dumps(dict(checks=checks,capture_faces=len(contacts),split=split,features=features,hits=[q for q in rows if q['hits']])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
