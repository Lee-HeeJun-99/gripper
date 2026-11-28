"""Reuse immutable exact finite overlay only after exact mesh and CAD identity."""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');base=ROOT/'validation/integrated/primaryP1_indicator_operators91b_h6n2';old=ROOT/'validation/integrated/primaryP1_groundcompliant89_h6n2';original=ROOT/'validation/integrated/primaryP1_groundcache89_h6n2/finite_cells.json';d=json.loads(original.read_text());assert ref(old/'summary.json')==d['source']
for k in range(2):
 a=np.load(base/f'body{k}_operators.npz');b=np.load(old/f'body{k}_operators.npz')
 for key in ['points_mm','tetra','boundary_triangles']:assert np.array_equal(a[key],b[key]),key
A=json.loads((ROOT/'cad/exports/primaryP1_indicator90a/definition.json').read_text());B=json.loads((ROOT/'cad/exports/primaryP1_standardclamp89b/definition.json').read_text())
for k in ['PRODUCT_MOUNT','BENCH_SUPPORT']:assert A['part_references'][k]==B['part_references'][k]
d.update(source=ref(base/'summary.json'),body_operators=[ref(base/f'body{k}_operators.npz') for k in range(2)],immutable_original=ref(original),mesh_and_shared_CAD_exact_identity=True);dump(out/'finite_cells.json',d);dump(out/'summary.json',dict(status='EXACT_MESH_AND_CAD_IDENTITY_OVERLAY_REUSE',candidate_reference=ref(ROOT/'cad/exports/primaryP1_indicator90a/definition.json'),cells=len(d['cells']),cache=ref(out/'finite_cells.json'),original=ref(original),checks=dict(exact_both_meshes=True,exact_mount_fixture_STEP=True),whole_system_release=False,newly_qualified_system_gate_ids=[]));print(len(d['cells']))
