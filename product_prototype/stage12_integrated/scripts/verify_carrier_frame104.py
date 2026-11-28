"""Independent existing element/contact audit plus actual carrier six-wrench port.
Read-only, no physical threshold or historical evidence changes.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from verify_reliefframe97 import audit
from primary_islands92c import stop
from primary_carrier_potential104 import CP,TASK

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');rows=[];ports=[]
 D=json.loads(CP.read_text());historical=ROOT/'cad/exports/primaryP1_relief97a/definition.json';old=json.loads(historical.read_text());same=all(D['part_references'][k]==old['part_references'][k] for k in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK']);assert same
 for source in sources:
  r=audit(source);rows.append(r);p=ROOT/'validation/integrated'/source/'carrier_port.json';s=json.loads(p.read_text());d=np.load(ROOT/'validation/integrated'/source/'field.npz');pp=d['points_0_mm'];nn=len(pp);ff=d['external_axle_force_N'][:nn];origin=np.array([50.4,0,-97.5]);W=np.r_[ff.sum(0),np.cross(pp-origin,ff).sum(0)];target=np.array(s['nominal_Front_target_wrench_N_Nmm']);ferr=float(abs(W-target).max());ports.append(dict(source=ref(p),independent_nodal_wrench_N_Nmm=W.tolist(),target_N_Nmm=target.tolist(),error_N_Nmm=ferr,fullsix_wrench_pass=ferr<1e-8,source_unchanged_Front_Back=same,source_port_pressure_minimax_MPa=s['pressure_minimax_MPa'],pressure_is_capacity_bound=False))
 pairs=[]
 for a,b in zip(rows[:-1],rows[1:]):
  relative={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in ['energy_Nmm','maximum_displacement_mm']};relative.update({f'bolt{i}':abs(a['bolt_N'][i]-b['bolt_N'][i])/max(abs(b['bolt_N'][i]),1e-30) for i in range(2)});pairs.append(dict(meshes=[a['h_mm'],b['h_mm']],contact_sizes=[a['contact_size_mm'],b['contact_size_mm']],relative=relative,original_onepercent_pass=all(v<=.01 for v in relative.values()),system_convergence_qualified=False))
 checks=dict(independent_local_elements_contact=all(all(r['checks'].values()) for r in rows),independent_fullsix_port=all(p['fullsix_wrench_pass'] for p in ports),source_Front_Back_identical=same)
 dump(out/'audits.json',dict(rows=rows,ports=ports));dump(out/'summary.json',dict(status='ACTUAL_P1_SPATIAL_CARRIER_TO_REAL_FRONT_BACK_INDEPENDENT_SIX_WRENCH_ELASTIC_CONTACT_AUDIT_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),existing_verifier=ref(ROOT/'scripts/verify_reliefframe97.py'),audits=ref(out/'audits.json'),checks=checks,mesh_pairs=pairs,finite_deformed_wrench_errors_N_Nmm=[r['finite_deformed_wrench_error_N_Nmm'] for r in rows],finite_deformed_wrench_pass=all(r['finite_deformed_wrench_pass'] for r in rows),newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual spatialcarrier/gravity sixwrench represented by positive surface pressure on sameFront bore. Minimax pressure is one forceallocation, not actualshaftcontact or strength upperbound.','Whole actualFrame floating Neumann/contact problem, all existingRailcapture/split/bolts/curvedsurface/Coulombcone rows kept. Conditional typical materials, assumedconnectors, zero retainedpreload.','Finite-deformed wrench errors are reported without residual correction. Linearreference/localwork PASS cannot replace finite/product equilibrium or globalenergy.','One-way carrier->Frame response; rod/Frameiteration, ownFramegravity, actualshaftpressure, forceclosure/history/time/globalenergy/sourceallowables/Stage1/final3Finger/all22 remain.']))
 print(json.dumps(dict(checks=checks,pairs=pairs,finite_wrench=[r['finite_deformed_wrench_error_N_Nmm'] for r in rows],port_errors=[p['error_N_Nmm'] for p in ports])),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
