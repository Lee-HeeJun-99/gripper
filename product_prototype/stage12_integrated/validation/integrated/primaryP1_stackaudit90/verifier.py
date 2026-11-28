"""Independent actual STEP stack dimensions, bearing footprint and load sensitivities."""
import sys,json,math,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,volume,common,cyl,translate,solid_count
from primary_anchor_contact38 import common_faces,surface_moment

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_indicator90a/definition.json';d=json.loads(cp.read_text());assert all(sha(REPO[r['path']])==r['SHA256'] for r in []) # explicit complete check below
 assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());S={k:read(REPO/r['path']) for k,r in d['part_references'].items()};rows=[]
 for i,(x,y) in enumerate(d['mount_ports_xy_mm']):
  bolt=S[f'MOUNT_BOLT_{i}'];lo=S[f'MOUNT_SEAT_LO_{i}'];hi=S[f'MOUNT_SEAT_HI_{i}'];disc=S[f'MOUNT_DISC_{i}'];nut=S[f'MOUNT_NUT_{i}'];b=bounds(bolt);L=bounds(lo);U=bounds(hi);D=bounds(disc);N=bounds(nut)
  area=lambda a,b,z:sum(surface_moment(f)[0] for f in common_faces(a,b,2,z))
  a=area(lo,S['PRODUCT_MOUNT'],-12);h=area(hi,bolt,U[5]);gap=U[2]-D[5]+.075 # D[5] inner upper, outer upper is -10.6
  outer_top=-11+.4;feeler_gap=U[2]-outer_top
  access=[]
  # Actual annular radial access bands at +X,-X,+Y,-Y for a future feeler.
  # Width1mm over rim r4.7..5.2; .05thick at nominal outer edge gap center.
  from incremental_stage1 import box,overlap
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   cx=x+dx*5.5;cy=y+dy*5.5;g=box(cx-.5,cy-.5,outer_top+.0125,1,1,.05);conf=[]
   for k,s in S.items():
    if overlap(bounds(g),bounds(s)):
     v=common(g,s)
     if v>1e-8:conf.append(dict(part=k,mm3=v))
   access.append(dict(direction=[dx,dy],conflicts=conf))
  rows.append(dict(i=i,actual_bolt_underhead_length_mm=U[5]-b[2],tip_projection_mm=N[2]-b[2],disc_height_mm=D[5]-D[2],disc_volume_mm3=volume(disc),analytical_disc_volume_mm3=math.pi*(5**2-2.6**2)*.4,lower_seat_mount_area_mm2=a,upper_seat_head_area_mm2=h,outer_rim_feeler_gap_mm=feeler_gap,feeler_approach_probes=access,source_reference_force_N=[193.325,261.25],conditional_bolt_core_stress_MPa=[193.325/14.2,261.25/14.2],conditional_mount_mean_pressure_MPa=[193.325/a,261.25/a],conditional_head_mean_pressure_MPa=[193.325/h,261.25/h],actual_installed_clamp_N=None,qualification='Conditional nominal reference stress only; spring edge contact, seat bending, flatness/process and material allowables unqualified.'))
 checks=dict(exact102_input_hashes=True,nominal30mm=all(abs(r['actual_bolt_underhead_length_mm']-30)<1e-5 for r in rows),projection_above_prior4_7=all(r['tip_projection_mm']>4.7 for r in rows),actual_disc_height=all(abs(r['disc_height_mm']-.475)<1e-5 for r in rows),conical_volume=all(abs(r['disc_volume_mm3']-r['analytical_disc_volume_mm3'])<1e-7 for r in rows),actual_pressure_seats=all(r['lower_seat_mount_area_mm2']>0 and r['upper_seat_head_area_mm2']>0 for r in rows),one_radial_feeler_probe_clear_per_stack=all(any(not q['conflicts'] for q in r['feeler_approach_probes']) for r in rows))
 dump(out/'rows.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_INDICATOR_STACK_DIMENSION_AND_CONDITIONAL_LOAD_AUDIT',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),checks=checks,rows=ref(out/'rows.json'),spring_bolt_compliance=dict(reference_75pct_force_N=209,nominal_spring_tangent_N_per_mm=672.1978021978022,bolt_E_MPa=200000,bolt_As_mm2=14.2,bolt_free_length_reference_mm=16.475,bolt_axial_reference_N_per_mm=200000*14.2/16.475,meaning='Nominal normalized DIN-shape sensitivity only, not identified current joint law or new FEM operator.'),accepted_complete_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['No old positivepreloadfield adopted: it failed and new nonlinear spring changes joint law. No clamp-demand adequacy certified.','Reference tolerance193.325..261.25N only at manufacturer75percent test deflection, not entireheightinterval or installed retained preload. Individual assembled stack calibration/loadcycle needed.','Radial probes are finite accessibility checks; no real feeler continuous sweep or exact calibrated height acceptance.','All22 unqualified; mesh/time/globalenergy/fullstroke/protectedpeak and physical material/source conformity open.']))
 print(json.dumps(dict(checks=checks,rows=rows)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
