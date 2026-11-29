"""Independent physical head support/work audit and unchanged element verifier.
Reference/local connector PASS is deliberately separate from finite equilibrium.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_islands92c import stop
CP=ROOT/'cad/exports/primaryP1_keyseat109a/definition.json'
TASK='goal_primary_flatseat108a_positive_front_back_shear_registration_and_selfweight_loadpath109'
from verify_keyseat_elements109 import audit
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from primary_anchor_contact38 import common_faces,surface_moment
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_ON,TopAbs_IN
from OCP.gp import gp_Pnt
def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cad=json.loads(CP.read_text());front=read(REPO/cad['part_references']['F0_TERMINAL_FRONT']['path']);back=read(REPO/cad['part_references']['F0_TERMINAL_BACK']['path']);rows=[];patches=[]
 for source in sources:
  stop();src=ROOT/'validation/integrated'/source;d=json.loads((src/'summary.json').read_text());assert d['candidate_reference']==ref(CP);row=audit(source);rows.append(row);f=np.load(src/'field.npz');p=f['points_0_mm'];off=int(f['body_offset'][1]);weight=json.loads((src/'frame_selfweight.json').read_text());gv=np.array(weight['gravity_local_m_s2']);gf=np.zeros_like(f['frame_selfweight_force_N']);volumes=[]
  for bi in range(2):
   pp=f[f'points_{bi}_mm'];tt=f[f'tetra_{bi}'];vol=abs(np.linalg.det(pp[tt[:,1:]]-pp[tt[:,:1]]))/6;fg=np.zeros_like(pp)
   for j in range(4):np.add.at(fg,tt[:,j],vol[:,None]*2700e-9*gv/4)
   at=int(f['body_offset'][bi]);gf[at:at+len(pp)]=fg;volumes.append(float(vol.sum()))
  row['consistent_selfweight_checks']=dict(independent_body_force=float(abs(gf-f['frame_selfweight_force_N']).max())<1e-12,external_force_partition=float(abs(f['external_axle_force_N']-f['external_carrier_only_force_N']-gf).max())<1e-12,world_gravity_rotation=float(abs(np.array(weight['terminal_rotation'])@gv-[0,0,-9.80665]).max())<1e-12,conditional_density_explicit=weight['physical_density_kg_m3'] is None)
  row['selfweight_mesh_CAD_mass_relative_errors']=[q['relative_mesh_CAD_mass_error'] for q in weight['bodies']]
  pro=json.loads((src/'operator.json').read_text());op=np.load(REPO/pro['raw_operator']['path']);D=op['force_pullback'];heads=json.loads((src/'head_ports.json').read_text());nuts=json.loads((src/'bolt_ports.json').read_text());nc=d['contact_rows']
  for j,(h,n) in enumerate(zip(heads,nuts)):
   points=np.array(h['physical_points_mm']);areas=np.array(h['area_weights_mm2']);ids=np.array(h['nodes']);bary=np.array(h['barycentric_weights']);rad=np.linalg.norm(points[:,1:]-[h['y_mm'],-88],axis=1);expected_area=np.pi*(2.75**2-1.7**2);classifier=BRepClass3d_SolidClassifier(front);bad=[]
   for i,pt in enumerate(points):
    classifier.Perform(gp_Pnt(*pt),1e-7)
    if classifier.State() not in [TopAbs_ON,TopAbs_IN]:bad.append(i)
   error=float(abs(np.einsum('ij,ijk->ik',bary,p[ids])-points).max());direct=np.zeros((len(p),3))
   for nd,wt,a in zip(ids,bary,areas):np.add.at(direct[:,0],nd,wt*a/expected_area)
   pull=float(abs(direct-D[nc+j,:3*len(p)].reshape(-1,3)).max());rr=np.random.default_rng(108+j).normal(size=p.shape);uw=np.einsum('ij,ijk->ik',bary,rr[ids]);work_error=float(abs(np.sum(direct*rr)-np.dot(areas,uw[:,0])/expected_area));nutshape=read(REPO/cad['part_references']['F0_TERMINAL_FLUSH_NUT_'+str(h['y_mm'])]['path']);headshape=read(REPO/cad['part_references']['F0_TERMINAL_FLUSH_BOLT_'+str(h['y_mm'])]['path']);headarea=sum(surface_moment(x)[0] for x in common_faces(front,headshape,0,47.2));nutarea=sum(surface_moment(x)[0] for x in common_faces(back,nutshape,0,54.));badnut=[];positive=0;nutclassifier=BRepClass3d_SolidClassifier(nutshape)
   for i,(q,pressure) in enumerate(zip(n['patches'],n['pressure_per_N_MPa'])):
    if pressure<=1e-12:continue
    positive+=1;pt=np.array(q['centroid_mm']);nutclassifier.Perform(gp_Pnt(*pt),1e-7)
    if nutclassifier.State() not in [TopAbs_ON,TopAbs_IN]:badnut.append(i)
   bforce=float(d['bolt_N'][j]);checks=dict(inside_real_head_ring=bool(np.all((rad>=1.7)&(rad<=2.75))),on_actual_billet_Front=not bad,actual_head_area=abs(headarea-expected_area)<1e-8,analytic_quadrature_area=abs(areas.sum()-expected_area)<1e-8,physical_point_barycentric_reconstruction=error<1e-7,independent_force_pullback=pull<1e-12,independent_virtual_work=work_error<1e-12,positive_nut_points_on_actual_nut=not badnut,free_spin_no_angular_connector=d['connector_law']['spin_free'] and d['connector_law']['angular_stiffness']==0.)
   patches.append(dict(source=ref(src/'summary.json'),bolt_index=j,checks={k:bool(v) for k,v in checks.items()},head_area_BRep_mm2=headarea,nut_area_BRep_mm2=nutarea,head_quadrature_points=len(points),outside_Front_points=bad,positive_nut_points=positive,outside_nut_points=badnut,point_error_mm=error,pullback_error=pull,work_error=work_error,conditional_bolt_N=bforce,mean_head_pressure_requirement_MPa=bforce/headarea,mean_nut_pressure_requirement_MPa=bforce/nutarea,nominal_tensile_requirement_MPa=bforce/5.03,delivered_allowable_MPa=None,preload_N=None,actual_pressure_solution=False))
 pairs=[]
 for a,b in zip(rows[:-1],rows[1:]):
  rel={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['energy_Nmm','maximum_displacement_mm','bolt_energy_Nmm']};rel.update({f'bolt{i}':abs(a['bolt_N'][i]-b['bolt_N'][i])/max(abs(b['bolt_N'][i]),1e-30) for i in range(2)});pairs.append(dict(h_mm=[a['h_mm'],b['h_mm']],contact_size_mm=[a['contact_size_mm'],b['contact_size_mm']],relative=rel,original_onepercent_pass=all(v<=.01 for v in rel.values()),system_convergence_qualified=False))
 dump(out/'audits.json',dict(rows=rows,physical_head_nut_support=patches));checks=dict(independent_local_elements=all(all(r['checks'].values()) for r in rows),finite_source_footprints_and_head_work=all(all(p['checks'].values()) for p in patches),independent_consistent_selfweight=all(all(r['consistent_selfweight_checks'].values()) for r in rows))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FLATSEAT_SELFWEIGHT_FINITE_SUPPORT_AND_WHOLE_FRAME_INDEPENDENT_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),existing_element_verifier=ref(ROOT/'scripts/verify_keyseat_elements109.py'),audits=ref(out/'audits.json'),checks=checks,selfweight_mesh_CAD_mass_relative_errors=[r['selfweight_mesh_CAD_mass_relative_errors'] for r in rows],mesh_pairs=pairs,finite_deformed_wrench_errors_N_Nmm=[r['finite_deformed_wrench_error_N_Nmm'] for r in rows],finite_deformed_wrench_pass=all(r['finite_deformed_wrench_pass'] for r in rows),bolt_requirements=patches,newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Actual new billet Front/ISO4762head finite ring verified on source solids. All pressure support points and spatial work independently reconstructed.','Uniform finite axial-only connector does not certify deformedhead gap/pressure, bolt bending or nuthelices; angular/lateral stiffness explicitly zero, no arbitrary spinfix.','Actual FrontBack conditional tetra bodygravity included and independently reconstructed. Linear one-way Frame response, conditionalE/densities, idealRoot/rigidRail/zero retainedpreload remain assumptions. Finite deformed wrench and original mesh failures are reported separately.','No globalenergy/history/time.1percent/finishedcable/sourceallowables/protectedpeak/duty/Stage1/final3Finger or22gate qualification.']))
 print(json.dumps(dict(checks=checks,mesh_pairs=pairs,finite_wrench=[r['finite_deformed_wrench_error_N_Nmm'] for r in rows])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
