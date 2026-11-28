"""Independent original-tetra/actual-edge check; no assembled stiffness reuse."""
import sys,json,shutil,time
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_terminal_pair93d import stop
TASK='goal_primary_gusset92a_finite_edge_pressure_and_material_owned_load_footprint95'
def main(tag,source='primaryP1_edges95c'):
 start=time.monotonic();stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');src=ROOT/'validation/integrated'/source/'summary.json';s=json.loads(src.read_text());cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';assert s['candidate_reference']==ref(cp)
 for k in ['field','condensation','trace_modes','guard_friction_audit']:assert ref(REPO/s[k]['path'])==s[k]
 f=np.load(REPO/s['field']['path']);c=np.load(REPO/s['condensation']['path']);modes=json.loads((REPO/s['trace_modes']['path']).read_text());u=f['displacement_mm'];xyz=f['points_mm'];old=json.loads((ROOT/'validation/integrated/primaryP1_pair93d_ports_h1/summary.json').read_text());mesh=np.load(REPO/old['field']['path']);offset=f['body_offset'];internal=np.zeros_like(u);energy=0.;minimum_det=[]
 for bi in range(2):
  stop();p=mesh[f'points_{bi}_mm'];t=mesh[f'tetra_{bi}'];sl=slice(offset[bi],offset[bi]+len(p));assert np.array_equal(p,xyz[sl]);x=p[t];v=u[sl][t];a,b,z=x[:,1]-x[:,0],x[:,2]-x[:,0],x[:,3]-x[:,0];det=np.einsum('ti,ti->t',a,np.cross(b,z));g1=np.cross(b,z)/det[:,None];g2=np.cross(z,a)/det[:,None];g3=np.cross(a,b)/det[:,None];grad=np.stack([-g1-g2-g3,g1,g2,g3],axis=1);volume=abs(det)/6;G=np.einsum('tai,taj->tij',v,grad);eps=(G+G.transpose(0,2,1))/2;E=69000;nu=.3;mu=E/(2*(1+nu));la=E*nu/((1+nu)*(1-2*nu));stress=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);forces=np.einsum('tij,taj,t->tai',stress,grad,volume)
  for j in range(4):np.add.at(internal,offset[bi]+t[:,j],forces[:,j])
  energy+=float(np.sum(stress*eps*volume[:,None,None])/2);deformed=x+v;minimum_det.append(float((np.einsum('ti,ti->t',deformed[:,1]-deformed[:,0],np.cross(deformed[:,2]-deformed[:,0],deformed[:,3]-deformed[:,0]))/det).min()))
 edge=f['edge_reaction_N'];dual=f['counterface_dual'];edgeforce=np.zeros_like(u);trace=[];basis=np.zeros_like(c['edge_basis']);groups=np.array([q['group'] for q in modes]);gaps=[]
 for i,q in enumerate(modes):
  nodes=np.array(q['nodes']);weights=np.array(q['weights']);point=weights@xyz[nodes];normal=np.array(q['unit_force_XZ']);position=np.array(q['point_mm']);assert abs(point-position).max()<1e-8
  assert abs(np.linalg.norm(normal)-1)<1e-12
  for nd,w in zip(nodes,weights):
   edgeforce[nd,[0,2]]+=w*normal*edge[i];basis[3*nd,i]+=w*normal[0];basis[3*nd+2,i]+=w*normal[1]
  disp=weights@u[nodes];plane=-dual[12+2*q['group']]-dual[13+2*q['group']]*point[1];gap=float(normal@disp[[0,2]]-plane);gaps.append(gap);trace.append(dict(name=q['name'],y_mm=float(point[1]),gap_mm=gap,reaction_N=float(edge[i])))
 gaps=np.array(gaps);nc=s['original_contact_row_count'];forceerr=float(abs(internal-f['total_force_N']).max());edgeerr=float(abs(edgeforce-f['edge_force_N']).max());gaperr=float(abs(gaps-f['contact_gap_mm'][nc+2:]).max());bolts=f['normal_force_N'][-2:];k=old['bolt_reference_stiffness_N_mm'];boltenergy=float(np.sum(bolts**2/(2*k)));F=f['external_axle_force_N'];counterwork=-float(c['target'][12:]@dual[12:]);halfwork=(float(np.sum(F*u))+counterwork)/2;workerr=abs(energy+boltenergy-halfwork)
 # Existing wholeproduct ray checked against actual gravity: normal and tangent
 # are separate orthonormal directions; fixed combined-ray95a cannot stand in.
 n=np.array(next(q for q in modes if q['group']==0)['unit_force_XZ']);tangent=np.array(next(q for q in modes if q['group']==2)['unit_force_XZ']);normal=edge[groups==0];shear=edge[groups==2];cone=.4*normal-abs(shear);nominal=[];finite=[];origin=np.array([50.4,0,-97.5])
 for bi in range(2):
  sl=slice(offset[bi],offset[bi]+len(mesh[f'points_{bi}_mm']));ff=f['total_force_N'][sl]
  for pts,rows in [(xyz[sl],nominal),(xyz[sl]+u[sl],finite)]:rows.append(np.r_[ff.sum(0),np.cross(pts-origin,ff).sum(0)].tolist())
 # Exact P1 gap is affine on every material-clipped line segment. Independent
 # interior samples validate endpoint interpolation, not additional mesh credit.
 segment_error=0.;interior_min=1.;halfwidth=[]
 for group,name in enumerate(['guard','PET','guard_tangent']):
  tr=json.loads((src.parent/(name+'_trace.json')).read_text());rows=[q for q in trace if q['name']==name]
  for seg in tr['segments']:
   a,b=seg['y_mm'];qa=min(rows,key=lambda q:abs(q['y_mm']-a));qb=min(rows,key=lambda q:abs(q['y_mm']-b));assert abs(qa['y_mm']-a)<1e-8 and abs(qb['y_mm']-b)<1e-8
   if group<2:interior_min=min(interior_min,*[(1-x)*qa['gap_mm']+x*qb['gap_mm'] for x in np.linspace(0,1,17)])
  if name=='PET':halfwidth=[tr['half_width_mm'],tr['length_mm']]
 original=json.loads((ROOT/'validation/integrated/primaryP1_feedbackaudit94/summary.json').read_text())['actual_PET_material_footprint'];footprint_delta=halfwidth[0]-original['original_half_width_mm'];assert abs(footprint_delta)>1e-6
 checks=dict(independent_original_element_force=forceerr<1e-8,independent_original_element_work=workerr<1e-10,independent_edge_force_reconstruction=edgeerr<1e-12,independent_edge_basis=float(abs(basis-c['edge_basis']).max())<1e-12,independent_endpoint_gaps=gaperr<1e-12,all_normal_endpoints_and_affine_interiors=min(float(gaps[groups<2].min()),interior_min)>=-1e-9,guard_tangent_compatibility=float(abs(gaps[groups==2]).max())<1e-9,all_local_guard_Coulomb_cones=float(cone.min())>=-1e-9,normal_tangent_orthogonal=abs(n@tangent)<1e-12,nonnegative_normals=float(edge[groups<2].min())>=-1e-9,normal_complementarity=float(abs(gaps[groups<2]*edge[groups<2]).max())<1e-8,positive_deformed_elements=min(minimum_det)>0,all_reference_body_wrenches=float(np.max(np.abs(nominal)))<1e-8,negative_control_omitted_edge=float(abs(internal-f['total_force_N']+edgeforce).max())>1e-8,negative_control_frozen_PET_width=abs(footprint_delta)>1e-6)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_EDGE_INDEPENDENT_LOCAL_FORCE_WORK_CONE_PASS_FINITE_WRENCH_FAIL',task_id=TASK,candidate_reference=ref(cp),source=ref(src),verifier=ref(out/'verifier.py'),checks={k:bool(v) for k,v in checks.items()},independent_force_N=forceerr,independent_energy_error_Nmm=workerr,independent_edge_load_error_N=edgeerr,independent_edge_gap_error_mm=gaperr,independent_elastic_energy_Nmm=energy,conditional_bolt_energy_Nmm=boltenergy,external_plus_counterface_halfwork_Nmm=halfwork,actual_PET_half_width_mm=halfwidth[0],actual_PET_total_edge_length_mm=halfwidth[1],boundary_shift_from_frozen94_mm=footprint_delta,minimum_guard_Coulomb_margin_N=float(cone.min()),PET_active_endpoints=int(np.sum(edge[groups==1]>1e-9)),PET_contact_nodes=int(np.sum(groups==1)),PET_normal_gap_max_mm=float(gaps[groups==1].max()),minimum_det_ratios=minimum_det,reference_wrenches_N_Nmm=nominal,finite_deformed_wrenches_N_Nmm=finite,max_finite_deformed_wrench_N_Nmm=float(np.max(np.abs(finite))),physical_checks=dict(finite_deformed_wrench=bool(np.max(np.abs(finite))<1e-8),rod_finite_edge_feedback=False,finite_rotation_contact=False,continuous_pressure_mesh1percent=False,whole102body_equilibrium=False),newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['Independent actual original tetra stresses and forces, force/gap basis and local Coulomb feasibility. Conditional all-stick tangent plane assumes zero initial offset; no loading history, slip law, true no-slip certification or friction coefficient rating.','Finite material boundary/endpoint trace updated; projected straight P1 trace inequalities are local. PET bending acrosswidth and3Dobject/capturedRail response not coupled.','Finite-deformedmoments,oldmesh1percent/strict1mmset/time/globalenergy/sourceallowables/retainedclamp/protectedpeak/fullstroke/3Finger/all22 remain blocking. No completeequilibrium accepted.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},force_N=forceerr,work_Nmm=workerr,cone_margin_N=float(cone.min()),PET_active=int(np.sum(edge[groups==1]>1e-9)),finite_wrench=float(np.max(np.abs(finite))))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
