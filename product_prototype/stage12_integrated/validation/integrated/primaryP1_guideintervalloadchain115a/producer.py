"""Same P1 actual spatial cable to full conditional product/fixture wrench cuts.
Necessary resultants only; no inferred support allocation, strength or energy PASS.
"""
import json,sys,shutil
import numpy as np
from scipy.integrate import simpson
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop
from primary_tabs_independent80 import independent
from primary_module_design import Ry
TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'
def W(p,f,o,m=None):return np.r_[f,np.cross(np.array(p)-o,f)+(np.zeros(3) if m is None else m)]
def main(tag,rodsource,finite_source,loaded_source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());assert all(ref(REPO/r['path'])==r for r in D['part_references'].values())
 src=ROOT/'validation/integrated'/rodsource;r=json.loads((src/'cases.json').read_text())[0];c=json.loads((src/'carrier.json').read_text());fsrc=ROOT/'validation/integrated'/finite_source;fp=fsrc/('field.json' if (fsrc/'field.json').exists() else 'finite_cable_field.json');f=json.loads(fp.read_text());p=np.array(f['parameters']);sol=np.load(fsrc/'solution.npz') if 'spatial_fields' not in f else None;y=np.array(f['spatial_fields']) if sol is None else sol['y'];u=np.array(f['u']) if sol is None else sol['u'];CI=np.array(json.loads((src/'finite_cable_field.json').read_text())['guide_center_mm'])
 lp=ROOT/'validation/integrated/primaryP1_guidemass113a/mass_ledger.json';ledger=json.loads(lp.read_text())['parts'];assert all(a['STEP']==D['part_references'][a['part_ID']] for a in ledger)
 dp=ROOT/'validation/integrated'/loaded_source/'loaded_definition.json';der=json.loads(dp.read_text())['part_derivation'];qp=ROOT/'validation/integrated/primaryP1_materialgravity110a/quadratures.json';quad=json.loads(qp.read_text())['levels'][r['gravity_bins']]
 data,P,_=independent(np.array(r['state']),r['mesh']);R=Ry(data[0][1][-1]);end=np.r_[data[0][0][-1,0]*1000,0,data[0][0][-1,1]*1000];G=np.array([0.,0.,-9.80665]);rows=[]
 def add(k,role,m,pos,basis):rows.append(dict(part_ID=k,role=role,mass_kg=float(m),position_mm=np.asarray(pos).tolist(),force_N=(m*G).tolist(),basis=basis))
 flex=['F0_SKIN','F0_RAIL_L','F0_RAIL_R']
 for a in ledger:
  k=a['part_ID'];role=a['role'];nom=np.array(a['centroid_mm']);mass=a['conditional_mass_kg']
  if k in flex:
   qq=[q for q in quad if q['part_ID']==k];assert abs(sum(q['mass_kg'] for q in qq)-mass)<1e-10
   for q in qq:
    mode=q['mode'];pos=np.array(q['centroid_mm'])
    if mode=='terminal':pos=end+R@(pos-[50.4,0,-95])
    elif mode!='fixed':
     dd=data[1 if mode=='pet' else 0];length=.0862 if mode=='pet' else .088;n=r['mesh'];h=length/n;s=q['station_m'];i=min(int(s/h),n-1);v=(s-i*h)/h;aa=dd[1][i];bb=aa+v*(dd[1][i+1]-aa);pt=dd[0][i]-h*v*(1+dd[2][i])*np.sinc((bb-aa)/(2*np.pi))*np.array([np.sin((aa+bb)/2),np.cos((aa+bb)/2)])+q['offset_m']*np.array([-np.cos(bb),np.sin(bb)]);pos=np.array([pt[0]*1000,pos[1],pt[1]*1000])
    add(k,role,q['mass_kg'],pos,'Actual material-owned80bin quadrature; independent sin/cos+sinc arc mapping')
  elif k=='F0_TENDON_WIRE':
   CD=np.array([0.,0.,20.]);eta=p[10];drum=CD+np.c_[11.25*np.cos(y[14]),y[15],11.25*np.sin(y[14])];guide=CI+np.c_[11.5*np.cos(y[20]),y[21],11.5*np.sin(y[20])];moment=6*(CD+Ry(eta)@np.array([-3.,0.,11.25]))+sum((simpson(x,x=u*L,axis=0) for x,L in [(y[:3].T,p[3]),(y[7:10].T,p[7]),(drum,p[8]),(guide,p[9])]),np.zeros(3));pos=moment/(p[3]+p[7]+p[8]+p[9]+6);add(k,role,mass,pos,'Actual two-cylinder wholematerial quadrature including6mm straight embedded tail; conditional gross mass')
  else:
   dd=der[k];rot=np.array(dd.get('rotation',np.eye(3)));shift=np.array(dd.get('translation_mm',[0,0,0]));add(k,role,mass,rot@nom+shift,'Current loaded107part rigid transform; source conditional centroid/mass proxy')
 assert set(x['part_ID'] for x in rows)==set(D['part_references'])
 wire=next(x for x in rows if x['part_ID']=='F0_TENDON_WIRE');C=np.array([0,0,20.]);E=np.array(c['exit_mm']);Ft=np.array(f['force_on_terminal_N']);Mt=np.array(f['moment_on_terminal_Nmm']);nipple=f['nipple']
 def tendon(o):return W(E,Ft,o,Mt)
 def drum(o):
  out=W(nipple['origin_mm'],-np.array(nipple['force_on_cable_N']),o,-np.array(nipple['moment_on_cable_Nmm']))
  for a in f['contacts']:
   force=-np.array(a['force_on_cable_N']);moment=-np.array(a['moment_about_drum_Nmm']);out+=W(C,force,o,moment)
  return out

 off=np.array(r['guard_offset_XZ_m']);B=end+R@np.array([off[0]*1000,0,off[1]*1000]);Fc=np.array([r['normal_N'],0,-.1*9.80665/3]);root_names=set(flex+[a['part_ID'] for a in ledger if a['part_ID'].startswith(('F0_ROOT','F0_TERMINAL','F0_SWIVEL','F0_TIP_FACTORY'))]);cuts=[]
 def grav(seq,o):return sum((W(q['position_mm'],np.array(q['force_N']),o) for q in seq),np.zeros(6))
 for name,origin in [('Root_productMount',[64.1,0,-7]),('productMount_fixture',[30.1,-6,-20]),('fixture_externalplate',[30,-6,-31])]:
  o=np.array(origin);root=grav([q for q in rows if q['part_ID'] in root_names],o)+W(B,Fc,o)+tendon(o);drive=grav([q for q in rows if q['role']=='product' and q['part_ID'] not in root_names|{'F0_TENDON_WIRE'}],o)+drum(o);actual=root+drive;external=grav([q for q in rows if q['role']=='product'],o)+W(B,Fc,o);fixture=grav([q for q in rows if q['role']!='product'],o);wireerr=tendon(o)+drum(o)-W(wire['position_mm'],np.array(wire['force_N']),o)
  cuts.append(dict(interface=name,origin_mm=o.tolist(),root_subtree_applied_N_Nmm=root.tolist(),drive_and_remaining_product_applied_N_Nmm=drive.tolist(),combined_product_applied_N_Nmm=actual.tolist(),independent_product_external_N_Nmm=external.tolist(),fixture_gravity_N_Nmm=fixture.tolist(),necessary_ground_return_N_Nmm=(-(actual+fixture)).tolist(),wholewire_force_moment_error_N_Nmm=wireerr.tolist(),whole_product_cut_error_N_Nmm=(actual-external).tolist(),actual_support_distribution_solved=False))
 # No cancelling reaction is inserted; this negative control omits measured end moments.
 o=np.array(cuts[0]['origin_mm']);drop=tendon(o)+drum(o)-np.r_[np.zeros(3),Mt-np.array(nipple['moment_on_cable_Nmm'])]-W(wire['position_mm'],np.array(wire['force_N']),o)
 dc=next(a for a in f['contacts'] if a['name']=='drum');motor=W(nipple['origin_mm'],-np.array(nipple['force_on_cable_N']),C,-np.array(nipple['moment_on_cable_Nmm']))+W(C,-np.array(dc['force_on_cable_N']),C,-np.array(dc['moment_about_drum_Nmm']));torque=motor[4]*.001
 guide=next(a for a in f['contacts'] if a['name']=='guide');guide_wrench=W(C,-np.array(guide['force_on_cable_N']),CI,-np.array(guide['moment_about_drum_Nmm']))
 checks=dict(all107_source_identities=True,all107_material_owners=True,conditional_mass_partition=abs(sum(q['mass_kg'] for q in rows)-sum(q['conditional_mass_kg'] for q in ledger))<1e-10,wholewire_all6_wrench=max(np.max(np.abs(q['wholewire_force_moment_error_N_Nmm'])) for q in cuts)<1e-8,wholeproduct_all6_cuts=max(np.max(np.abs(q['whole_product_cut_error_N_Nmm'])) for q in cuts)<1e-8,drop_endmoment_negative_control=np.max(abs(drop))>1e-8)
 dump(out/'mass_load_rows.json',dict(rows=rows,conditional_product_mass_kg=sum(q['mass_kg'] for q in rows if q['role']=='product'),conditional_fixture_mass_kg=sum(q['mass_kg'] for q in rows if q['role']!='product'),actual_physical_mass_inertia=None))
 dump(out/'loadchain.json',dict(cuts=cuts,root_subtree_part_ids=sorted(root_names),actual_Guard_contact_mm=B.tolist(),conditional_contact_force_N=Fc.tolist(),cable_drum_sixwrench_at_axis_N_Nmm=motor.tolist(),cable_guide_sixwrench_at_guide_center_N_Nmm=guide_wrench.tolist(),combined_drum_guide_wrench_at_drum_axis_N_Nmm=drum(C).tolist(),guide_is_grounded_load_not_motor_torque=True,conditional_cable_only_motor_torque_Nm=torque,negative_control_dropped_endmoments_error_N_Nmm=drop.tolist(),source_wire=ref(fp),source_rod=ref(src/'cases.json'),source_carrier=ref(src/'carrier.json'),mass_ledger=ref(lp),quadratures=ref(qp),loaded_geometry=ref(dp)))
 dump(out/'summary.json',dict(status='ACTUAL107PART_TWO_CYLINDER_WHOLECABLE_CONDITIONAL_ROOT_DRIVE_GUIDE_GROUND_WRENCH_CUTS_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),checks={k:bool(v) for k,v in checks.items()},loadchain=ref(out/'loadchain.json'),mass_rows=ref(out/'mass_load_rows.json'),conditional_cable_only_motor_torque_Nm=torque,guide_is_grounded_load_not_motor_torque=True,maximum_cut_error_N_Nmm=max(np.max(np.abs(q['whole_product_cut_error_N_Nmm'])) for q in cuts),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Necessary Newton/Euler resultant cuts from actualXYZ wholecable force/all3endmoments/normalpressure and conditional107part mass transforms. Finite drum/guide pressure and endpoint forces/all3moments included; no actual host support allocation,3DelasticRoot/Mount/fixture strength or arbitrary balancingforce added.','100g/3friction share remains conditional; material densities, motor/hub/locknut centroid proxies, ropeEI/EA/mass remain unqualified. Motor casing nominal whole-centroid proxy does not certify rotating shaft inertia.','Full spatial cable does not certify full3Drod/Frame elasticity or globalenergy. No current/speed/duty/protectedpeak/physicalmass/Stage1/final3Finger/systemgate promoted.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},cuts=cuts,torque_Nm=torque)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
