"""Actual P1 material-owned STEP quadrature and conditional mass ledger; no physical mass certification."""
import json,sys,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
from primary_mass_load100b import props
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,box,bounds
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
TASK='goal_primary_keyseat109a_finished_cable_nipple_interface_and_retained_terminal110'
CP=ROOT/'cad/exports/primaryP1_locknut110a/definition.json'
def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');D=json.loads(CP.read_text());base=ROOT/'validation/integrated/primaryP1_mass110a/mass_coefficients.json';old=json.loads(base.read_text());rows=[]
 for r in old['parts']:
  k=r['part_ID'];assert ref(REPO/r['STEP']['path'])==r['STEP']==D['part_references'][k]
  if k.startswith('F0_TERMINAL_FLUSH_NUT_'):
   rho=None;mass=.001;basis='Accu HNN-M3-A4 nominal1g per nut; conservative fullhex envelope centroid conditional, actualCOM/metal+nylon inertia unknown'
  elif k in ['F0_MICRO_MOTOR','F0_STOCK_HUB']:
   rho=None;mass=.0095 if k=='F0_MICRO_MOTOR' else .0028;basis='Manufacturer nominal whole motor' if k=='F0_MICRO_MOTOR' else 'Manufacturer nominal single hub without separate set screw'
  else:
   rho=1400. if k=='F0_SKIN' else 2700. if k in ['MOTOR_CAP','BENCH_SUPPORT','PRODUCT_MOUNT','F0_SPOOL','F0_DRUM_NIPPLE_CAP','F0_TERMINAL_FRONT','F0_TERMINAL_BACK'] else 7900.;mass=r['volume_mm3']*rho*1e-9;basis='Explicit PET1400 engineering sensitivity' if rho==1400 else '6061 candidate typical density sensitivity' if rho==2700 else 'Metal7900 engineering sensitivity; actual grade unknown (not an assignment of304)'
  b=bounds(read(REPO/r['STEP']['path']));rows.append(dict(r,conditional_density_kg_m3=rho,conditional_mass_kg=mass,mass_basis=basis,nominal_envelope_bounds_mm=b,physical_mass_kg=None,physical_centroid_mm=None,physical_inertia_kg_m2=None))
 dump(out/'material_ledger.json',dict(parts=rows,source_review=dict(date='2026-11-29',motor_url='https://www.pololu.com/product/1101/specs',motor_nominal_g=9.5,hub_url='https://www.pololu.com/product/1996/specs',single_hub_excluding_setscrew_g=2.8,method='Previously archived manufacturer nominal masses reused, NOT independently delivered bounds. No new COM/inertia source.'),historical_intent=ref(ROOT/'models/materials/primary_material_contract1.json'),historical_density_contrast=ref(ROOT/'scripts/primary_full_mass.py')))
 # Slice actual skin and both tabbed Rails; exact zerostate first moments retained.
 # Quadrature station is material centroid of each exact slab, not a uniform tributary fit.
 quadratures={};partition=[]
 for bins in [40,80]:
  nodes=[]
  for k,length in [('F0_SKIN',.0862),('F0_RAIL_L',.088),('F0_RAIL_R',.088)]:
   row=next(r for r in rows if r['part_ID']==k);shape=read(REPO/row['STEP']['path']);cuts=[-200.,-7-length*1000]+list(np.linspace(-7-length*1000,-7,bins+1)[1:])+[200.];local=[]
   for lo,hi in zip(cuts[:-1],cuts[1:]):
    stop();s=BRepAlgoAPI_Common(shape,box(-200,-200,lo,400,400,hi-lo)).Shape();V,c,I=props(s)
    if V<1e-10:continue
    mode='fixed' if lo>=-7-1e-10 else 'terminal' if hi<=-7-length*1000+1e-10 else ('pet' if k=='F0_SKIN' else 'rail')
    local.append(dict(part_ID=k,mode=mode,volume_mm3=V,centroid_mm=c.tolist(),station_m=float((-c[2]-7)*.001),offset_m=float(-.001*(c[0]-(50.15 if k=='F0_SKIN' else 50.4))),mass_kg=V*row['conditional_density_kg_m3']*1e-9))
   V=sum(r['volume_mm3'] for r in local);C=sum(r['volume_mm3']*np.array(r['centroid_mm']) for r in local)/V;partition.append(dict(part_ID=k,bins=bins,relative_volume_error=abs(V/row['volume_mm3']-1),centroid_error_mm=float(np.linalg.norm(C-row['centroid_mm']))));nodes+=local
  # Only Frame-fixed terminal bodies: no false constraint of the free swivel/axle stack.
  for row in rows:
   if row['part_ID'].startswith('F0_TERMINAL'):
    nodes.append(dict(part_ID=row['part_ID'],mode='terminal',centroid_mm=row['centroid_mm'],volume_mm3=row['volume_mm3'],mass_kg=row['conditional_mass_kg']))
  quadratures[str(bins)]=nodes
 dump(out/'quadratures.json',dict(levels=quadratures,partition=partition,excluded_from_rod_gravity=[r['part_ID'] for r in rows if r['part_ID'] not in set(x['part_ID'] for x in nodes)],scope='Partial gravity feedback: actual skin/rails incl root-fixed material, Framefixed FrontBack and flush fasteners. Nested free carrier, swivel, cable gravity omitted explicitly; no full selfweight claim.'))
 # Supplier COM ignorance remains an interval, never envelope-centroid asserted as real COM.
 host=[];origin=np.array([0.,0.,-20.])
 import itertools
 for k in ['F0_MICRO_MOTOR','F0_STOCK_HUB']:
  r=next(r for r in rows if r['part_ID']==k);b=np.array(r['nominal_envelope_bounds_mm']).reshape(-1); # bounds utility is [xmin,ymin,zmin,xmax,ymax,zmax]
  verts=np.array(list(itertools.product(*zip(b[:3],b[3:]))));F=np.array([0,0,-9.80665*r['conditional_mass_kg']]);M=np.cross((verts-origin)*.001,F)
  host.append(dict(part_ID=k,conditional_weight_N=F.tolist(),productMount_origin_mm=origin.tolist(),conditional_COM_envelope_moment_min_Nm=M.min(axis=0).tolist(),conditional_COM_envelope_moment_max_Nm=M.max(axis=0).tolist(),scope='Assumes actual COM inside nominal CAD envelope and supplier nominal mass exact; neither is a guaranteed bound. No motor internal inertia assigned.'))
 checks=dict(all102_identity=len(rows)==102,partition_volume=max(p['relative_volume_error'] for p in partition)<1e-9,partition_centroid=max(p['centroid_error_mm'] for p in partition)<1e-7,all_masses_positive=all(r['conditional_mass_kg']>0 for r in rows))
 dump(out/'summary.json',dict(status='ACTUAL102PART_CONDITIONAL_MATERIAL_MASS_AND_MATERIAL_QUADRATURE_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source_mass_coefficients=ref(base),material_ledger=ref(out/'material_ledger.json'),quadrature=ref(out/'quadratures.json'),checks=checks,partition=partition,conditional_product_mass_kg=sum(r['conditional_mass_kg'] for r in rows if r['role']=='product'),conditional_fixture_mass_kg=sum(r['conditional_mass_kg'] for r in rows if r['role']!='product'),supplier_host_COM_cases=host,newly_qualified_system_gate_ids=[],whole_system_release=False,physical_mass_kg=None,limitations=['All density values explicit conditional sensitivities; no delivered material assignment/minimum/certificate. Smooth fastener envelopes are not actual thread metal.','Motor9.5g and singlehub2.8g are source nominal, not guaranteed maxima; actual COM/internal inertia null.','Partial rod gravity excludes freely seated hardware and swivel; hinge/stack gravity equilibrium must precede complete selfweight validation.']))
 print(json.dumps(dict(checks=checks,partition=partition,host=host)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
