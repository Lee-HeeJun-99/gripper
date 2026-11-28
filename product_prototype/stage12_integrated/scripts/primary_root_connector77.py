"""Actual P1 Root-cut loads and standard bolt section sizing, not tied threads.
No stiffness-selected physical equilibrium; necessary cone and parameter bounds.
"""
import sys,json,math,shutil
import numpy as np
from scipy.optimize import linprog
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
from primary_module_design import route
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
from OCP.gp import gp_Pnt

def inside(s,p):return BRepClass3d_SolidClassifier(s,gp_Pnt(*[float(v) for v in p]),1e-8).State()==TopAbs_IN

def main(tag,candidate,product_tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports'/candidate/'definition.json';d=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in d['part_references'].values());root=read(REPO/d['part_references']['F0_ROOT_BACK']['path']);mount=read(REPO/d['part_references']['PRODUCT_MOUNT']['path']);prod=ROOT/'validation/integrated'/product_tag/'summary.json';pr=json.loads(prod.read_text());loads=json.loads((REPO/pr['loads']['path']).read_text());assert pr['parts']==90
 origin=np.array([64.,0.,-7.]);pts=[];norms=[];names=[]
 for x in [61.,67.]:
  for y in [-18.,18.]:pts.append([x,y,-7.]);norms.append([0,0,1]);names.append('Root_land_compression')
 for i,y in enumerate([-16.,16.]):pts.append([64,y,-3.]);norms.append([0,0,-1]);names.append(f'M3_{i}_axial_tension')
 for i,y in enumerate([-16.,16.]):
  for n in [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]]:pts.append([64,y,-7.]);norms.append(n);names.append(f'M3_{i}_signed_shear_UNQUALIFIED_bore_take_up')
 pts=np.array(pts);norms=np.array(norms,float);A=np.array([np.r_[n,np.cross(p-origin,n)] for p,n in zip(pts,norms)]).T
 witnesses=[dict(point_mm=p.tolist(),root_above=inside(root,p+[0,0,.001]),mount_below=inside(mount,p-[0,0,.001])) for p in pts[:4]]
 # Root face actualgeometry endpoints; signed shear is a STANDARD CONNECTOR,
 # not nominalcenterline simultaneouscylindricalcontact or a no-slip tie.
 As=math.pi/4*(3-.9382*.5)**2;dc=3-1.226869*.5;Ac=math.pi*dc**2/4;Z=math.pi*dc**3/32;I=math.pi*dc**4/64;E=200000.;G=E/(2*1.3);L=9.;rows=[]
 for row in loads['rows']:
  assert not(ROOT/'runtime/STOP').exists();g=route(row['angle_deg']);tip=g['r']@np.array([50.,0,-100.])+g['shift'];Ft=row['conditional_tension_N']*g['t'];Fc=np.array([row['normal_per_finger_N'],0,-.1*9.80665/3]);w=np.r_[Ft+Fc,np.cross(g['P']-origin,Ft)+np.cross(tip-origin,Fc)];r=linprog(np.ones(len(names)),A_eq=A,b_eq=-w,bounds=(0,None),method='highs');e=dict(angle_deg=row['angle_deg'],mu_assumed=row['mu_assumed'],root_applied_force_N=w[:3].tolist(),root_applied_moment_Nmm=w[3:].tolist(),tendon_force_N=Ft.tolist(),contact_force_N=Fc.tolist(),necessary_connector_feasible=bool(r.success),accepted_product_equilibrium=False)
  if r.success:
   v=r.x;shear=[];sections=[]
   for i in range(2):
    vi=v[6+4*i:10+4*i];V=float(math.hypot(vi[0]-vi[1],vi[2]-vi[3]));N=float(v[4+i]);shear.append(V);M=V*L # declared fullgrip eccentricity branch, NOT prying maximum
    axial=N/As;bend=M/Z;tau=V/Ac;vm=math.sqrt((axial+bend)**2+3*tau*tau)
    sections.append(dict(bolt=i,additional_axial_N=N,shear_N=V,eccentricity_assumed_mm=L,bending_moment_Nmm=M,additional_axial_stress_MPa=axial,bending_stress_MPa=bend,average_core_shear_MPa=tau,combined_section_vonMises_MPa=vm,root_projected_bearing_MPa=V/(3*4),mount_projected_bearing_MPa=V/(3*5),required_effective_engagement_mm=None,strip_margin=None,proof_margin=None))
   bounded=[]
   for j in [4,5]:
    obj=np.zeros(len(names));obj[j]=-1;maximum=linprog(obj,A_eq=A,b_eq=-w,bounds=(0,None),method='highs');bounded.append(dict(bolt=j-4,linear_program_status=int(maximum.status),upper_load_N=None if maximum.status==3 else float(-maximum.fun)))
   e.update(contact_connector_allocation_N=v.tolist(),six_wrench_residual=float(abs(A@v+w).max()),bolts=sections,unconstrained_axial_maxima=bounded)
  rows.append(e)
 # Axial prestress may be added with balanced facecompression: statics alone
 # has a positive selfstress ray. Explicitly demonstrate rather than invent cap.
 ray=np.zeros(len(names));ray[:4]=.5;ray[4:6]=1;ray_res=float(abs(A@ray).max());stress_grid=[]
 for preload in [0.,100.,300.,600.]:
  for ratio in [1.,2.,3.]:
   for e in rows:
    if not e['necessary_connector_feasible']:continue
    for b in e['bolts']:
     N=preload+ratio*b['additional_axial_N'];V=ratio*b['shear_N'];sig=N/As+V*L/Z;vm=math.sqrt(sig*sig+3*(V/Ac)**2);stress_grid.append(dict(preload_N=preload,prying_multiplier_assumed=ratio,angle_deg=e['angle_deg'],mu_assumed=e['mu_assumed'],bolt=b['bolt'],conditional_combined_MPa=vm,conditional_nut_proof_ratio=N/4000))
 stiffness=dict(E_ASSUMED_MPa=E,nu_ASSUMED=.3,axial_thread_area_mm2=As,basic_thread_core_diameter_mm=dc,core_area_mm2=Ac,core_second_moment_mm4=I,core_section_modulus_mm3=Z,axial_shank_only_N_mm=E*As/L,transverse_fixed_end_upper_reference_N_mm=1/(L**3/(12*E*I)+L/((5/6)*G*Ac)),free_end_rotation_lower_reference_N_mm=0.,assembled_connector_stiffness_N_mm=None,scope='Basicmetricthread dimensions and typicalsteelmodulus. No helix/chamfer/runout/contactcompliance/preload certification; shear upperreference requires both rotationsrestrained andisNOTactualjointstiffness.')
 dump(out/'loads.json',dict(rows=rows,origin_mm=origin.tolist(),support_points_mm=pts.tolist(),support_directions=norms.tolist(),labels=names,land_witnesses=witnesses,unknown_terms=dict(self_weight=None,inertia=None,actual_contact_normal=None,preload=None,plasticity=None,prying_maximum=None),scope='Prescribedcurvature/typicalstiffness/equal3Finger100g allocation only; full6component Rootcut. Signedshear standardconnector notcontactsolution. No actual100g equilibrium.'))
 dump(out/'section_sensitivity.json',dict(stiffness=stiffness,rows=stress_grid,predeclared_preload_N=[0,100,300,600],prying_multiplier_assumed=[1,2,3],supplier_class8_reference_nutproof_N=4000,proof_reference_scope='DIN934/DIN985 suppliertechnicaltable; actualMaedlerlotproof andlockingunknown. Not allowable orfactorofsafety.',preload_selection=None,installation_torque_Nm=None,capacity_qualified=False))
 allb=[b for e in rows for b in e.get('bolts',[])];checks=dict(actual90hashes=True,land_opposingmaterial=all(w['root_above'] and w['mount_below'] for w in witnesses),all183necessary_cones=all(e['necessary_connector_feasible'] for e in rows),full6wrench_residual=max(e.get('six_wrench_residual',1e9) for e in rows)<1e-8,positive_selfstress_ray=ray_res<1e-10,unbounded_axial_upper_detected=all(x['linear_program_status']==3 for e in rows for x in e.get('unconstrained_axial_maxima',[])))
 dump(out/'summary.json',dict(status='ACTUAL_P1_ROOT_STANDARD_CONNECTOR_CONDITIONAL_SIZING_COMPLETE_NOT_RELEASE' if all(checks.values()) else 'ACTUAL_P1_ROOT_CONNECTOR_VALIDATION_FAIL',task_id='goal_primary_standard76h_root_joint_mount_stiffness77',candidate_reference=ref(cp),producer=ref(out/'producer.py'),source_review=ref(ROOT/'validation/integrated/primary_cycle77_record/source_review.json'),product_result=ref(prod),loads=ref(out/'loads.json'),section_sensitivity=ref(out/'section_sensitivity.json'),checks=checks,parts=90,load_cases=len(rows),max_additional_axial_N=max((b['additional_axial_N'] for b in allb),default=None),max_shear_N=max((b['shear_N'] for b in allb),default=None),max_conditional_bending_Nmm=max((b['bending_moment_Nmm'] for b in allb),default=None),max_conditional_combined_stress_MPa=max((b['combined_section_vonMises_MPa'] for b in allb),default=None),max_sensitivity_stress_MPa=max((r['conditional_combined_MPa'] for r in stress_grid),default=None),positive_selfstress_ray=ray.tolist(),positive_selfstress_residual=ray_res,actual_maximum_axial_N=None,actual_connector_stiffness_N_mm=None,physical_assembly_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['LP minimumloadallocation isNOTmaximum; everycase unboundedwithoutpreload/compliance/capacityclosure.','Fullgrip9mmbendingeccentricity and1/2/3pryingvalues aredeclaredsensitivitybranches,NOTprovedworstcase. No inferredmargin.', 'Basicthreadcore/As givessectionsizing only. Effective metalengagement/nylonzone/chamfers/rundown/proof/prevailingtorque/installation/reuse/temperatureactualvalidityunqualified.', 'Root/Mountmaterialbearing/minimum/sourceprocess,freephysicaljoint,finitefixture/ultimatehoststiffness and1percentmesh/.1percenttime/globalenergy remain.']))
 print(json.dumps(dict(checks=checks,max_axial=max((b['additional_axial_N'] for b in allb),default=None),max_shear=max((b['shear_N'] for b in allb),default=None))));return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
