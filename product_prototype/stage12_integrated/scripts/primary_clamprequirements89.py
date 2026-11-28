"""Actual P1 saved contact resultants and required nominal stresses, no capacity."""
import json,sys,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump,sha
from primary_anchor_contact38 import H
from primary_groundlands88c import PORTS

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 src=ROOT/'validation/integrated/primaryP1_groundfinite89_h6n2';s=json.loads((src/'summary.json').read_text());cp=REPO/s['candidate_reference']['path'];d=json.loads(cp.read_text());assert ref(cp)==s['candidate_reference'] and all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values())
 base=(REPO/s['base']['path']).parent;geo=json.loads((base/'geometry.json').read_text());extra=json.loads((src/'added_points.json').read_text());ports=[];areas=np.zeros(4)
 for p in geo['patches']:
  point=np.array(p['actual_centroid_mm']);normal=np.array(p['direction']);label=p['label']
  if label.startswith('M5'):
   i=int(label.split('_')[1]);point=np.r_[PORTS[i],-12];group='bolts'
  elif label=='seat':
   i=int(np.argmin([np.linalg.norm(point[:2]-q) for q in PORTS]));areas[i]+=p['actual_area_mm2'];group='land'+str(i)
  else:group='keys'
  ports.append((point,normal,group))
 for p in extra['points']:
  point=np.array(p['point_mm']);normal=np.array(p['normal'])
  if abs(normal[2])>.9:
   i=int(np.argmin([np.linalg.norm(point[:2]-q) for q in PORTS]));assert np.linalg.norm(point[:2]-PORTS[i])<=6.000001;group='land'+str(i)
  else:group='keys'
  ports.append((point,normal,group))
 loads=json.loads((ROOT/'validation/integrated/primaryP1_finitearealoadpath85c/loads.json').read_text());rows=[]
 for r in json.loads((src/'rows.json').read_text()):
  x=np.array(r['contact_force_N']);assert len(x)==len(ports);w={k:np.zeros(6) for k in ['keys','bolts']+['land'+str(i) for i in range(4)]}
  for F,(p,n,g) in zip(x,ports):w[g]+=H(p)@(F*n)
  load=next(q for q in loads if q['command_deg']==r['command_deg']);rw=np.array(load['root_applied_sixwrench_N_Nmm']);mw=np.array(load['motor_applied_at_mount_origin_sixwrench_N_Nmm']);rw[3:]+=np.cross([64.1,0,-7],rw[:3]);mw[3:]+=np.cross([30.1,-6,-20],mw[:3]);res=sum(w.values())+rw+mw
  head=[q['head_seat_area_mm2'] for q in d['standard_stacks']];nut=[q['nut_seat_area_mm2'] for q in d['standard_stacks']]
  P=np.array(r['bolt_tension_N']);landF=np.array([w['land'+str(i)][2] for i in range(4)])
  checks=dict(all_six_balance=float(abs(res).max())<1e-8,positive_land_forces=float(landF.min())>=-1e-8,source_identity=True)
  rows.append(dict(case=r['case'],reaction_sixwrench_by_mechanism={k:v.tolist() for k,v in w.items()},direct_world_residual_N_Nmm=res.tolist(),land_area_after_takeup_mm2=areas.tolist(),land_compression_N=landF.tolist(),mean_land_pressure_requirement_MPa=(landF/areas).tolist(),bolt_tension_N=P.tolist(),nominal_M5_As14_2_stress_requirement_MPa=(P/14.2).tolist(),head_mean_pressure_requirement_MPa=(P/head).tolist(),nut_mean_pressure_requirement_MPa=(P/nut).tolist(),checks=checks,producer_reference_accepted=r['accepted_conditional_reference'],capacity_qualified=False,source_class8_8_nominal_proof_load_N=8230,source_class8_8_proof_utilization=(P/8230).tolist(),proof_interpretation='Nominal class8.8 source table only; not jointallowable or strengthcredit for failed references.'))
 dump(out/'rows.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_FOUR_LAND_KEY_BOLT_SIXWRENCH_AND_STRESS_REQUIREMENTS_NOT_CAPACITY',candidate_reference=ref(cp),task_id=s['task_id'],source=ref(src/'summary.json'),producer=ref(out/'producer.py'),rows=ref(out/'rows.json'),checks=all(all(q['checks'].values()) for q in rows),whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Actual saved conditional contactforces, not installed jointforces; no hardware or capacity.','Mean pressure is force/actualfinitearea, not peakstress. Pointforces can be singular; no local strength or fatigue certificate.','New M5class8.8 supplier intent and class8nut do not certify installedhardware. Nominalproof comparison only; actualhead/nut/core/threads/locking/preload/process remain unqualified.']))
 print(json.dumps(rows),flush=True);return 0 if all(all(q['checks'].values()) for q in rows) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
