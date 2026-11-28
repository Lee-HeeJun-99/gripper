import sys,json
sys.path[:0]=['product_prototype/stage12_integrated/scripts','product_prototype/stage1_manufacturing/scripts','/tmp/regrip_stage1_ocp']
from incremental_stage1 import read,bounds
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
D=json.load(open('product_prototype/stage12_integrated/cad/exports/primaryP1_gusset92a/definition.json'));S=read(D['part_references']['F0_TERMINAL_FRONT']['path']);e=TopExp_Explorer(S,TopAbs_EDGE);i=0
while e.More():
 ed=TopoDS.Edge_s(e.Current());b=bounds(ed)
 if (abs(b[0]-49)<.01 and abs(b[3]-49)<.01 and abs(b[2]+84)<.01 and abs(b[5]+84)<.01) or (abs(b[0]-28)<.01 and abs(b[3]-28)<.01 and abs(b[2]+104)<.01 and abs(b[5]+104)<.01):print(i,b)
 i+=1;e.Next()
print('bounds',bounds(S))
