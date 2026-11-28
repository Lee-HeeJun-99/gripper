"""Actual primary83 CAD segregation, not a new mechanism or a boundary fixation.

The integral BENCH_SUPPORT mixes product mounting and fixture functions. Keep
it as an explicit third shared item until actual redesign, never silently
delete it or claim that product-only extraction has a working Mount.
"""
import json,sys,shutil
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump,sha
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,volume,solid_count
from build_stage1 import compound
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone


def main(tag):
    out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
    cp=ROOT/'cad/exports/primaryP1_shoulder73a/summary.json';cad=json.loads(cp.read_text())
    groups={'product':{},'test_fixture':{},'shared_mount_requires_redesign':{}};rows=[]
    for n,r in cad['part_references'].items():
        assert not(ROOT/'runtime/STOP').exists() and sha(REPO/r['path'])==r['SHA256']
        group='shared_mount_requires_redesign' if n=='BENCH_SUPPORT' else 'test_fixture' if n.startswith('BENCH_') or n=='EXTERNAL_BENCH_PLATE' else 'product'
        s=read(REPO/r['path']);assert BRepCheck_Analyzer(s).IsValid() and solid_count(s)==1 and volume(s)>0
        g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g,1e-10);c=g.CentreOfMass();j=g.MatrixOfInertia()
        rows.append(dict(part_ID=n,assembly_role=group,STEP=r,volume_mm3=g.Mass(),centroid_mm=[c.X(),c.Y(),c.Z()],
                         geometric_central_inertia_mm5=[[j.Value(i+1,k+1) for k in range(3)] for i in range(3)],
                         physical_mass_kg=None,physical_inertia_kg_m2=None,
                         material_status='Source-backed density/grade required; geometry is not a material certificate'))
        groups[group][n]=s
    exports={}
    for group,parts in groups.items():
        w=STEPControl_Writer();w.Transfer(compound(parts.values()),STEPControl_AsIs)
        p=out/(group+'.step');assert w.Write(str(p))==IFSelect_RetDone
        s=read(p);assert solid_count(s)==len(parts)
        v=sum(r['volume_mm3'] for r in rows if r['assembly_role']==group)
        integrated=GProp_GProps();BRepGProp.VolumeProperties_s(s,integrated,1e-10)
        assert abs(integrated.Mass()-v)<=max(1e-5,abs(v)*1e-10)
        dump(out/(group+'_BOM.json'),dict(role=group,source_candidate=ref(cp),parts=[r for r in rows if r['assembly_role']==group]))
        exports[group]=dict(STEP=ref(p),BOM=ref(out/(group+'_BOM.json')),parts=len(parts),volume_mm3=v,
                            physical_mass_kg=None)
    assert sum(g['parts'] for g in exports.values())==83
    dump(out/'summary.json',dict(status='ACTUAL83_PRODUCT_FIXTURE_SHARED_MOUNT_SEPARATION_INVENTORY_NOT_RELEASE',
         candidate=ref(cp),producer=ref(out/'producer.py'),exports=exports,part_references=cad['part_references'],
         parts=83,disjoint_part_assignment=True,all_reimported_valid=True,
         assembly_isolation_does_not_prove_mount_or_load_path=True,
         shared_mount_problem='BENCH_SUPPORT combines motor/root datums, cradle, integral stand and host key. Actual split/replacement and interface strength/assembly verification still required.',
         current_keeper_hardware_not_automatically_removed=True,physical_mass_kg=None,
         source_minimum_material_strength_unknown=True,newly_qualified_system_gate_ids=[],whole_system_release=False))
    print(json.dumps(dict(status='ACTUAL83_INVENTORY_COMPLETE_NOT_RELEASE',counts={k:v['parts'] for k,v in exports.items()})))


if __name__=='__main__':main(sys.argv[1])
