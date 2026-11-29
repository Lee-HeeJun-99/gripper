"""Read-only unchanged integrated release audit, writes only a unique result."""
import json,sys,shutil
from baseline_registry import ROOT,REPO,S2,ref,dump,sha
from integrated_release_gate import audit
from primary_islands92c import stop
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py')
pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins'];assert all(sha(REPO/p)==h for p,h in pins.items())
b=json.loads((ROOT/'CURRENT_BASELINE.json').read_text());c=json.loads((ROOT/'models/integrated_contract.json').read_text());d=audit(b,c);d.update(producer=ref(out/'producer.py'),unchanged_gate=ref(ROOT/'scripts/integrated_release_gate.py'),unchanged_stage2_gate=ref(S2/'scripts/stage2_release_gate.py'),baseline=ref(ROOT/'CURRENT_BASELINE.json'),contract=ref(ROOT/'models/integrated_contract.json'),primary_candidate=ref(ROOT/'cad/exports/primaryP1_keyseat109a/definition.json'),task_id='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109',source_pins_unchanged=True,primary_release=False,scope='Unchanged official baseline audit; not promotion of primary P1 scoped results to system evidence. All22 current-primary gates separately UNQUALIFIED.')
dump(out/'summary.json',d);print(json.dumps(d));sys.exit(0 if not d['errors'] else 2)
