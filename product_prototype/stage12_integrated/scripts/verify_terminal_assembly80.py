"""Actual new Terminal halves assemble onto Rail tabs and sliding PET.
Finite sampled approaches, NOT swept CCD/thread/process verification.
"""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,common,bounds,overlap

def main(tag,candidate):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in d['part_references'].values());names=['F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_SKIN','F0_RAIL_L','F0_RAIL_R'];parts={k:read(REPO/d['part_references'][k]['path']) for k in names};rows=[]
 fixed=['F0_SKIN','F0_RAIL_L','F0_RAIL_R']
 for name,sign in [('F0_TERMINAL_FRONT',-1),('F0_TERMINAL_BACK',1)]:
  for dx in [20,10,5,2,1,.5,.1,0]:
   assert not(ROOT/'runtime/STOP').exists();moving=translate(parts[name],sign*dx,0,0);hits=[]
   for k in fixed:
    if overlap(bounds(moving),bounds(parts[k])):
     v=common(moving,parts[k])
     if v>1e-8:hits.append(dict(fixed=k,volume_mm3=v))
   rows.append(dict(moving=name,dx_mm=sign*dx,hits=hits))
  fixed.append(name)
 dump(out/'summary.json',dict(status='ACTUAL_TAB_TERMINAL_SAMPLED_ASSEMBLY_CLEAR' if all(not r['hits'] for r in rows) else 'ACTUAL_TAB_TERMINAL_ASSEMBLY_FAIL',candidate_reference=ref(cp),rows=rows,pose_count=len(rows),failed_poses=sum(bool(r['hits']) for r in rows),whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['BareTerminalhalf installation onto actualSkin/Rail/tabs only; downstreamswivel/fasteners/nipple/tendon threading andtoolsequence needvalidation.','Finiteapproaches,notcontinuousCCD,tolerance,threadtightening,clampingpreload orphysicalslidingfriction.']))
 return 0 if all(not r['hits'] for r in rows) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
