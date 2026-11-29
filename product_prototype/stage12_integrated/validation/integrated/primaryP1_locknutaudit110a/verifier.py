"""Independent finite terminal locknut assembly and whole-turn access audit.
Nominal conservative vendor envelope, never a helical/prevailing torque model.
"""
import sys,json,shutil,math,itertools
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,common,overlap,cyl,cut,volume
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepCheck import BRepCheck_Analyzer
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';d=json.loads(cp.read_text());old=json.loads((ROOT/'cad/exports/primaryP1_keyseat109a/definition.json').read_text());S={k:read(REPO/r['path']) for k,r in d['part_references'].items()};bb={k:bounds(s) for k,s in S.items()};rows=[];sweeps=[]
for y in [-9.5,9.5]:
 stop();bolt='F0_TERMINAL_FLUSH_BOLT_'+str(y);nut='F0_TERMINAL_FLUSH_NUT_'+str(y);b=bb[bolt];n=bb[nut];pitch=.5;seat=54.;area=sum(surface_moment(f)[0] for f in common_faces(S[nut],S['F0_TERMINAL_BACK'],0,seat));tip=b[3]-n[3];passage=cyl(1.5,(seat,y,-88),n[3]-seat,(1,0,0));through_volume=volume(passage);commonshaft=common(passage,S[bolt]);nylon=volume(cyl(1.5,(56.4,y,-88),1.6,(1,0,0)));nylonshaft=common(cyl(1.5,(56.4,y,-88),1.6,(1,0,0)),S[bolt]);rows.append(dict(part=nut,bolt=bolt,nut_bounds_mm=n,bolt_tip_X_mm=b[3],underhead_X_mm=47.2,grip_mm=seat-47.2,nut_axial_mm=n[3]-n[0],nominal_tip_mm=tip,nominal_tip_pitches=tip/pitch,entire_nut_height_shaft_coverage_relative_error=abs(commonshaft/through_volume-1),entire_potential_nylon_crown_shaft_coverage_relative_error=abs(nylonshaft/nylon-1),finite_nut_bearing_area_mm2=area,minimum_thread_engagement_mm=None,guaranteed_nylon_engagement=False,installed_prevailing_torque_Nmm=None,physical_preload_N=None))
 # Circumscribed annular sweep bounds every angle of a5.5AF hex nut, not angle samples.
 # Shaft/nut pair are intentional clearance-envelope thread models, no force tie.
 for x,L,name in [(54.,4.,'entire_installed_rotation'),(54.,24.,'entire_axial_installation_and_rotation')]:
  sweep=cut(cyl(5.5/math.sqrt(3),(x,y,-88),L,(1,0,0)),cyl(1.5,(x,y,-88),L,(1,0,0)));hits=[];queries=0
  for k,s in S.items():
   if k in [bolt,nut]:continue
   if overlap(bounds(sweep),bb[k]):
    queries+=1;v=common(sweep,s)
    if v>1e-8:hits.append(dict(part=k,common_mm3=v))
  sweeps.append(dict(nut=nut,name=name,queries=queries,hits=hits,outer_radius_mm=5.5/math.sqrt(3),X_range_mm=[x,x+L],scope='Conservative wholeturn/axialtransit volume; no torque/tolerance/selectedtool proof'))
checks=dict(exact102_identity=all(ref(REPO/r['path'])==r for r in d['part_references'].values()),only_two_nuts_changed=[k for k in S if d['part_references'][k]!=old['part_references'][k]]==['F0_TERMINAL_FLUSH_NUT_-9.5','F0_TERMINAL_FLUSH_NUT_9.5'],both_full_max_height_shaft_passage=max(r['entire_nut_height_shaft_coverage_relative_error'] for r in rows)<1e-8,both_potential_crown_full_passage=max(r['entire_potential_nylon_crown_shaft_coverage_relative_error'] for r in rows)<1e-8,nominal_two_pitch_projection=min(r['nominal_tip_pitches'] for r in rows)>2,positive_finite_bearing=min(r['finite_nut_bearing_area_mm2'] for r in rows)>0,continuous_axial_rotation_envelopes_clear=all(not r['hits'] for r in sweeps))
dump(out/'summary.json',dict(status='ACTUAL_P1_DIN985_TERMINAL_GEOMETRY_AND_CONSERVATIVE_WHOLETURN_ASSEMBLY_AUDIT_NOT_RELEASE',task_id='goal_primary_keyseat109a_finished_cable_nipple_interface_and_retained_terminal110',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),source_review=d['source_review'],rows=rows,sweeps=sweeps,checks=checks,criteria_unchanged=True,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Full4mmhex conservatively bounds source crown, not exactvendorCAD/nylonthread or rotationalfriction.','Original M3x12 major cylinder passes whole4mm nut and1.2mm beyond; chamfer/runout/6g6H/tolerance/nylon-position unknown, so no guaranteedfullthread/retainedclamp certificate.','Allmetal geometric volume is not composite physicalmass; supplier1g nominal used separately with explicitcentroid assumption.','Actual loadedwire/counterbody/deformedbolt and assemblytool sequence need separate evidence.']))
print(json.dumps(dict(checks=checks,rows=rows,sweeps=sweeps)));sys.exit(0 if all(checks.values()) else 2)
