"""Actual same-product Back key takeup and finite standard-nut footprint.
Exact rigid clearance pose; no finite elastic/contact or retained clamp claim.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
from primary_module_design import Ry
from primary_tabs_independent80 import independent
from primary_mass_load110 import props
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,bounds,overlap,common,export
from primary_anchor_contact38 import common_faces,surface_moment
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';D=json.loads(cp.read_text());S={k:read(REPO/r['path']) for k,r in D['part_references'].items()};back=translate(S['F0_TERMINAL_BACK'],0,0,-.05);export(back,out/'BACK_RIGID_KEY_TAKEUP');hits=[];queries=0
for k,s in S.items():
 if k=='F0_TERMINAL_BACK':continue
 stop()
 if overlap(bounds(back),bounds(s)):
  queries+=1;v=common(back,s)
  if v>1e-8:hits.append(dict(part=k,common_mm3=v))
keyfaces=common_faces(S['F0_TERMINAL_FRONT'],back,2,-84.4);keys=[]
for y in [-12.5,12.5]:
 fs=[f for f in keyfaces if abs(surface_moment(f)[1][1]-y)<1];keys.append(dict(Y_mm=y,shared_upper_key_planar_area_mm2=sum(surface_moment(f)[0] for f in fs)))
nuts=[]
for y in [-9.5,9.5]:
 k='F0_TERMINAL_FLUSH_NUT_'+str(y);fs=common_faces(S[k],back,0,54.);aa=[surface_moment(f) for f in fs];area=sum(q[0] for q in aa);centroid=sum(q[0]*np.array(q[1]) for q in aa)/area;nuts.append(dict(part=k,settled_Back_nut_bearing_area_mm2=area,area_centroid_mm=centroid.tolist(),bolt_axis_mm=[54.,y,-88.],relative_Back_hole_center_offset_Z_mm=.05,nominal_radial_shank_clearance_remaining_mm=.15,source_thread_flank_contact_solved=False,axial_only_connector_cannot_carry_nut_gravity=True))
V,C,I=props(back);w=V*2700e-9*9.80665;pressure=[]
for deg in [30,40,50]:
 src=ROOT/'validation/integrated'/('primaryP1_currentgeometry110_'+str(deg))/'cases.json';r=json.loads(src.read_text())[0];dd,_,_=independent(np.array(r['state']),r['mesh']);R=Ry(dd[0][1][-1]);g=R.T@np.array([0,0,-9.80665]);F=V*2700e-9*g;area=sum(q['shared_upper_key_planar_area_mm2'] for q in keys);pressure.append(dict(deg=deg,Back_conditional_mass_kg=V*2700e-9,Back_local_gravity_N=F.tolist(),necessary_mean_upperkey_pressure_MPa=abs(F[2])/area,minimum_peak_pressure_MPa=abs(F[2])/area,actual_peak_pressure_MPa=None,material_allowable_MPa=None,rigid_zero_preload_nut_gravity_missing_in_axial_connector_N=.002*9.80665,scope='Necessary BackZgravity pressure lowerbound only; not actual distribution/finite equilibrium/sourcecapacity. Nut gravity is an explicitly unresolved thread/bore/friction loadpath, never cancelled.'))
checks=dict(all102_source_identity=all(ref(REPO/r['path'])==r for r in D['part_references'].values()),rigid_Back_takeup_allpart_clear=not hits,actual_two_positive_key_faces=all(q['shared_upper_key_planar_area_mm2']>0 for q in keys),both_finite_nut_bearing_faces=all(q['settled_Back_nut_bearing_area_mm2']>0 for q in nuts))
dump(out/'summary.json',dict(status='ACTUAL_P1_LOCKNUT_AND_KEY_TAKEUP_GEOMETRY_NECESSARY_SELFWEIGHT_LOADPATH_NOT_RELEASE',task_id='goal_primary_keyseat109a_finished_cable_nipple_interface_and_retained_terminal110',candidate_reference=ref(cp),producer=ref(out/'producer.py'),rigid_Back_takeup_CAD=ref(out/'BACK_RIGID_KEY_TAKEUP.step'),translation_mm=[0,0,-.05],exact_queries=queries,intersections=hits,key_faces=keys,nut_faces=nuts,necessary_load_bounds=pressure,checks=checks,criteria_unchanged=True,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Exact rigid Back pose keeps nuts andbolts on original axes; real settledBack and shifted bore/finiteannulus explicit. Not computed elasticsolid or dynamicpath.','No retainedpreload/friction invoked. Locknut composite weight cannot be put into axialonly bearing without actual thread/bending/bore/finitepressure model.','Sourceprevailingtorque/proof, preload, temperature/reuse, sourceplateallowable, curvedkeycontacts, fullfinite equilibrium/mesh/globalenergy remain absent.']))
print(json.dumps(dict(checks=checks,keys=keys,nuts=nuts,necessary_load_bounds=pressure)));sys.exit(0 if all(checks.values()) else 2)
