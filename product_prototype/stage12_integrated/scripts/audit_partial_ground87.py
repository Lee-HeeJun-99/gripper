"""Independently inspect last preserved h4 fields after memory failure. No solve/retry."""
import json,sys,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump,sha
def main(tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py')
 src=ROOT/'validation/integrated/primaryP1_groundfinite87_h4n4b2';base=ROOT/'validation/integrated/primaryP1_groundcompliant86c_h4n4';journal=json.loads((src/'exchange.json').read_text());last=journal[-1];field=src/f'fields_exchange{last["exchange"]:02}.npz';fields=dict(np.load(field));cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';D=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());audits=[]
 for row in last['rows']:
  bodies=[]
  for k in range(2):
   b=dict(np.load(base/f'body{k}_operators.npz'));p=b['points_mm'];t=b['tetra'];u=fields[f'{row["case"]}_body{k}_u'];f=fields[f'{row["case"]}_body{k}_f'];x=p[t];M=np.concatenate([np.ones((*x.shape[:2],1)),x],axis=2);vol=abs(np.linalg.det(M))/6;gr=np.linalg.inv(M)[:,1:,:].transpose(0,2,1);du=np.einsum('tai,taj->tij',u[t],gr);eps=(du+du.swapaxes(-1,-2))/2;E,nu=(69000,.33) if k==0 else (200000,.3);mu=E/(2*(1+nu));la=E*nu/((1+nu)*(1-2*nu));stress=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',stress,gr,vol);internal=np.zeros_like(p)
   for j in range(4):np.add.at(internal,t[:,j],ef[:,j])
   energy=float(np.sum(np.sum(stress*eps,axis=(1,2))*vol)/2);work=float(np.sum(u*f)/2);balance=np.r_[f.sum(0),np.cross(p,f).sum(0)]
   bodies.append(dict(body=k,nodes=len(p),tetra=len(t),force_residual_N=float(abs(internal-f).max()),independent_energy_Nmm=energy,half_external_work_Nmm=work,energy_residual_Nmm=energy-work,world_sixwrench_N_Nmm=balance.tolist(),maximum_displacement_mm=float(np.linalg.norm(u,axis=1).max()),force_energy_wrench_reproduced=bool(abs(internal-f).max()<1e-8 and abs(energy-work)<1e-10 and abs(balance).max()<1e-8)))
  audits.append(dict(case=row['case'],body=bodies,producer_minimum_finite_gap_mm=row['minimum_finite_gap_mm'],producer_checks=row['checks'],accepted_conditional_reference=False,reason='Saved last h4 exchange still fails finitegap. Independent force/energy/wrench reproduction does not repair it. Expansion then exhausted4GiB; no final operator/field invented.'))
 dump(out/'audits.json',audits)
 dump(out/'summary.json',dict(status='ACTUAL_P1_H4_PRESERVED_PARTIAL_FIELDS_INDEPENDENT_FORCE_ENERGY_AUDIT_NOT_CONVERGENCE',task_id='goal_primary_threadreserve84a_finite_seat_and_source_connector_closure87',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),base_operators=[ref(base/f'body{k}_operators.npz') for k in range(2)],source_exchange=ref(src/'exchange.json'),field_source=ref(field),failed_execution=ref(ROOT/'validation/integrated/primary87_finite4_execution/execution.json'),last_completed_exchange=last['exchange'],ports=last['ports'],audits=ref(out/'audits.json'),accepted_conditional_references=0,mesh_qualified=False,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Independent elementstress, force, energy and worldbalance from preserved fields. No producer stiffness or fitted force.','Finitegap values explicitly producer observations from exact overlay cache; not reclassified as independent finitecontact PASS. Partial unconverged contact is excluded from spatial certification.']))
 print(json.dumps(audits),flush=True);return 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
