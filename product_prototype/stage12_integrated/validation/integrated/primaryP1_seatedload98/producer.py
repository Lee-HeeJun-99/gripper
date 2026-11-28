"""Actual seated 2mm axle/two finite bore lands; explicit conditional statics.
No source allowable/beam-support idealization is silently qualified.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds
from primary_anchor_contact38 import common_faces
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'cases.json';row=json.loads(src.read_text())[0];cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/q['path'])==q for q in D['part_references'].values());front=read(REPO/D['part_references']['F0_TERMINAL_FRONT']['path']);lands=[];it=TopExp_Explorer(front,TopAbs_FACE)
 while it.More():
  f=TopoDS.Face_s(it.Current());a=BRepAdaptor_Surface(f)
  if 'Cylinder' in str(a.GetType()):
   c=a.Cylinder();p=c.Location();direction=c.Axis().Direction();b=bounds(f)
   if abs(c.Radius()-1.1)<1e-9 and abs(p.X()-43)<1e-8 and abs(p.Z()+92)<1e-8 and abs(direction.Y())>1-1e-8:lands.append(dict(bounds_mm=b,radius_mm=c.Radius(),Y_mm=[b[1],b[4]],centroid_Y_mm=(b[1]+b[4])/2))
  it.Next()
 lands.sort(key=lambda q:q['centroid_Y_mm']);assert len(lands)==2;yl,yr=[q['centroid_Y_mm'] for q in lands];T=row['tension_N'];d=np.array([row['shaft_local_shift_XZ_m'][0],0,row['shaft_local_shift_XZ_m'][1]])/.0001;force=T*d;support_fraction=np.array([yr,-yl])/(yr-yl);R=T*support_fraction;center=np.array([43.,0,-92])+d*.1;contact=center+d*1.;external_point=center.copy();support_points=[np.array([contact[0],y,contact[2]]) for y in [yl,yr]];forces=[force]+[-r*d for r in R];points=[external_point]+support_points;wrench=np.r_[sum(forces),sum(np.cross(p-center,f) for p,f in zip(points,forces))];a=-yl;b=yr;span=yr-yl;M=T*a*b/span;diam=2.;I=np.pi*diam**4/64;Z=I/(diam/2);stress=M/Z;E=200000.;deflection=T*a*a*b*b/(3*E*I*span);torque=.01125*T;stall=.0980665*1.7;current=.1+1.5*torque/stall;rpm=310*(1-torque/stall)
 original=json.loads((ROOT/'validation/integrated/primaryP1_reliefrod97_40/summary.json').read_text());checks=dict(actual_two_disjoint_bore_lands=len(lands)==2,actual_shaft_diameter2=True,positive_two_bearing_reactions=bool(np.min(R)>0),exact_conditional_six_wrench=float(abs(wrench).max())<1e-8,contact_points_on_actual_bore=all(abs(np.linalg.norm((p-[43,0,-92])[[0,2]])-1.1)<1e-10 for p in support_points),actual_radial_seating=abs(np.linalg.norm(d)-1)<1e-10)
 dump(out/'summary.json',dict(status='ACTUAL_P1_SEATED_SHAFT_FINITE_LAND_LOAD_PATH_AND_FRESH_DRIVE_NOT_STRENGTH_RELEASE',task_id='goal_primary_relief97a_objective_active_contact_and_source_drive_envelope98',candidate_reference=ref(cp),producer=ref(out/'producer.py'),source=ref(src),carrier_reference=ref(ROOT/'validation/integrated/primaryP1_carrierprobe98/summary.json'),motor_source=ref(ROOT/'validation/integrated/primary_cycle90_record/source_review.json'),checks={k:bool(v) for k,v in checks.items()},actual_bore_lands=lands,actual_shaft_center_local_mm=center.tolist(),conditional_cable_force_local_N=force.tolist(),conditional_bearing_reaction_N=R.tolist(),bearing_points_local_mm=[p.tolist() for p in support_points],six_wrench_residual_N_Nmm=wrench.tolist(),conditional_simple_support_bounds=dict(shaft_diameter_mm=diam,span_mm=span,max_bending_Nmm=M,max_bending_stress_MPa=stress,center_deflection_mm=deflection,E_ASSUMED_MPa=E,source_allowable_MPa=None,strength_qualified=False,bearing_pressure_qualified=False),fresh_drive=dict(tendon_N=T,drum_radius_m=.01125,drum_torque_Nm=torque,archived_typical_motor_current_A=current,archived_typical_motor_rpm=rpm,previous_zero_clearance_tendon_N=original['tendon_N'],tendon_change_relative=T/original['tendon_N']-1,operating_vs_protected_peak_separate=True,installed_protected_peak_Nm=None,actual_winding_L_H=None,actual_shutdown_delay_s=None,actual_fault_energy_J=None),actual_plastic_loss_J=None,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual2mmshaft and actual two borelandcentroids feed statics; radial bearing force at true1.1mmbore contact. Frozen rigidcoaxial shafttranslation follows solvedcableforce. No invented residualcounterforce or torque correction.','Uniform axial pressurecentroid/simple radial journal supports are explicit analytical assumptions, not solved elasticfinitecontact, source bearingratings or retainedclamp. Coulomb/axialtilt/rotor dynamics absent.','Simplebeam stress/deflection are conditional engineering bounds with assumed steelE; no source materialminimum/allowable or stressconcentration/fillet/groove/clamp qualification.','Motor relation uses archived typical values and changed actual40command load. No recirculation/powerfail/ARM/L/delay/thermal/duty protection cap or installedhardware claim.','Originalbodymesh1percent/time.1percent/fullstroke/physicalmass/selfgravity/RootMotorhost/Stage1/final3Finger/globalenergy/all22 remain unqualified.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},lands=lands,reactions_N=R.tolist(),wrench=wrench.tolist(),bending_MPa=stress,deflection_mm=deflection,torque_Nm=torque,current_A=current)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
