"""Exact union of independently owned actual P1 assembly query blocks."""
import json,sys,shutil
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cover=[];sums=[];seen={};hits=[];service=[]
for i in range(8):
 p=ROOT/'validation/integrated'/f'primaryP1_newassembly113b{i}';c=json.loads((p/'block_coverage.json').read_text());s=json.loads((p/'summary.json').read_text());cover.append(c);sums.append(ref(p/'summary.json'));hits+=s['intersections']
 for row in c['owned_completed']:
  j=row['index'];assert j%8==i and j not in seen;seen[j]=row
 for row in s['loaded_service_envelopes']:
  for hit in row['conflicts']:service.append(dict(y_mm=row['y_mm'],tool=row['name'],hit=hit))
assert len({c['total_enumerated_queries'] for c in cover})==1
N=cover[0]['total_enumerated_queries'];assert set(seen)==set(range(N))
for key in ['source_nominal','source_rod','source_carrier','source_wire']:assert all(c[key]==cover[0][key] for c in cover)
dump(out/'query_union.json',dict(total_queries=N,owned_complete=len(seen),missing=[],queries=[seen[k] for k in range(N)],source=cover[0],blocks=sums,intersections=hits,tool_conflicts=service,nominal_static_static_pairs='Not enumerated in inherited audit; current nominal candidate evidence remains separate, no blanket fullassembly certificate.'))
dump(out/'summary.json',dict(status='ACTUAL_P1_COMPLETE_LOADED_AUDIT_QUERY_UNION_REJECTED',task_id=TASK,candidate_reference=cover[0]['source_nominal'],producer=ref(out/'producer.py'),blocks=sums,query_union=ref(out/'query_union.json'),complete_queries=N,intersections=hits,service_conflicts=service,checks=dict(all_required_owned_queries_complete=True,actual_loaded_pairs_clear=not hits,service_envelopes_clear=not service),source_wire=cover[0]['source_wire'],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Exact inherited movinghardware/PET/Rail/object/wholewire/rotor/service query set plus newly required wholewire/object query. No static-static nominal audit or continuousCCD is fabricated.','Fine113wire geometriclength/volume pass is insufficient: actualnipple and object common volumes reject the directroute. No groove enlargement, clipping, wirelength change or criterion relaxation used.']))
print(json.dumps(dict(queries=N,hits=hits,tools=service)),flush=True)
