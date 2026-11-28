import sys,pathlib
sys.path[:0]=['product_prototype/stage1_manufacturing/scripts','/tmp/regrip_stage1_ocp']
from incremental_stage1 import read,bounds,export,volume,solid_count
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopExp import TopExp
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepCheck import BRepCheck_Analyzer
S=read('product_prototype/stage12_integrated/cad/exports/primaryP1_crossbar96d/F0_TERMINAL_FRONT.step');mp=TopTools_IndexedMapOfShape();TopExp.MapShapes_s(S,TopAbs_EDGE,mp);f=BRepFilletAPI_MakeFillet(S)
for i in range(1,mp.Extent()+1):
 e=TopoDS.Edge_s(mp.FindKey(i));a=BRepAdaptor_Curve(e);b=bounds(e)
 if a.GetType()==GeomAbs_Circle and abs(a.Circle().Radius()-.5)<1e-8 and abs(abs(b[1])-5.7)<1e-8 and abs(b[4]-b[1])<1e-8 and a.LastParameter()-a.FirstParameter()>4.:print('add',i);f.Add(.4,e)
f.Build();print('done',f.IsDone())
if f.IsDone():
 s=f.Shape();print('vol',volume(S),volume(s),'valid',BRepCheck_Analyzer(s).IsValid(),'solids',solid_count(s));export(s,pathlib.Path('/tmp/filletedbar96'))
