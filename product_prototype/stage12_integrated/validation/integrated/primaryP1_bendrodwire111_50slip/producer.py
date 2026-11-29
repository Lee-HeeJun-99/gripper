"""Actual P1 fullfinite cable CAD prebuild at recoupled carrier pose."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from primary_cable_solid111c import build
from primary_finite_cable111b import TASK,CP
from primary_islands92c import stop
from incremental_stage1 import export,volume,solid_count
from OCP.BRepCheck import BRepCheck_Analyzer
stop();tag,source,label=sys.argv[1:];out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'carrier.json';c=json.loads(src.read_text());r=json.loads((src.parent/'cases.json').read_text())[0];wire,rr,eta=build(np.array(c['exit_mm']),np.array(c['drum_contact_mm']),np.array(c['rotations'][2]),r['tension_N'],out,label);export(wire,out/'COMPLETE_WIRE');f=json.loads((out/'finite_cable_field.json').read_text());checks=dict(valid=BRepCheck_Analyzer(wire).IsValid(),one_continuous_solid=solid_count(wire)==1,preserved_wholelength=abs(f['whole_route_length_error_mm'])<1e-9,wholevolume=abs(volume(wire)/(np.pi*.25**2*f['original_whole_route_length_mm'])-1)<1e-6)
dump(out/'summary.json',dict(status='ACTUAL_P1_CONTINUOUS_FINITE_BENDING_COMPLETE_CABLE_CAD_NOT_FULL_PRODUCT_EQUILIBRIUM',task_id=TASK,candidate_reference=ref(CP),source_carrier=ref(src),producer=ref(out/'producer.py'),sweep=ref(ROOT/'scripts/primary_cable_solid111c.py'),actual_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],complete_wire=ref(out/'COMPLETE_WIRE.step'),finite_field=ref(out/'finite_cable_field.json'),rotor_R=rr.tolist(),rotor_angle_rad=eta,volume_mm3=volume(wire),checks=checks,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Sameactualnipple/wholewire/.5mmenvelope/freefinishedlength, no outletgap. Carrier recoupled heldrod; fullrod/Frame/drum bending contact still unresolved.','Fixedbinormal pipe through solved3Dcurve uses sourcebackeddiameter only; not source EI/bend/fill/retention. Meshinterpolation and free-to-wrap moment continuity require audit.']))
print(checks,flush=True);sys.exit(0 if all(checks.values()) else 2)
