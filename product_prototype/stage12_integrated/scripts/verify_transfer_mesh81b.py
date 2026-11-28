"""Same actual-product free-body normal-load structural mesh comparison."""
import sys,json,shutil
from pathlib import Path
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_shoulders80d/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/r['path'])==r['SHA256'] for r in cad['part_references'].values());groups=[]
 for label,tags,key in [('TerminalFront',['primaryP1_guardtransfer81b_h2','primaryP1_guardtransfer81b_h1','primaryP1_guardtransfer81b_h05'],'normal_work_compliance_mm_N'),('WindowFixture',['primaryP1_windowcompliance81_h8','primaryP1_windowcompliance81_h6','primaryP1_windowcompliance81_h4','primaryP1_windowcompliance81b_h3'],'port_work_compliance_rad_Nmm')]:
  sources=[];pairs=[];prior=None
  for tag in tags:
   path=ROOT/'validation/integrated'/tag/'summary.json';d=json.loads(path.read_text());assert d['candidate_reference']==ref(cp);assert all(all(r['checks'].values()) for r in d['rows']);sources.append(ref(path))
   if prior:
    rr=[]
    for a,b in zip(prior['rows'],d['rows']):
     met={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in [key,'maximum_displacement_mm','max_element_vonMises_MPa']};rr.append(dict(relative=met,all_below_1percent=all(x<=.01 for x in met.values())))
    pairs.append(dict(h_mm=[prior['h_mm'],d['h_mm']],branches=rr,all_below_1percent=all(q['all_below_1percent'] for q in rr)))
   prior=d
  groups.append(dict(part=label,sources=sources,adjacent_mesh_pairs=pairs,base_to_finest=[{k:abs(json.loads((REPO/sources[0]['path']).read_text())['rows'][j][k]-b[k])/max(abs(b[k]),1e-30) for k in [key,'maximum_displacement_mm','max_element_vonMises_MPa']} for j,b in enumerate(prior['rows'])],finest_rows=prior['rows'],mesh_qualified=all(p['all_below_1percent'] for p in pairs)))
 dump(out/'summary.json',dict(status='ACTUAL_PRODUCT_GUARD_AND_WINDOW_STRUCTURAL_MESH_COMPARISON_NOT_RELEASE',task_id='goal_primary_shoulders80d_full_material_contact_load81',candidate_reference=ref(cp),groups=groups,criteria=dict(mesh_relative_max=.01,time_relative_max=.001),actual_90part_operating_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Actual complete CAD parts and finite self-balanced surface tractions with six neutral gauges, not ideal coupons. Unit normal/couple branches are reference load transfers, NOT adopted operating states or full coupled support bounds.','Assumed typical elastic moduli only; no source material strength minima, preload, host, manufacturing or full global energy/time proof. Failed convergence blocks numerical and system qualification.']))
 print(json.dumps([dict(part=g['part'],mesh_qualified=g['mesh_qualified'],pairs=g['adjacent_mesh_pairs']) for g in groups]));return 0 if all(g['mesh_qualified'] for g in groups) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
