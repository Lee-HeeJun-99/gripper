import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,bounds,volume,solid_count,common
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepCheck import BRepCheck_Analyzer
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');p=ROOT/'cad/exports/primaryP1_window79d/BENCH_SUPPORT.step';s=read(p);e=TopExp_Explorer(s,TopAbs_SOLID);rows=[]
while e.More():
 q=e.Current();rows.append(dict(bounds_mm=bounds(q),volume_mm3=volume(q),valid=bool(BRepCheck_Analyzer(q).IsValid())));e.Next()
dump(out/'summary.json',dict(status='ACTUAL_FIXTURE_WINDOW_SPLIT_FAILURE_INSPECTED_NOT_RELEASE',source=ref(p),solids=solid_count(s),components=rows,whole_system_release=False));print(json.dumps(rows))
