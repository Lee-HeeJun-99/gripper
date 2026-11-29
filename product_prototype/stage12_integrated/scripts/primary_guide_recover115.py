"""Re-evaluate preserved MINPACK state after output failure, no new solve or success claim."""
import sys,json,numpy as np
from scipy.optimize import OptimizeResult
import primary_guide_interval115f as run
from baseline_registry import ROOT,ref,dump
out,archive,seed,cells=sys.argv[1:];src=ROOT/'validation/integrated'/archive/'root_linearization.npz';saved=np.load(src)
def preserved(*args,**kwargs):
 return OptimizeResult(x=saved['x'],success=False,nfev=0,fjac=saved['fjac'],r=saved['r'],message='Archived numerical state after serialization failure; solver status UNKNOWN, no new solve')
run.root=preserved
code=run.main(out,cells,seed,'1')
dump(ROOT/'validation/integrated'/out/'recovery_metadata.json',dict(archive=ref(src),producer=ref(__import__('pathlib').Path(__file__)),no_new_numerical_solve=True,archived_solver_status='UNKNOWN',not_counted_as_success=True,physical_quantities_recomputed=True))
sys.exit(code)
