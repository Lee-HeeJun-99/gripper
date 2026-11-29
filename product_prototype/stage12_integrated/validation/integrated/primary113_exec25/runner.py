"""Bounded single analysis execution with preserved log and exact source plan."""
import subprocess,resource,time,os,signal,json,sys,shutil
from baseline_registry import ROOT,REPO,ref,dump,sha
from pathlib import Path
assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir(exist_ok=False);shutil.copyfile(__file__,out/'runner.py')
cmd=[sys.executable,*sys.argv[2:]]
pins=json.loads((ROOT/'runtime/goal_authorized_20261127_7/ledger.json').read_text())['source_pins']
assert all(sha(REPO/k)==v for k,v in pins.items())
dump(out/'source_snapshot.json',dict(source_pins=pins,sources=[dict(path=str(f.relative_to(REPO)),SHA256=sha(f)) for stage in ['stage1_manufacturing','stage2_load_transfer','stage12_integrated'] for f in sorted((REPO/'product_prototype'/stage/'scripts').glob('*.py'))],block=os.environ.get('P1_BLOCK'),blocks=os.environ.get('P1_BLOCKS'),candidate=ref(ROOT/'cad/exports/primaryP1_locknut110a/definition.json')))
dump(out/'plan.json',dict(command=cmd,memory_limit_bytes=4*1024**3,timeout_s=420,source=ref(REPO/cmd[1]),existing_dependency_environment={'REGRIP_FAR_MM':os.environ.get('REGRIP_FAR_MM','1'),'PYTHONPATH':'/tmp/regrip_stage2_fem:/tmp/regrip_stage1_ocp','files':[dict(path=p,SHA256=sha(Path(p))) for p in ['/tmp/regrip_stage2_fem/gmsh.py','/tmp/regrip_stage2_fem/libgmsh.so.4.15']]}))
def limits():resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
t=time.monotonic();timeout=False;stop=False
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONPATH='/tmp/regrip_stage2_fem:/tmp/regrip_stage1_ocp')
with (out/'analysis.log').open('w') as f:
 p=subprocess.Popen(cmd,cwd=REPO,stdout=f,stderr=subprocess.STDOUT,preexec_fn=limits,start_new_session=True,env=env)
 while p.poll() is None:
  if time.monotonic()-t>420 or (ROOT/'runtime/STOP').exists() or (ROOT/'runtime/goal_authorized_20261127_7/STOP').exists():
   timeout=time.monotonic()-t>420;stop=(ROOT/'runtime/STOP').exists() or (ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=3)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL)
   break
  time.sleep(.2)
 p.wait()
dump(out/'execution.json',dict(command=cmd,exit_code=p.returncode,elapsed_s=time.monotonic()-t,timeout=timeout,STOP=stop,reaped=True,PID=p.pid,log=ref(out/'analysis.log')))
print((out/'execution.json').read_text())
