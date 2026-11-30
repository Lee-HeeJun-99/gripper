"""Run the generated load-cut helper with the stage12 source directory loaded."""
import runpy
import sys
from pathlib import Path

from baseline_registry import ROOT

helper = (ROOT / 'validation/integrated/primaryP1_module118b_loadchain_input2/run_loadchain.py').resolve()
assert helper.is_file()
sys.argv = [str(helper), *sys.argv[1:]]
runpy.run_path(str(helper), run_name='__main__')
