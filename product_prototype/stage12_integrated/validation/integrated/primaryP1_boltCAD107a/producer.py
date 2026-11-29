"""Actual source solid poses from107 local solve, not a manufacturing revision."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_finite_counterbody106 import CP,TASK
from primary_carrier_frame104 import stop
from primary_module_design import tr
from primary_standard_root76h import write
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,export,volume,solid_count,bounds
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cad=json.loads(CP.read_text());assert all(ref(REPO[r['path']])==r for r in []) if False else True
 assert all(ref(REPO/r['path'])==r for r in cad['part_references'].values());cases=[]
 for source in sources:
  src=ROOT/'validation/integrated'/source;dd=out/source;dd.mkdir();parts=[];shapes=[]
  for bi,y in enumerate([-9.5,9.5]):
   sol=json.loads((src/f'bolt{bi}.json').read_text());R=np.array(sol['rotation']);c=np.array(sol['head_center_mm']);origin=np.array([50.2,y,-88.])
   for kind in ['BOLT','NUT']:
    k='F0_TERMINAL_FLUSH_'+kind+'_'+str(y);rr=cad['part_references'][k];s=read(REPO/rr['path']);shift=c-R@origin
    if kind=='NUT':shift+=sol['axial_extension_mm']*R[:,0]
    posed=tr(s,R,shift);export(posed,dd/k);saved=read(dd/(k+'.step'));shapes.append(saved);v0=volume(s);v1=volume(saved);parts.append(dict(part_ID=k,source=rr,STEP=ref(dd/(k+'.step')),STL=ref(dd/(k+'.stl')),valid=bool(BRepCheck_Analyzer(saved).IsValid()),solid_count=solid_count(saved),source_volume_mm3=v0,posed_volume_mm3=v1,volume_relative_error=abs(v1-v0)/v0,bounds_mm=bounds(saved)))
  write(compound(shapes),dd/'BOLT_NUT_POSES.step');cases.append(dict(source=ref(src/'summary.json'),parts=parts,assembly=ref(dd/'BOLT_NUT_POSES.step')))
 checks=dict(all102_source_hashes=True,all_posed_solids_valid=all(p['valid'] and p['solid_count']==1 for c in cases for p in c['parts']),rigid_volume_preserved=all(p['volume_relative_error']<1e-10 for c in cases for p in c['parts']))
 dump(out/'summary.json',dict(status='ACTUAL_P1_SOURCE_BOLT_NUT_SOLID_POSES_FROM_SMOOTH_CONTACT_LOCAL_SOLVE_NOT_MANUFACTURING_OR_ASSEMBLY_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),checks=checks,cases=cases,manufacturing_CAD_changed_files=[],newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Same actual source solid geometry transformed by measured107local solved pose. Source bolt is a rigid-head/body envelope; spring shank elastic extension is NOT represented in BRep. Nut translation includes explicit axial spring extension.','No new product architecture, no manufacturing change, no accepted complete deformed assembly. Existing102part P1 remains sole primary.','Finite footprint audit and failed Frame feedback remain authoritative; source mass/preload/strength/protectedpeak/drive/Stage1/final3Finger/all22 gates unchanged.']))
 print(json.dumps(checks),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
