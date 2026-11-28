"""Read-only pinned golden audit; no localpartialresult transfers torelease."""
import json,sys,shutil
from baseline_registry import ROOT,ref,dump
from integrated_release_gate import audit
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py')
b=json.loads((ROOT/'CURRENT_BASELINE.json').read_text());c=json.loads((ROOT/'models/integrated_contract.json').read_text());r=audit(b,c);r.update(producer=ref(out/'producer.py'),gate=ref(ROOT/'scripts/integrated_release_gate.py'),baseline=ref(ROOT/'CURRENT_BASELINE.json'),contract=ref(ROOT/'models/integrated_contract.json'),primary_candidate=ref(ROOT/'cad/exports/primaryP1_standardclamp89b/definition.json'),primary_candidate_scope='Unchangedofficialgoldenbaselineauditonly; currentP1standardclamp89b independently22UNQUALIFIED. No physicalPASS transferred.')
dump(out/'summary.json',r);print(json.dumps(dict(status=r['status'],error_count=len(r['errors']))));sys.exit(0 if not r['errors'] else 2)
