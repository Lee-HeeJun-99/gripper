exec(open('/tmp/inspect96.py').read().split('e=TopExp_Explorer')[0])
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopExp import TopExp
from incremental_stage1 import volume,solid_count,export
from OCP.BRepCheck import BRepCheck_Analyzer
mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(S,TopAbs_EDGE,mp);f=BRepFilletAPI_MakeFillet(S)
for i in range(1,mp.Extent()+1):
 ed=TopoDS.Edge_s(mp.FindKey(i));b=bounds(ed)
 if (abs(b[0]-49)<.01 and abs(b[3]-49)<.01 and abs(b[2]+84)<.01 and abs(b[5]+84)<.01) or (abs(b[0]-28)<.01 and abs(b[3]-28)<.01 and abs(b[2]+104)<.01 and abs(b[5]+104)<.01):
  print(i,b);f.Add(.5,ed)
f.Build();print('done',f.IsDone());s=f.Shape();print(volume(S),volume(s),solid_count(s),BRepCheck_Analyzer(s).IsValid());export(s,__import__('pathlib').Path('/tmp/rounded96'))
