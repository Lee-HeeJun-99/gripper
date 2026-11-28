"""Correct report row count, then freeze all actual cycle bytes for Supervisor."""
import json,hashlib,subprocess,shutil
from pathlib import Path
B=Path('product_prototype/stage12_integrated');R=B/'runtime/goal_authorized_20261127_7';O=B/'validation/integrated/primary_cycle89_record'
def rd(p):return json.loads(Path(p).read_text())
def put(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def ref(p):return dict(path=str(p),SHA256=hashlib.sha256(Path(p).read_bytes()).hexdigest())
def names(*a):return set(subprocess.check_output(['git',*a,'-z']).decode().split('\0'))-{''}
assert len(rd(B/'validation/integrated/primaryP1_groundcompliant89_h6n2/rows.json'))==16
shutil.copyfile(B/'CHECKPOINT.md',O/'checkpoint_draft89.md')
for p in [B/'CHECKPOINT.md',Path('product_prototype/reports/CHECKPOINT.md'),Path('product_prototype/reports/AUTONOMOUS_RESUME.md'),Path('reports/INTEGRATED_CURRENT_STATUS.md'),Path('reports/INTEGRATED_NEXT_TASKS.md')]:
 s=p.read_text();assert 'Eight originalaveragegap/conditionalaxialspring references plus eightL14' in s;s=s.replace('Eight originalaveragegap/conditionalaxialspring references plus eightL14','Sixteen originalaveragegap/conditionalaxialspring references plus eightL14',1);p.write_text(s)
put(O/'report_correction89.json',dict(average_gap_rows=16,finite_contact_rows=8,meaning='16 averaged references =2poses*2effectiveboltlengths*4free-shorteningforces. Corrected report count8to16; all raw data, summaries and failures unchanged.',producer=ref(Path(__file__))))
checkpoint=rd(R/'checkpoint_before89.json');ledger=rd(R/'ledger.json');assert all(ref(p)['SHA256']==h for p,h in ledger['source_pins'].items());assert not any(q.get('status')=='RUNNING' for q in rd(B/'INTEGRATED_TASKS.json')['tasks'])
r=rd(R/'save_request89.json');assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==r['expected_HEAD'];actual=names('diff','HEAD','--name-only','--no-renames')|(names('ls-files','--others','--exclude-standard')-set(checkpoint['preexisting_untracked']));r['files']=[ref(p) for p in sorted(actual)];assert all(q in r['files'] for q in r['results']);assert all(Path(q['path']).stat().st_size<=50*1024**2 for q in r['files']);put(R/'save_request89.json',r);print(json.dumps(dict(files=len(r['files']),results=len(r['results']),sourcepins_unchanged=True)))
