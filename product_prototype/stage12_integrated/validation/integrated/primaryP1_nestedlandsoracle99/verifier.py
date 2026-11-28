"""Independent actual STEP surface-distance oracle for nested carrier contact.
Deliberately tests the first incorrect contact-point sign/radius as negative control.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
from primary_module_design import tr
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,export
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.gp import gp_Pnt
from build_stage1 import compound

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());rod=ROOT/'validation/integrated/primaryP1_nestedrod99a/cases.json';r=json.loads(rod.read_text())[0];d=np.array(r['actual_swivel_shift_XZ_m'])/.00013;d=np.array([d[0],0,d[1]]);keys=['F0_TERMINAL_FRONT','F0_SWIVEL_AXLE','F0_SWIVEL_SLEEVE','F0_SWIVEL_LOWER','F0_SWIVEL_UPPER'];parts={k:read(REPO/D['part_references'][k]['path']) for k in keys};assert all(ref(REPO/x)==D['part_references'][k] for k,x in [(k,D['part_references'][k]['path']) for k in keys]);shifts={'F0_TERMINAL_FRONT':0.,'F0_SWIVEL_AXLE':.1,'F0_SWIVEL_SLEEVE':.11,'F0_SWIVEL_LOWER':.13,'F0_SWIVEL_UPPER':.13}
 def faces(k,radius):
  rows=[];it=TopExp_Explorer(parts[k],TopAbs_FACE)
  while it.More():
   f=TopoDS.Face_s(it.Current());a=BRepAdaptor_Surface(f)
   if 'Cylinder' in str(a.GetType()):
    c=a.Cylinder();p=c.Location()
    if abs(c.Radius()-radius)<1e-9 and abs(c.Axis().Direction().Y())>1-1e-9 and np.linalg.norm(np.array([p.X(),p.Z()])-[43,-92])<1e-8:rows.append(tr(f,np.eye(3),shifts[k]*d))
   it.Next()
  assert rows;return rows
 front=faces(keys[0],1.1);shaft=faces(keys[1],1);sleeve_in=faces(keys[2],1.01);sleeve_out=faces(keys[2],1.5);swivel=faces(keys[3],1.52)+faces(keys[4],1.52);domains={'Front_to_shaft':(front,shaft),'shaft_to_sleeve':(shaft,sleeve_in),'sleeve_to_swivel':(sleeve_out,swivel)}
 def distance(p,fs):
  v=BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float,p))).Vertex();return min(BRepExtrema_DistShapeShape(v,f).Value() for f in fs)
 rows=[]
 for source,accepted in [('primaryP1_nestedlands99a',False),('primaryP1_nestedlands99b',True)]:
  src=ROOT/'validation/integrated'/source/'contacts.json';cases=json.loads(src.read_text());tested=[]
  for case in cases:
   for c in case['contacts']:
    if c['multiplier_N']<=1e-9:continue
    a,b=domains[c['interface']];p=c['point_mm'];tested.append(dict(interface=c['interface'],eccentricity_mm=case['eccentricity_mm'],point_mm=p,owner_distance_mm=distance(p,a),child_distance_mm=distance(p,b)))
  maxerr=max(max(q['owner_distance_mm'],q['child_distance_mm']) for q in tested);rows.append(dict(source=ref(src),accepted_contact_geometry=accepted,maximum_exact_STEP_surface_distance_mm=maxerr,witnesses=tested))
 export(tr(parts['F0_SWIVEL_SLEEVE'],np.eye(3),.11*d),out/'LOADED_SLEEVE_LOCAL');export(compound([tr(parts[k],np.eye(3),.13*d) for k in ['F0_SWIVEL_LOWER','F0_SWIVEL_UPPER']]),out/'LOADED_SWIVEL_LOCAL')
 checks=dict(corrected_actual_STEP_contacts=max(q['maximum_exact_STEP_surface_distance_mm'] for q in rows if q['accepted_contact_geometry'])<1e-9,wrong_sign_radius_negative_control_detected=min(q['maximum_exact_STEP_surface_distance_mm'] for q in rows if not q['accepted_contact_geometry'])>1e-6)
 dump(out/'surface_distances.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_NESTED_CONTACT_POINT_INDEPENDENT_STEP_ORACLE_NOT_PRESSURE_RELEASE',task_id='goal_primary_relief97a_seated_shaft_finite_hardware_re_equilibrium_and_drive99',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),rod=ref(rod),checks=checks,distances=ref(out/'surface_distances.json'),rejected_initial_point_distance_mm=rows[0]['maximum_exact_STEP_surface_distance_mm'],accepted_corrected_point_distance_mm=rows[1]['maximum_exact_STEP_surface_distance_mm'],loaded_CAD=[ref(out/name) for name in ['LOADED_SLEEVE_LOCAL.step','LOADED_SLEEVE_LOCAL.stl','LOADED_SWIVEL_LOCAL.step','LOADED_SWIVEL_LOCAL.stl']],whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Only active rigidcontactwitnesspoints tested against finite actualcylinderfaces; allfiveprescribedeccentricitycases. The actualcable is only y0. No pressure distribution, deformation/CCD/strength qualification.','Initial99a points used external side/radius for inner sleeve/swivel walls; sixwrench cannot detect a collinear radialpoint error. Allinitialdata preserved and excluded from acceptedcontactgeometry.99b corrects sign/radius and this independentSTEP oracle checks it.']))
 print(json.dumps(dict(checks=checks,rejected_mm=rows[0]['maximum_exact_STEP_surface_distance_mm'],corrected_mm=rows[1]['maximum_exact_STEP_surface_distance_mm'])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
