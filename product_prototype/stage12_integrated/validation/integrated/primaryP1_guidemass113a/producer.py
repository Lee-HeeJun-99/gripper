"""Actual107part new guide source identity and material-owned nominal mass ledger."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
from primary_mass_load100b import props
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());old=json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts'];old={r['part_ID']:r for r in old};rows=[]
for k,rr in D['part_references'].items():
 stop();assert ref(REPO/rr['path'])==rr;V,c,I=props(read(REPO/rr['path']));role='product' if k in D['product_parts_ids'] else 'test_fixture'
 if k=='F0_GUIDE_UP_UM000047':mass=.00974;rho=None;basis='CarlStahl nominal9.74g; envelope centroid proxy, internal races/actual COM/inertia unknown'
 elif k=='PRODUCT_MOUNT':rho=2700.;mass=V*rho*1e-9;basis='New integral actual Mount geometry; typical6061density sensitivity, not certified'
 elif k=='F0_TENDON_WIRE':rho=7900.;mass=V*rho*1e-9;basis='New126.93068885mm geometric gross-wire7900density contrast, not real7x7 fill/mass'
 elif k not in old:rho=7900.;mass=V*rho*1e-9;basis='New standard metal envelope7900density contrast; nut nylon and delivered mass/inertia unknown'
 else:rho=old[k]['conditional_density_kg_m3'];mass=old[k]['conditional_mass_kg'];basis=old[k]['mass_basis']+'; same rigid material volume/source geometry'
 rows.append(dict(part_ID=k,role=role,STEP=rr,volume_mm3=V,centroid_mm=c.tolist(),unit_density_inertia_mm5=I.tolist(),conditional_density_kg_m3=rho,conditional_mass_kg=mass,mass_basis=basis,physical_mass_kg=None,physical_centroid_mm=None,physical_inertia_kg_m2=None))
checks=dict(all107_source_hashes=True,product89=sum(r['role']=='product' for r in rows)==89,fixture18=sum(r['role']=='test_fixture' for r in rows)==18,all_positive_conditional_mass=all(r['conditional_mass_kg']>0 for r in rows));product=sum(r['conditional_mass_kg'] for r in rows if r['role']=='product');fixture=sum(r['conditional_mass_kg'] for r in rows if r['role']=='test_fixture');dump(out/'mass_ledger.json',dict(parts=rows,source_parent_mass=ref(ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json'),source_catalogue=ref(ROOT/'validation/integrated/primary_cycle113_record/idler_source_review.json'),physical_mass_inertia=None))
dump(out/'summary.json',dict(status='ACTUAL107PART_GUIDE_MATERIAL_OWNED_CAD_MASS_IDENTITY_CONTRAST_NOT_PHYSICAL_MASS_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),checks=checks,mass_ledger=ref(out/'mass_ledger.json'),conditional_product_mass_kg=product,conditional_fixture_mass_kg=fixture,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['All actual new107STEPs integrated; product/fixture separated. Typicaldensity, cataloguenominalmass and geometriccentroid proxies are explicit, not measured or delivered bounds.','No fittedmass or interpolationof certifiedrope ratings. Newwirelength/realrope fill, actual nutcomposite and bearing internals remain unknown; physical_mass_inertia gate stays unqualified.']))
print(dict(checks=checks,conditional_product_kg=product,conditional_fixture_kg=fixture),flush=True)
