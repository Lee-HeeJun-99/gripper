"""Keep actual new CAD, reference branches and numerical qualification separate."""
import sys,json,shutil
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_capture82a/definition.json';cad=json.loads(cp.read_text());groups=[]
 specs=[('HistoricalParentGuardP2',['primaryP1_guardP2_82c_h2','primaryP1_guardP2_82c_h1','primaryP1_guardP2_82c_h05'],'normal_work_compliance_mm_N',False),('SameNewFrontGuardP2',['primaryP1_captureguardP2_82_h2','primaryP1_captureguardP2_82_h1'],'normal_work_compliance_mm_N',True),('SameNewFrontCapP2Local',['primaryP1_capturecapP2_82_h1','primaryP1_caplocalP2_82_025'],'axial_opening_compliance_mm_N',True),('UnchangedActualWindowFixtureP2',['primaryP1_fixtureP2_82_h8','primaryP1_fixtureP2_82_h6'],'port_work_compliance_rad_Nmm',True)]
 for label,tags,key,applicable in specs:
  sources=[];rows=[]
  for tag in tags:
   p=ROOT/'validation/integrated'/tag/'summary.json';d=json.loads(p.read_text());assert all(d['checks'].values());assert sha(REPO/d['STEP']['path'])==d['STEP']['SHA256'];part='BENCH_SUPPORT' if 'Fixture' in label else 'F0_TERMINAL_FRONT'
   if applicable:assert d['STEP']==cad['part_references'][part]
   sources.append(ref(p));rows.append(d)
  keys=[key,'maximum_displacement_mm','max_element_vonMises_MPa'];pairs=[]
  for a,b in zip(rows[:-1],rows[1:]):
   rel={k:abs(a[k]-b[k])/max(abs(b[k]),1e-30) for k in keys};pairs.append(dict(h_mm=[a['h_mm'],b['h_mm']],relative=rel,all_below_1percent=all(v<=.01 for v in rel.values())))
  groups.append(dict(part=label,sources=sources,applicable_to_current_same_STEP_unit_branch=applicable,adjacent_pairs=pairs,base_to_finest={k:abs(rows[0][k]-rows[-1][k])/max(abs(rows[-1][k]),1e-30) for k in keys},mesh_qualified=False,reason='Unchanged1percentFAIL; localcap has fixed1mm farfield and is NOT globalrefinement. Rawsharpstressalso unconverged.',finest_metrics={k:rows[-1][k] for k in keys}))
 contrasts=[]
 for name,p1,p2,key in [('NewGuard','primaryP1_captureguard82_h1','primaryP1_captureguardP2_82_h1','normal_work_compliance_mm_N'),('NewCapCoarse','primaryP1_capopening82_h1','primaryP1_capturecapP2_82_h1','axial_opening_compliance_mm_N'),('NewCapLocal025','primaryP1_caplocal82_025','primaryP1_caplocalP2_82_025','axial_opening_compliance_mm_N')]:
  a=ROOT/'validation/integrated'/p1/'summary.json';b=ROOT/'validation/integrated'/p2/'summary.json';aa=json.loads(a.read_text())['rows'][0];bb=json.loads(b.read_text());contrasts.append(dict(branch=name,P1=ref(a),P2=ref(b),same_load_restriction_N=bb['P1_load_restriction_error_N'],P1_compliance=aa[key],P2_compliance=bb[key],P1_deficit_relative_P2=1-aa[key]/bb[key],not_mesh_certificate=True))
 dump(out/'summary.json',dict(status='ACTUAL_NEW_CAPTURE_STRUCTURAL_REFERENCE_COMPARISON_ALL_SPATIAL_GATES_UNQUALIFIED',task_id='goal_primary_shoulders80d_exact_corner_and_structural_transfer82',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),groups=groups,polynomial_order_contrasts=contrasts,criteria=dict(mesh=.01,time=.001,force_N=1e-8,energy_absolute_Nmm=1e-10),newly_qualified_system_gate_ids=[],whole_system_release=False,actual_90part_operating_equilibria=0,limitations=['NewwholeFront Xguard and axialcapopening branches useactualCADandfinitefaces,notcoupons; allP2localchecksindependentlyverified. Neither isactualcoupledgravity/tendon/contact/preload.','OldparentGuardresults doNOTvalidatechangedFront. FixtureSTEPandunchangedports permitONLYsameunittractionpartreference,notcoupledhoststiffness orrealoperatingbounds.','AssumedtypicalE; sourcestrengthminima,pressure/strain/process/tolerance/preload,mesh/time/globalenergy and all22remainunqualified.']))
 print(json.dumps(dict(groups=[dict(part=g['part'],pairs=g['adjacent_pairs']) for g in groups])));return 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
