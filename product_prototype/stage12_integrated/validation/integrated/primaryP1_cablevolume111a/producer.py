"""Independent integration contrast for actual new swept P1 cable solids.
Default producerFAIL is immutable; adaptive integration cannot override it.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_finite_cable111b import TASK,CP
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,volume,solid_count
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');rows=[]
for source in ['primaryP1_cablebuild111_50slip','primaryP1_cablebuild111c_30slip','primaryP1_cablebuild111c_40slip','primaryP1_cablebuild111c_50slip','primaryP1_cablebuild111c_50locked']:
 src=ROOT/'validation/integrated'/source;f=json.loads((src/'finite_cable_field.json').read_text());original=json.loads((src/'summary.json').read_text())
 for part,expected in [('FINITE_FREE_CABLE',f['lead_expected_volume_mm3']),('COMPLETE_WIRE',np.pi*.25**2*f['original_whole_route_length_mm'])]:
  stop();path=src/(part+'.step');shape=read(path);values=[]
  for eps in [None,1e-7,1e-10]:
   p=GProp_GProps()
   if eps is None:BRepGProp.VolumeProperties_s(shape,p)
   else:BRepGProp.VolumeProperties_s(shape,p,eps,True,False)
   values.append(dict(eps=eps,volume_mm3=p.Mass(),relative_error=float(p.Mass()/expected-1)))
  rows.append(dict(source=ref(src/'summary.json'),part=ref(path),expected_mm3=expected,integration=values,valid=BRepCheck_Analyzer(shape).IsValid(),solid_count=solid_count(shape),original_checks=original['checks'],original_producer_volume_mm3=original['volume_mm3'],original_pass_unchanged=original['checks']['wholevolume']))
dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CABLE_BREP_INTEGRATION_CONTRAST_ORIGINAL_DEFAULT_FAILURES_PRESERVED',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),rows=rows,newly_qualified_system_gate_ids=[],whole_system_release=False,criteria_unchanged=True,limitations=['Reimported STEP and adaptiveintegration are independent diagnostics of same actualnewsolids; no substitution for original producerdefaults or wholemodel physicalvalidation.','Originalrelative1e-6defaultvolumeFAIL remains FAIL. No adjustedtolerance/pair omission/new volumecriterion or thresholdrelaxation.','A sweepvolume match does not establish force/curvature/swage retention/cablemetalfill/globalenergy closure.']))
print([(r['part']['path'],r['integration']) for r in rows])
