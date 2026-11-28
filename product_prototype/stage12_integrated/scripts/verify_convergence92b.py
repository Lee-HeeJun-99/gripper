"""Independent actual-P1 two-island virtual work and transparent mesh contrasts.
No BRep/continuum/global-energy credit is inferred from this mathematical audit.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,sha,dump
from primary_tabs_independent80 import independent
from primary_module_design import route
from verify_islands92 import independent_interface
TASK='goal_primary_slideclear91d_fullstroke_contact_and_calibrated_joint92'
def material(q,L,s,offset):
 nodes,a,e,_=q;n=len(e);h=L/n;i=min(int(float(np.real(s))/h),n-1);f=(s-i*h)/h;aa=a[i];bb=aa+f*(a[i+1]-aa);mid=(aa+bb)/2;d=bb-aa
 return nodes[i]-h*f*(1+e[i])*np.sinc(d/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+offset*np.array([-np.cos(bb),np.sin(bb)])
def geometry(v,n,s):
 data,P,_=independent(v,n);th=data[0][1][-1];R=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]]);end=data[0][0][-1];B=end+R@[-.0224,-.009];c=R.T@(material(data[1],.0862,s,.00015)-end)+[.0504,-.095]
 return data,P,B,c

def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in D['part_references'].values());sources=['primaryP1_islands92b_40n32','primaryP1_islands92c_40n64','primaryP1_islands92c_40n128'];audits=[];observables=[]
 for source in sources:
  src=ROOT/'validation/integrated'/source/'cases.json';r=json.loads(src.read_text())[0];n=r['mesh'];v=np.array(r['state']);s=r['corner_station_m'];sp=r['secondary_contact_station_m'];sr=r['secondary_rail_station_m'];sp2=r['additional_contact_station_m'];sr2=r['additional_rail_station_m'];data,P,B,c=geometry(v,n,s);grad=np.zeros(4*n);JP=np.zeros((2,4*n));JB=JP.copy();JC=JP.copy();J1=np.zeros(4*n);J2=J1.copy()
  for j in range(4*n):
   z=v.astype(complex);z[j]+=1e-25j;dd,p,b,cc=geometry(z,n,s);grad[j]=sum(q[3] for q in dd).imag/1e-25;JP[:,j]=p.imag/1e-25;JB[:,j]=b.imag/1e-25;JC[:,j]=cc.imag/1e-25;J1[j]=independent_interface(z,n,sp,sr).imag/1e-25;J2[j]=independent_interface(z,n,sp2,sr2).imag/1e-25
  direction=P-[0,.020];u=direction/np.linalg.norm(direction);k=.01125/np.linalg.norm(direction);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0.,.020])+.01125*nr;dd=(Q-P)/np.linalg.norm(Q-P);w=.1*9.80665/3;f=grad+w*JB[1]-r['normal_N']*JB[0]-r['tension_N']*(dd@JP)-JC.T@r['corner_force_local_XZ_N']-J1*r['secondary_contact_normal_N']-J2*r['additional_contact_normal_N'];scale=np.r_[np.full(n,.088),np.full(n,.088e-4),np.full(n,.0862),np.full(n,.0862e-4)];force=float(np.linalg.norm(f/scale));slope1=float(independent_interface(v,n,sp+1e-25j,sr).imag/1e-25);slope2=float(independent_interface(v,n,sp2+1e-25j,sr2).imag/1e-25);gap1=float(independent_interface(v,n,sp,sr));gap2=float(independent_interface(v,n,sp2,sr2));corner_tangent=float(geometry(v,n,s+1e-25j)[3].imag@r['corner_force_local_XZ_N']/1e-25);checks=dict(source_local_accepted=bool(r['conditional_active_branch_accepted']),force=force<1e-8,paired_contact_gaps=max(abs(gap1),abs(gap2))<1e-9,both_free_material_stationarity=max(abs(slope1),abs(slope2))<1e-8,corner_stationarity=abs(corner_tangent)<1e-8,energy=abs(sum(q[3] for q in data)-r['stored_energy_J'])<1e-13)
  checks={k:bool(v) for k,v in checks.items()}
  audits.append(dict(source=ref(src),mesh=n,checks=checks,independent_force_N=force,contact_gaps_m=[gap1,gap2],free_material_stationarity=[slope1,slope2],corner_virtual_work_N=corner_tangent,negative_control_omit_lower_force_N=float(np.linalg.norm((f+J1*r['secondary_contact_normal_N'])/scale)),negative_control_omit_captured_force_N=float(np.linalg.norm((f+J2*r['additional_contact_normal_N'])/scale)),not_BRep_validation=True))
  observables.append(dict(mesh=n,normal_N=r['normal_N'],tension_N=r['tension_N'],stored_energy_J=r['stored_energy_J'],flexible_contact_normal_N=r['secondary_contact_normal_N'],captured_contact_normal_N=r['additional_contact_normal_N'],corner_force_norm_N=float(np.linalg.norm(r['corner_force_local_XZ_N'])),cable_port_X_m=float(P[0]),cable_port_Z_m=float(P[1]),object_edge_Z_m=float(B[1]),PET_corner_station_m=s,lower_PET_contact_station_m=sp,upper_PET_contact_station_m=sp2))
 pairs=[]
 for a,b in zip(observables[:-1],observables[1:]):
  relative={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in a if k!='mesh'};pairs.append(dict(meshes=[a['mesh'],b['mesh']],relative=relative,below_original_1percent={k:bool(v<=.01) for k,v in relative.items()},all_observables_below_1percent=all(v<=.01 for v in relative.values()),individually_accepted_mathematical_states=True))
 dump(out/'summary.json',dict(status='ACTUAL_P1_TWO_PHYSICAL_CONTACT_ISLANDS_INDEPENDENT_MATH_CHECKS_AND_MESH_FAIL_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),dependencies=[ref(ROOT/'scripts'/q) for q in ['primary_tabs_independent80.py','verify_islands92.py']],audits=audits,observables=observables,mesh_pairs=pairs,criteria_unchanged=dict(force_N=1e-8,gap_m=1e-9,spatial_relative=.01,time_relative=.001),contact_normal_convergence=all(q['all_observables_below_1percent'] for q in pairs),time_convergence=None,global_energy_closure=None,actual_whole_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Independent complex-step circular-arc energy and paired normal pullbacks at actual finite flexible and captured material stations, not a new constitutive model.','Only the source-declared hypothetical100g threeway gravity share/mu.4/typicalmaterials/idealRoot/rigidTerminal static reduction. No new dynamic states or global energy identity.','Do not hide individual contact reaction mesh FAIL behind stable total force/tension/energy. 128-element mathematical acceptance does not inherit 64-element BRep/cable certification.']))
 print(json.dumps(dict(audits=audits,mesh_pairs=pairs)),flush=True);return 0 if all(all(q['checks'].values()) for q in audits) and all(q['all_observables_below_1percent'] for q in pairs) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
