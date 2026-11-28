import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cut,common,volume
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());old=json.loads((REPO/d['parent']['path']).read_text());parts={k:read(REPO/r['path']) for k,r in d['part_references'].items()};rows=[]
 for k,y in [('F0_RAIL_L',-10.5),('F0_RAIL_R',7.3)]:
  original=read(REPO/old['part_references'][k]['path']);free=box(40,-30,-95,20,60,105)
  free_delta=common(cut(parts[k],original),free)+common(cut(original,parts[k]),free)
  for terminal,x in [('F0_TERMINAL_FRONT',50.3),('F0_TERMINAL_BACK',50.5)]:
   clip=BRepAlgoAPI_Common(parts[k],box(50.2,y,-100,.4,3.2,5)).Shape()
   fs=common_faces(clip,parts[terminal],0,x);patches=[]
   for f in fs:
    a,c,cov=surface_moment(f)
    if c[2]<=-95+1e-7:patches.append(dict(area_mm2=float(a),centroid_mm=c.tolist()))
   rows.append(dict(Rail=k,Terminal=terminal,plane_X_mm=x,outboard_nominal_seat_area_mm2=sum(q['area_mm2'] for q in patches),patches=patches,free_Rail_blank_symmetric_difference_mm3=free_delta))
 checks=dict(all4_outboard_front_back_seats_positive=all(r['outboard_nominal_seat_area_mm2']>1e-8 for r in rows),original_free_Rail_blank_unchanged=all(abs(r['free_Rail_blank_symmetric_difference_mm3'])<1e-8 for r in rows))
 dump(out/'summary.json',dict(status='ACTUAL_OUTBOARD_TAB_SEATS_LOCAL_CHECK' if all(checks.values()) else 'ACTUAL_OUTBOARD_TAB_RETENTION_FAIL',candidate_reference=ref(cp),checks=checks,rows=rows,whole_system_release=False,newly_qualified_system_gate_ids=[],capacity_N=None,physical_mass_kg=None,limitations=['Nominal positive commonface is not preload/contact pressure/capacity/locking. Actual unilateralbacking and tab compliance remain unqualified.','Free Rail blank comparison is geometric, not an unchanged mechanical boundary; model must use tab support -95,88mm span instead of77mm ideal cuff.']))
 print(json.dumps(dict(checks=checks,rows=rows)));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
