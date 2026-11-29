"""Read-only full original-stage byte preservation audit against receipt."""
import json,time,hashlib,resource
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,dump
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));start=time.monotonic();p=ROOT/'validation/integrated/primary_cycle115_record';d=json.loads((p/'start_receipt.json').read_text());mutable={'product_prototype/stage12_integrated/'+x for x in ['NEXT_TASK.json','PRIMARY_PRODUCT.json','CURRENT_CANDIDATE.json','INTEGRATED_TASKS.json','CHECKPOINT.md','README_CURRENT.md','AUTONOMOUS_RESUME.md']};checked=0;changed=[];missing=[]
for name,digest in d['initial_files'].items():
 if name in mutable or '115' in name:continue
 if time.monotonic()-start>400:raise RuntimeError('Preservation audit bounded timeout; do not certify complete')
 f=REPO/name
 if not f.is_file():missing.append(name);continue
 if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:changed.append(name)
 checked+=1
result=dict(status='ORIGINAL_STAGE_BYTES_PRESERVATION_AUDIT',original_noncycle_stage_files_checked=checked,changed=changed,missing=missing,all_original_noncycle_stage_bytes_preserved=not changed and not missing,scope='All stage1/stage2/stage12 source-receipt files except declared mutable current-state records and this-cycle115 owned paths; runtime excluded by receipt. Four common reports preserved in prior copies.',elapsed_s=time.monotonic()-start,source_receipt=ref(p/'start_receipt.json'),producer=ref(Path(__file__)))
dump(p/'preservation_audit.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ['source_receipt','producer']}));assert not changed and not missing
