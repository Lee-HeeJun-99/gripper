"""Independent two-body + axial-spring static work identity for same P1.
Explicit rest-shortening work is included; NOT global trajectory energy closure.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump,sha

def main(tag,source,audit_tag):
 assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());cp=REPO/s['candidate_reference']['path'];assert ref(cp)==s['candidate_reference'];D=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in D['part_references'].values());a=[dict(np.load(src/f'body{k}_operators.npz')) for k in range(2)];fields=dict(np.load(src/'fields.npz'));rows=json.loads((src/'rows.json').read_text());boltids=json.loads((src/'added_points.json').read_text())['bolt_columns'];audits=[]
 for row in rows:
  audit=ROOT/'validation/integrated'/audit_tag/'audits.json';verified=json.loads(audit.read_text());vr=next(q for q in verified if q['case']==row['case']);x=np.array(row['contact_force_N']);P=np.array(row['bolt_tension_N']);extension=np.array(row['bolt_extension_mm']);delta=np.array(row['rest_shortening_mm']);bodyE=sum(q['independent_energy_Nmm'] for q in vr['body']);sourcework=0.;contactwork=0.;rel=[]
  for k,b in enumerate(a):
   u=fields[f'{row["case"]}_body{k}_u'].ravel();f=fields[f'{row["case"]}_body{k}_f'].ravel();fc=b['F'][:,:len(x)]@x;sourcework+=float((f-fc)@u);contactwork+=float(fc@u);rel.append(b['F'][:,boltids].T@u)
  joint_separation=rel[0]+rel[1];springE=float(P@extension/2);restwork=float(P@delta);E=bodyE+springE;residual=2*E-sourcework-restwork;kinematic=joint_separation+extension-delta;checks=dict(static_eigenstrain_work=abs(residual)<1e-10,connector_compatibility=float(abs(kinematic).max())<1e-9,independent_finitecontact=vr['accepted_only_reference'],positive_spring_energy=springE>0,positive_compressive_bearing_trace=vr['checks']['nonnegative_bearing_pressure'])
  # Explicit negative control removes real rest-shortening work; it must fail.
  omitted=2*E-sourcework;checks['omitted_rest_work_rejected_or_zero_shortening_exact']=abs(omitted)>1e-10 if row['free_shortening_force_reference_N'] else abs(omitted)<1e-10
  audits.append(dict(case=row['case'],body_strain_energy_Nmm=bodyE,axial_spring_energy_Nmm=springE,total_conditional_strain_energy_Nmm=E,signed_source_cut_work_Nmm=sourcework,rest_shortening_work_Nmm=restwork,contact_force_work_Nmm=contactwork,static_identity_residual_Nmm=residual,bolt_compatibility_mm=kinematic.tolist(),omitted_rest_work_residual_Nmm=omitted,checks=checks,accepted_static_reference=all(checks.values()),global_assembly_energy_qualified=False))
 dump(out/'audits.json',audits);dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_TWO_BODY_SPRING_STATIC_WORK_REFERENCE_NOT_GLOBAL_ENERGY',task_id=s['task_id'],candidate_reference=ref(cp),source=ref(src/'summary.json'),independent_element_audit=ref(audit),verifier=ref(out/'verifier.py'),audits=ref(out/'audits.json'),accepted_references=sum(q['accepted_static_reference'] for q in audits),rows=len(audits),newly_qualified_system_gate_ids=[],whole_system_release=False,global_energy_qualified=False,limitations=['Static linear-elastic equilibrium with explicit eigenstrain work only. No rest-work term replaced byzero. Sources are actualfinitefaceNeumanncuts with hypotheticallocalFingerload.','Includesbothfullbodiesandconditionalaxialspringstoredenergy. ExcludesfullFinger/Root/Motor/internaljoint/head/nut/thread/host/dynamics/damping/frictiontrajectory; no totalproductenergyorrealpreloadcertificate.']))
 print(json.dumps(audits),flush=True);return 0 if all(q['accepted_static_reference'] for q in audits) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
