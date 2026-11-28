import sys,json,shutil
from baseline_registry import ROOT,REPO,ref,dump
from primary_keeper_finite72 import meshpart
from primary_motor_bearing_wrenches import faces
sys.path.insert(0,str(ROOT.parent/'stage1_manufacturing/scripts'))
from incremental_stage1 import read,bounds
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder,GeomAbs_Plane
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';d=json.loads(cp.read_text());rows=[]
for name in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']:
 for f in faces(read(REPO/d['part_references'][name]['path'])):
  ad=BRepAdaptor_Surface(f);r=dict(part=name,bounds=bounds(f),type=str(ad.GetType()))
  if ad.GetType()==GeomAbs_Cylinder:
   cy=ad.Cylinder();o=cy.Location();a=cy.Axis().Direction();r.update(radius=cy.Radius(),center=[o.X(),o.Y(),o.Z()],axis=[a.X(),a.Y(),a.Z()])
  rows.append(r)
dump(out/'surfaces.json',rows);dump(out/'summary.json',dict(status='ACTUAL_TERMINAL_SURFACE_INVENTORY_NOT_RELEASE',candidate_reference=ref(cp),surfaces=ref(out/'surfaces.json'),newly_qualified_system_gate_ids=[],whole_system_release=False));print(json.dumps([r for r in rows if 'radius' in r]))
