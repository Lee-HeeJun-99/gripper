"""Independent finite spatial-Jacobian and actual local-contact verification."""
import sys,json,shutil
import numpy as np
from scipy.linalg import expm
from baseline_registry import ROOT,REPO,ref,dump
from primary_carrier_frame104 import stop
from primary_finite_counterbody106 import TASK,CP

def crossmat(w):
 a,b,c=w;return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');audits=[];rng=np.random.default_rng(1006);K=200000*np.pi*2.386**2/4/6.8
 for source in sources:
  src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());assert s['candidate_reference']==ref(CP);parent=REPO/s['source_result']['path'];pats=json.loads((parent.parent/'patches.json').read_text());aa=[]
  for bi in range(2):
   sol=json.loads((src/f'bolt{bi}.json').read_text());rows=[r for r in pats if (r['point_mm'][1]<0)==(sol['y_mm']<0)];c=np.array(sol['head_center_mm']);R=np.array(sol['rotation']);e=sol['axial_extension_mm'];forces=np.array(sol['normal_patch_force_N']);G=[];jx=[];gap=[];worst=0.;maxasym=0.
   for r in rows:
    n=R@np.array(r['reference_normal']);x=np.array(r['point_mm']);delta=x-c;nut=r['kind']=='hexnut_plane';anchor=np.array(r['reference_anchor_mm']);g=n@delta-np.array(r['reference_normal'])@anchor-(e*r['reference_normal'][0] if nut else 0);gap.append(g);J=np.r_[-n,np.cross(n,delta),-r['reference_normal'][0] if nut else 0];G.append(J);jx.append(n)
    # Spatial force derivative, NOT symmetrized chart Hessian.
    H=np.zeros((10,10));H[:3,6:9]=-crossmat(n);H[3:6,6:9]=crossmat(n);H[6:9,:3]=crossmat(n);H[6:9,3:6]=-crossmat(n);H[6:9,6:9]=np.outer(n,delta)-(n@delta)*np.eye(3)
    direction=rng.normal(size=10);z=1j*1e-25;nn=expm(z*crossmat(direction[6:9]))@n;rr=delta+z*(direction[:3]-direction[3:6]);jc=np.r_[nn,-nn,np.cross(nn,rr),-r['reference_normal'][0] if nut else 0];dd=np.imag(jc)/1e-25;worst=max(worst,float(abs(dd-H@direction).max()));maxasym=max(maxasym,float(abs(H-H.T).max()))
   G=np.array(G);gap=np.array(gap);internal=np.r_[np.zeros(6),K*e];station=internal-G.T@forces;gaperr=float(abs(gap-np.array(sol['gaps_mm'])).max());comp=float(abs(gap*forces).max());checks=dict(all_patches_independent_gap=gaperr<1e-10,original_gap=float(gap.min())>=-1e-9,nonnegative=float(forces.min())>=-1e-9,original_complementarity=comp<1e-8,all7stationarity=float(abs(station).max())<1e-8,spatial_force_Jacobian_complex=worst<1e-8)
   aa.append(dict(y_mm=sol['y_mm'],checks=checks,patches=len(rows),gap_error_mm=gaperr,minimum_gap_mm=float(gap.min()),complementarity_Nmm=comp,stationarity_N_Nmm=station.tolist(),spatial_Jacobian_error=worst,spatial_Jacobian_maximum_asymmetry=maxasym,axial_force_N=K*e,axial_extension_mm=e,spring_energy_Nmm=K*e*e/2))
  audits.append(dict(source=ref(src/'summary.json'),bolts=aa))
 pairs=[]
 if len(audits)==2:
  for a,b in zip(audits[0]['bolts'],audits[1]['bolts']):
   rel={k:abs(a[k]-b[k])/abs(b[k]) for k in ['axial_force_N','axial_extension_mm','spring_energy_Nmm']};pairs.append(dict(y_mm=a['y_mm'],relative=rel,original1percent_pass=all(v<=.01 for v in rel.values()),whole_system_convergence=False))
 checks=dict(all_independent_local_verifications=all(all(b['checks'].values()) for a in audits for b in a['bolts']));dump(out/'audits.json',audits);dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_SEVEN_DOF_BOLT_CONTACT_AND_NONSYMMETRIC_SPATIAL_JACOBIAN_VERIFICATION_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),audits=ref(out/'audits.json'),checks=checks,mesh_contrasts=pairs,newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Independent complete local gap/complementarity/7DOF stationarity; no Scipyexit-only acceptance.','Spatial force Jacobian is nonsymmetric away from equilibrium; verified by independent complex rigid exponential and used with general LU.','Frozen deformed FrontBack contrast is not fullproduct, mesh1percent/time.1percent/history/globalenergy/sourcecapacity/Stage1/final3Finger certification.']))
 print(json.dumps(dict(checks=checks,pairs=pairs,audits=audits)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
