"""Independent physical gap, spatial wrench, finite footprint and gauge audit."""
import sys,json,shutil
import numpy as np
from scipy.spatial import ConvexHull
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_counterbody106 import CP,TASK
from primary_carrier_frame104 import stop

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');audits=[];K=200000*np.pi*2.386**2/4/6.8
 for source in sources:
  src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());parent=REPO/s['source_result']['path'];ps=json.loads(parent.read_text());obj=REPO/ps['source_result']['path'];os=json.loads(obj.read_text());base=REPO/os['source_result']['path'];nuts=json.loads((base.parent/'bolt_ports.json').read_text());xx=np.load(src/'field.npz')['points_mm'];rows=json.loads((src/'surface_rows.json').read_text());bb=[]
  for bi,rr in enumerate(rows):
   sol=json.loads((src/f'bolt{bi}.json').read_text());R=np.array(sol['rotation']);c=np.array(sol['head_center_mm']);e=sol['axial_extension_mm'];p=np.array([np.array(r['weights'])@xx[r['nodes']] for r in rr]);z=(p-c)@R;nut=np.array([r['kind']=='hexnut_corner' for r in rr]);rad=np.hypot(z[:,1],z[:,2]);g=(z[:,0]+rad)/np.sqrt(2);g[nut]=3.8+e-z[nut,0];n=np.c_[np.ones(len(rr)),z[:,1:]/rad[:,None]]/np.sqrt(2);n[nut]=[-1,0,0];n=n@R.T;forces=np.array([r['force_N'] for r in rr]);body=np.c_[n,np.cross(p-c,n)];B=np.c_[-n,-np.cross(p-c,n),nut.astype(float)];station=np.r_[np.zeros(6),K*e]-B.T@forces;storedg=np.array([r['gap_mm'] for r in rr]);wrench=body.T@forces;spin=np.r_[np.zeros(3),R[:,0],0.];spin_response=float(abs(B@spin).max());active=B[forces>1e-9];sv=np.linalg.svd(active,compute_uv=False)
   hull=ConvexHull(np.array(nuts[bi]['hull_YZ_mm']));yz=z[nut,1:]+[sol['y_mm'],-88.];outside=yz@hull.equations[:,:2].T+hull.equations[:,2];cone_z=z[~nut,0];support=dict(maximum_nut_outside_source_hex_mm=float(outside.max()),cone_min_local_X_mm=float(cone_z.min()),cone_max_local_X_mm=float(cone_z.max()),nut_inside_actual_rotated_footprint=bool(outside.max()<=1e-9),cone_inside_actual_axial_support=bool(cone_z.min()>=-3.-1e-9 and cone_z.max()<=-1.7+1e-9))
   checks=dict(independent_gap=float(abs(g-storedg).max())<1e-10,independent_normal=float(abs(n-np.array([r['normal'] for r in rr])).max())<1e-10,nonpenetration=float(g.min())>=-1e-9,nonnegative=float(forces.min())>=-1e-9,complementarity=float(abs(forces*g).max())<1e-8,spatial_stationarity=float(abs(station).max())<1e-8,body_wrench=float(abs(wrench).max())<1e-8)
   bb.append(dict(y_mm=sol['y_mm'],checks=checks,support=support,minimum_gap_mm=float(g.min()),maximum_gap_difference_mm=float(abs(g-storedg).max()),stationarity=station.tolist(),body_wrench=wrench.tolist(),axial_spin_constraint_response=spin_response,active_constraint_singular_values=sv.tolist(),active_constraint_rank=int(np.linalg.matrix_rank(active,tol=1e-9)),axial_force_N=K*e,spring_energy_Nmm=K*e*e/2,local_model_pass=all(checks.values()),finite_physical_support_pass=all(v for k,v in support.items() if k.endswith('footprint') or k.endswith('support'))))
  audits.append(dict(source=ref(src/'summary.json'),bolts=bb))
 pairs=[]
 if len(audits)==2:
  for a,b in zip(audits[0]['bolts'],audits[1]['bolts']):
   rel={k:abs(a[k]-b[k])/abs(b[k]) for k in ['axial_force_N','spring_energy_Nmm']};pairs.append(dict(y_mm=a['y_mm'],relative=rel,original1percent_pass=all(v<=.01 for v in rel.values()),whole_system_convergence=False))
 dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_SMOOTH_GAP_WRENCH_FINITE_SUPPORT_AND_SPIN_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),audits=audits,mesh_contrasts=pairs,all_local_checks=all(b['local_model_pass'] for a in audits for b in a['bolts']),all_finite_support=all(b['finite_physical_support_pass'] for a in audits for b in a['bolts']),accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Independent spatial7DOF wrench uses analytic radial cone normals, not producer complex chart derivative.','Source cone axial span and actual posed source hex hull are checked. Mathematical infinite cone/plane admissibility cannot certify finite product contact.','Axisymmetric cone and plane ports leave axial spin unconstrained; source hex footprint is finite and NOT axisymmetric. No arbitrary rotation fixation adopted.','No original thresholds changed. All22 system gates remain unqualified.']))
 print(json.dumps(dict(audits=audits,mesh_contrasts=pairs)),flush=True);return 0 if all(b['local_model_pass'] and b['finite_physical_support_pass'] for a in audits for b in a['bolts']) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
