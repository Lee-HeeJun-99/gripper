"""Independent energy/port virtual work on actual P1 two-cylinder cable contrast.
Local cable bending/gravity only, explicitly not whole-product stored energy.
"""
import sys,json,shutil,time
import numpy as np
from scipy.integrate import simpson
from baseline_registry import ROOT,ref,dump
from primary_module_design import Ry,route
from primary_islands92c import stop
from primary_guide_finite_port114 import solve_port
TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'
def energy(f,CI):
 y=np.array(f['spatial_fields']);u=np.array(f['u']);p=np.array(f['parameters']);EI=f['EI_conditional_Nmm2'];w=np.array([0.,0.,-f['linear_mass_kg_per_mm']*9.80665]);CD=np.array([0.,0.,20.]);terms=[]
 for j,L in [(0,p[3]),(7,p[7])]:
  # Canonical alpha/beta moments give tangent curvature norm directly.
  kap2=(y[j+5]/(EI*np.cos(y[j+4])))**2+(y[j+6]/EI)**2;xyz=y[j:j+3].T;terms.append(float(simpson(.5*EI*kap2-xyz@w,x=L*u)))
 for j,R,C,L in [(14,11.25,CD,p[8]),(20,11.5,CI,p[9])]:
  xyz=C+np.c_[R*np.cos(y[j]),y[j+1],R*np.sin(y[j])];kap2=np.cos(y[j+2])**4/R**2+y[j+3]**2;terms.append(float(simpson(.5*EI*kap2-xyz@w,x=L*u)))
 terms.append(float(-6*w@(CD+Ry(p[10])@np.array([-3.,0.,11.25]))));return sum(terms)
def main(tag):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated/primaryP1_guidetakeup114c';ideal=json.loads((src/'finite_cable_field.json').read_text());c=json.loads((src/'carrier.json').read_text());E=np.array(ideal['E_mm']);CI=np.array(ideal['guide_center_mm']);t0=np.array(c['rotations'][2])@route(0)['t'];T=json.loads((src/'cases.json').read_text())[0]['tension_N'];base=solve_port(E,t0,T,CI);rows=[];CD=np.array([0.,0.,20.])
 for mode in ['endpoint_translation','endpoint_rotation','guide_translation']:
  for axis in range(3):
   h=1e-4 if mode!='endpoint_rotation' else 1e-5;fields=[]
   for sign in [-1,1]:
    d=np.eye(3)[axis]*sign*h;ee=E+d if mode=='endpoint_translation' else E;ci=CI+d if mode=='guide_translation' else CI;tt=t0.copy()
    if mode=='endpoint_rotation':
     a=np.eye(3)[axis];tt=np.cos(h)*t0+np.sin(sign*h)*np.cross(a,t0)+(1-np.cos(h))*(a@t0)*a
    fields.append((solve_port(ee,tt,T,ci),ci))
   lo,hi=[q[0] for q in fields];dU=(energy(hi,fields[1][1])-energy(lo,fields[0][1]))/(2*h);deta=(hi['rotor_angle_rad']-lo['rotor_angle_rad'])/(2*h);n=base['nipple'];torque=(np.cross(np.array(n['origin_mm'])-CD,n['force_on_cable_N'])+n['moment_on_cable_Nmm'])[1];port= -np.array(base['force_on_terminal_N'])[axis] if mode=='endpoint_translation' else -np.array(base['moment_on_terminal_Nmm'])[axis] if mode=='endpoint_rotation' else np.array(next(q for q in base['contacts'] if q['name']=='guide')['force_on_cable_N'])[axis];work=port+torque*deta;drop=work-(-np.array(base['moment_on_terminal_Nmm'])[axis] if mode=='endpoint_rotation' else 0)-np.array(n['moment_on_cable_Nmm'])[1]*deta
   rows.append(dict(mode=mode,axis=axis,step=h,energy_derivative_N_or_Nmm=float(dU),end_or_guide_work_N_or_Nmm=float(port),rotor_work_N_or_Nmm=float(torque*deta),rotor_angle_derivative=float(deta),complete_port_work=float(work),error=float(dU-work),dropped_endmoments_error=float(dU-drop),low_force_error_N=lo['force_error_N'],high_force_error_N=hi['force_error_N']))
 maximum=max(abs(q['error']) for q in rows);neg=max(abs(q['dropped_endmoments_error']) for q in rows);checks=dict(independent_local_cable_virtual_work=maximum<1e-7,omitted_moments_negative_control=neg>1e-6,local_force_moment=base['actual_spatial_cable_equilibrium'],global_product_energy=False,actual_source_EA_EI=False)
 dump(out/'rows.json',rows);dump(out/'summary.json',dict(status='ACTUAL_P1_TWO_CYLINDER_CABLE_INDEPENDENT_LOCAL_ENERGY_PORT_WORK_NOT_GLOBAL_ENERGY',task_id=TASK,candidate_reference=ref(ROOT/'cad/exports/primaryP1_guide113e/definition.json'),producer=ref(out/'producer.py'),source=ref(src/'summary.json'),tested_model=ref(ROOT/'scripts/primary_guide_finite_port114.py'),rows=ref(out/'rows.json'),checks=checks,maximum_virtual_work_error_N_or_Nmm=maximum,dropped_moments_negative_control_error_N_or_Nmm=neg,partial_cable_bending_gravity_energy_Nmm=energy(base,CI),whole_product_stored_energy_J=None,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Independent Simpson bending/gravity integration versus all3 endforces/moments, driven real nipple rotation and both actual cylinder translations. Nine central differences,18fresh BVP solves.','Cable-only conditional inextensible/independentstrand EI model. Not full3DFrame/Root/Mount/fixture/global storedenergy, dissipation, physicalEA/EI or systemgate qualification.','Held failed rod/contact pose; rotor angle varies to keep declared finishedlength and held tension. No same-command or recoupled product PASS.']))
 print(json.dumps(dict(checks=checks,error=maximum,negative_control=neg)),flush=True);return 0 if all(v for k,v in checks.items() if k not in ['global_product_energy','actual_source_EA_EI']) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
