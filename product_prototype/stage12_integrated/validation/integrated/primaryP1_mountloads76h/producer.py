"""Actual P1 mount interface necessary statics and sampled installation.
External100g load allocation is explicit hypothetical3finger contact, not an
accepted physical grasp. No unmeasured mass or friction is assigned zero.
"""
import json,sys,shutil,itertools,math
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,cyl,translate,common,bounds,overlap,solid_count
from primary_module_design import route
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag,candidate,product_result):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'summary.json';d=json.loads(cp.read_text());parts={n:read(REPO/r['path']) for n,r in d['part_references'].items()};assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());prod=json.loads((REPO/product_result).read_text());assert prod['candidate']==ref(cp);loads=json.loads((REPO/prod['loads']['path']).read_text());ports=np.array(d['mount_ports_xy_mm']);origin=np.array([30.,-6.,-20.]);points=[];normals=[];labels=[]
 # Compression face rails sampled only at points lying on both finite faces.
 for x in [-32,30,92]:
  for y in [-53,40]:points.append([x,y,-20]);normals.append([0,0,1]);labels.append('face_compression')
 # Explicit connector tensions at physical screw axes, no transverse tie.
 for x,y in ports:points.append([x,y,-20]);normals.append([0,0,-1]);labels.append('M5_axial_connector_UNQUALIFIED')
 # Necessary contact cone AFTER positive-x .1mm key takeup. No centred shear.
 for x,y in d['key_centres_xy_mm']:points.append([x+4.1,y,-21.5]);normals.append([-1,0,0]);labels.append('key_side_after_0.1mm_x_slip')
 points=np.array(points);normals=np.array(normals);A=np.array([np.r_[n,np.cross(p-origin,n)] for p,n in zip(points,normals)]).T
 rows=[]
 for row in loads['rows']:
  assert not(ROOT/'runtime/STOP').exists()
  g=route(row['angle_deg']);p=g['r']@np.array([50.,0,-100.])+g['shift'];F=np.array([row['normal_per_finger_N'],0,-.1*9.80665/3]);w=np.r_[F,np.cross(p-origin,F)];lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-w,bounds=(0,None),method='highs');entry=dict(angle_deg=row['angle_deg'],mu_assumed=row['mu_assumed'],external_contact_position_mm=p.tolist(),external_contact_force_N=F.tolist(),external_wrench_at_mount_N_Nmm=w.tolist(),necessary_seated_cone_feasible=bool(lp.success),physical_equilibrium_accepted=False)
  if lp.success:entry.update(nonnegative_column_N=lp.x.tolist(),maximum_6row_residual=float(abs(A@lp.x+w).max()),max_M5_axial_connector_N=float(max(lp.x[6:10])),max_key_side_N=float(max(lp.x[10:])),M5_nominal_tensile_stress_MPa=float(max(lp.x[6:10])/14.2))
  centred=linprog(np.ones(10),A_eq=A[:,:10],b_eq=-w,bounds=(0,None),method='highs');entry['centred_frictionless_shear_feasible']=bool(centred.success);rows.append(entry)
 # Place whole assembled product onto fixture; mounting hardware separately.
 fixture=[n for n in parts if n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE'];body=[n for n in parts if n not in fixture and not n.startswith('MOUNT_')];bb={n:bounds(s) for n,s in parts.items()};inst=[]
 for dz in [40,20,10,5,2,1,0]:
  hits=[]
  for n in body:
   q=translate(parts[n],0,0,dz)
   for m in fixture:
    if overlap(bounds(q),bb[m]):
     v=common(q,parts[m])
     if v>1e-8:hits.append(dict(moving=n,fixed=m,intersection_mm3=v))
  inst.append(dict(stage='assembled_product_vertical_onto_fixture',dz_mm=dz,hits=hits))
 for i,(x,y) in enumerate(ports):
  for name,shifts in [(f'MOUNT_BOLT_{i}',[20,10,3,1,0]),(f'MOUNT_NUT_{i}',[-20,-10,-3,-1,0])]:
   for dz in shifts:
    q=translate(parts[name],0,0,dz);hits=[]
    for m in ['PRODUCT_MOUNT','BENCH_SUPPORT']:
     if overlap(bounds(q),bb[m]):
      v=common(q,parts[m])
      if v>1e-8:hits.append(dict(moving=name,fixed=m,intersection_mm3=v))
    inst.append(dict(stage=name,dz_mm=dz,hits=hits))
 tools=[]
 for x,y in ports:
  for name,r,z,h in [('4AF_driver_envelope',2.4,-9.49,40),('8AF_nut_socket_envelope',6,-60,34)]:
   q=cyl(r,(x,y,z),h);hits=[]
   for m in ['PRODUCT_MOUNT','BENCH_SUPPORT']:
    if overlap(bounds(q),bb[m]):
     v=common(q,parts[m])
     if v>1e-8:hits.append(dict(part=m,intersection_mm3=v))
   tools.append(dict(tool=name,xy_mm=[float(x),float(y)],hits=hits))
 dump(out/'loads.json',dict(rows=rows,contact_points_mm=points.tolist(),contact_normals=normals.tolist(),labels=labels,origin_mm=origin.tolist(),null_terms=dict(product_self_weight=None,inertia=None,preload=None,friction=None,jam_overshoot=None),scope='Necessary rigid statics AFTER .1mm slip, 100g equally shared hypothetical3finger contact; not elastic/compliant/finitephysical operating equilibrium or allowable/protection certification'))
 dump(out/'assembly.json',dict(installation=inst,tools=tools,finite_samples_not_CCD=True))
 checks=dict(all183_seated_necessary_cones=all(r['necessary_seated_cone_feasible'] for r in rows),nominal_centred_shear_rejected=all(not r['centred_frictionless_shear_feasible'] for r in rows),sampled_installation_clear=all(not r['hits'] for r in inst),tools_clear=all(not r['hits'] for r in tools))
 dump(out/'summary.json',dict(status='ACTUAL_P1_MOUNT_NECESSARY_STATICS_ASSEMBLY_COMPLETE_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_P1_MOUNT_ASSEMBLY_OR_NECESSARY_STATICS_FAIL',task_id='goal_product_standard_root_and_mount76',candidate=ref(cp),producer=ref(out/'producer.py'),product_result=ref(REPO/product_result),checks=checks,load_cases=len(rows),necessary_cones_feasible=sum(r['necessary_seated_cone_feasible'] for r in rows),max_connector_axial_demand_N=max((r['max_M5_axial_connector_N'] for r in rows if r['necessary_seated_cone_feasible']),default=None),max_nominal_M5_tensile_stress_MPa=max((r['M5_nominal_tensile_stress_MPa'] for r in rows if r['necessary_seated_cone_feasible']),default=None),max_key_normal_demand_N=max((r['max_key_side_N'] for r in rows if r['necessary_seated_cone_feasible']),default=None),maximum_6row_residual=max((r['maximum_6row_residual'] for r in rows if r['necessary_seated_cone_feasible']),default=None),loads=ref(out/'loads.json'),assembly=ref(out/'assembly.json'),accepted_physical_product_equilibria=0,source_minimum_MPa=None,physical_mass_kg=None,required_fixture_stiffness_N_mm=None,physical_stiffness_qualified=False,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['LP axial loads are one necessary lower-demand load allocation, NOT upper bounds on actual bolt forces, prying or preload.','M5 As14.2mm2 nominal dimensional stress only; class/allowable/locking/effective engagement unknown.','No numericalconvergence,materialcapacity,globalenergy,fullstroke100g equilibrium,measurednormal,duty,protection or ultimatehost qualification.','NewCAD flatinterface requires newStage1 manufacture/tolerance checks; original1percentmesh/.1percenttime remain.']))
 print(json.dumps(dict(checks=checks,case_count=len(rows))));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
