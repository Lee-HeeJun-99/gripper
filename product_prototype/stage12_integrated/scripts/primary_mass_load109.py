"""Actual P1 STEP mass-coefficient and selfweight sensitivity, NOT physical mass certification."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
def props(shape):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(shape,p,1e-10,True,False);c=p.CentreOfMass();I=p.MatrixOfInertia();return p.Mass(),np.array([c.X(),c.Y(),c.Z()]),np.array([[I.Value(i+1,j+1) for j in range(3)] for i in range(3)])
def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json';D=json.loads(cp.read_text());rows=[];checks={};groups={}
 for role,e in D['exports'].items():
  bom=json.loads((REPO/e['BOM']['path']).read_text());assert ref(REPO/e['BOM']['path'])==e['BOM'];rr=[]
  for r in bom['parts']:
   stop();k=r['part_ID'];assert r['STEP']==D['part_references'][k] and ref(REPO/r['STEP']['path'])==r['STEP'];v,c,I=props(read(REPO/r['STEP']['path']));rr.append(dict(part_ID=k,role=role,STEP=r['STEP'],volume_mm3=v,centroid_mm=c.tolist(),unit_density_centroidal_inertia_mm5=I.tolist(),physical_density_kg_m3=None,physical_mass_kg=None))
  V=sum(r['volume_mm3'] for r in rr);C=sum(r['volume_mm3']*np.array(r['centroid_mm']) for r in rr)/V;J=sum(np.array(r['unit_density_centroidal_inertia_mm5'])+r['volume_mm3']*((np.dot(np.array(r['centroid_mm'])-C,np.array(r['centroid_mm'])-C))*np.eye(3)-np.outer(np.array(r['centroid_mm'])-C,np.array(r['centroid_mm'])-C)) for r in rr)
  va,ca,ia=props(read(REPO/e['assembly']['path']));groups[role+'_comparison']=dict(assembly_volume_mm3=va,part_sum_volume_mm3=V,relative_volume_error=abs(va/V-1),centroid_error_mm=float(np.linalg.norm(ca-C)),relative_inertia_error=float(np.max(abs(ia-J))/np.max(abs(ia))));checks[role+'_volume_partition']=bool(abs(va/V-1)<1e-9);checks[role+'_centroid_partition']=bool(np.linalg.norm(ca-C)<1e-7);checks[role+'_inertia_partition']=bool(np.max(abs(ia-J))/np.max(abs(ia))<1e-8)
  groups[role]=dict(parts=len(rr),volume_mm3=V,uniform_density_centroid_mm=C.tolist(),unit_density_centroidal_inertia_mm5=J.tolist(),mass_per_density_kg_per_kg_m3=V*1e-9,physical_mass_kg=None,physical_inertia_kg_m2=None)
  rows+=rr
 assert len(rows)==102 and len(set(r['part_ID'] for r in rows))==102
 # Deliberately uniform test densities: geometric sensitivities, not assignments or source allowables.
 load=json.loads((ROOT/'validation/integrated/primaryP1_nestedloadchain99a/loadchain.json').read_text());cases=[]
 for rho in [1000.,2700.,7850.]:
  for g in [[0,0,-9.80665],[9.80665,0,0],[0,9.80665,0]]:
   cuts=[]
   for cut in load['cuts']:
    o=np.array(cut['origin_mm']);role='product';V=groups[role]['volume_mm3'];c=np.array(groups[role]['uniform_density_centroid_mm']);F=V*1e-9*rho*np.array(g);M=np.cross((c-o)*.001,F);direct=np.zeros(6)
    for r in rows:
     if r['role']==role:
      f=r['volume_mm3']*1e-9*rho*np.array(g);direct+=np.r_[f,np.cross((np.array(r['centroid_mm'])-o)*.001,f)]
    assert np.max(abs(direct-np.r_[F,M]))<1e-10
    # Contact wrench archived in N/Nmm; convert moment before adding selfweight.
    objectw=np.array(cut['external_object_N_Nmm']);objectw[3:]*=.001
    cuts.append(dict(interface=cut['interface'],origin_mm=o.tolist(),product_gravity_wrench_N_Nm=direct.tolist(),external_contact_plus_product_gravity_N_Nm=(objectw+direct).tolist(),necessary_transfer_only=True))
   cases.append(dict(uniform_test_density_kg_m3=rho,gravity_m_s2=g,conditional_product_mass_kg=groups['product']['volume_mm3']*rho*1e-9,cuts=cuts))
 checks['gravity_centroid_vs_partwise_wrench']=True;checks['product_fixture_disjoint_complete']=True
 dump(out/'mass_coefficients.json',dict(parts=rows,groups=groups));dump(out/'gravity_cases.json',cases)
 dump(out/'summary.json',dict(status='ACTUAL_102STEP_PRODUCT_FIXTURE_MASS_COEFFICIENT_AND_GRAVITY_LOAD_SENSITIVITY_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),mass_coefficients=ref(out/'mass_coefficients.json'),gravity_cases=ref(out/'gravity_cases.json'),prior_actual_contact_loads=ref(ROOT/'validation/integrated/primaryP1_nestedloadchain99a/loadchain.json'),checks=checks,groups=groups,newly_qualified_system_gate_ids=[],whole_system_release=False,actual_CAD_changed_this_cycle=[],limitations=['Nominal STEP coefficients, not loaded-body inertia. Uniform1000/2700/7850 density contrasts are not physical material assignments or conservative bounds.','Motor/hub/standardparts may be envelope solids; motor voids/internal mass and supplier centre/inertia unknown. Tendon route/solid is nominal. No total physical mass certified.','Root cut includes whole product gravity as aggregate necessary host-transfer sensitivity, NOT a solved Root load or distribution. Actual Root-only distal-body gravity needs material ownership and loaded geometry. Fixture own gravity is separate, not added to product mass.','No preload/contact/compliance/strength/fullstroke/time/globalenergy or22gate PASS. All prior failures preserved.']))
 print(json.dumps(dict(checks=checks,groups=groups,case_count=len(cases))),flush=True)
 return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
