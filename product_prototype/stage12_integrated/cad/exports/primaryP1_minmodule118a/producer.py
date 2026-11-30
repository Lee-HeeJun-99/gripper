"""Build one independent P1 stage-2 specimen with a keyed Root crosshead.

The assembly is rebuilt from the actual component STEP sources in the current
P1 definition.  It never imports the failed AO assembly STEP.  The new finite
crosshead is a machined plate with the existing paired M3 connectors and a
female shoulder pocket cut from the actual P1 RootBack B-rep.  This is nominal
CAD fit, not tolerance or strength qualification.
"""
import json, math, shutil, sys
from pathlib import Path

import numpy as np
from baseline_registry import ROOT, REPO, ref, dump, sha
from primary_islands92c import stop
sys.path.insert(0, str((REPO / 'product_prototype/stage1_manufacturing/scripts').resolve()))
from incremental_stage1 import (read, box, cyl, cut, export, bounds, overlap,
                                common, volume, solid_count, translate, compound)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

TASK = 'goal_primary_module'
PARENT = ROOT / 'cad/exports/primaryP1_guide113e/definition.json'
TAG = 'primaryP1_minmodule118a'


def write_compound(shapes, path):
    writer = STEPControl_Writer()
    assert writer.Transfer(compound(shapes), STEPControl_AsIs) == IFSelect_RetDone
    assert writer.Write(str(path)) == IFSelect_RetDone


def main(tag=TAG):
    stop()
    out = ROOT / 'cad/exports' / tag
    out.mkdir(exist_ok=False)
    shutil.copyfile(__file__, out / 'producer.py')

    d = json.loads(PARENT.read_text())
    parent_ref = ref(PARENT)
    assert all(ref(REPO / v['path']) == v for v in d['part_references'].values())
    refs = dict(d['part_references'])
    parts = {k: read(REPO / v['path']) for k, v in refs.items()}
    old_front_ref = refs['F0_ROOT_FRONT']
    old_back_ref = refs['F0_ROOT_BACK']

    # 3 mm crosshead plate, nominally fitted to the actual RootBack shoulder.
    # Two M3 through holes retain the current finite standard fastener pair.
    # Cutting the measured RootBack B-rep creates a positive nested shoulder;
    # actual clearance/preload and the insertion order still require review.
    front = box(47.0, -20.0, -7.0, 3.0, 40.0, 17.0)
    front = cut(front, parts['F0_ROOT_BACK'])
    for y in (-16.0, 16.0):
        front = cut(front, cyl(1.65, (46.0, y, 5.0), 5.0, (1.0, 0.0, 0.0)))
    assert BRepCheck_Analyzer(front).IsValid() and solid_count(front) == 1
    stop()
    export(front, out / 'F0_ROOT_FRONT.step')
    parts['F0_ROOT_FRONT'] = front
    refs['F0_ROOT_FRONT'] = ref(out / 'F0_ROOT_FRONT.step')

    # Independent product/fixture assembly from the component STEP set.
    product_ids = list(d['product_parts_ids'])
    fixture_ids = list(d['fixture_parts_ids'])
    assert len(product_ids) == 89 and len(fixture_ids) == 18
    assert set(product_ids).isdisjoint(fixture_ids)
    write_compound([parts[k] for k in product_ids], out / 'ACTUAL_PRODUCT.step')
    write_compound([parts[k] for k in fixture_ids], out / 'TEST_FIXTURE.step')
    write_compound([parts[k] for k in product_ids + fixture_ids], out / 'STAGE2_SPECIMEN.step')

    # Only changed-part exact queries are needed: every other pair is inherited
    # unchanged from the parent; all 106 potential pairs are considered here.
    bb = {k: bounds(v) for k, v in parts.items()}
    exact = []
    checked = 0
    for other, shape in parts.items():
        if other == 'F0_ROOT_FRONT' or not overlap(bb['F0_ROOT_FRONT'], bb[other]):
            continue
        stop()
        checked += 1
        v = common(front, shape)
        if v > 1e-8:
            exact.append(dict(a='F0_ROOT_FRONT', b=other, common_mm3=float(v)))

    # Record a bounded, sampled crosshead installation check.  The sequence is
    # deliberately explicit: front crosshead first, then RootBack and fasteners.
    # This tests nominal geometry and five offsets, not continuous swept volume.
    assembly_samples = []
    excluded_during_front_install = {
        'F0_ROOT_BACK', 'F0_ROOT_BOLT_-16', 'F0_ROOT_BOLT_16',
        'F0_ROOT_NUT_-16', 'F0_ROOT_NUT_16', 'F0_ROOT_FRONT',
    }
    for dy in (40.0, 20.0, 10.0, 2.0, 0.0):
        moved = translate(front, 0.0, dy, 0.0)
        conflicts = []
        for other, shape in parts.items():
            if other in excluded_during_front_install or not overlap(bounds(moved), bb[other]):
                continue
            stop()
            v = common(moved, shape)
            if v > 1e-8:
                conflicts.append(dict(part=other, common_mm3=float(v)))
        assembly_samples.append(dict(step='RootFront side approach before RootBack/bolt/nut installation',
                                     offset_y_mm=dy, conflicts=conflicts))

    # Rebuild paths and hashes without touching any prior candidate or source.
    new_d = dict(d)
    new_d.update(
        revision=tag,
        parent_candidate=parent_ref,
        part_references=refs,
        part_bounds_mm={k: bounds(v) for k, v in parts.items()},
        assembly={
            'product': ref(out / 'ACTUAL_PRODUCT.step'),
            'fixture': ref(out / 'TEST_FIXTURE.step'),
            'stage2_specimen': ref(out / 'STAGE2_SPECIMEN.step'),
        },
        changed_parts=['F0_ROOT_FRONT'],
        manufacturer_model='P1 Root crosshead is a new nominal machined solid; paired ISO-root fastener STEP envelopes retained; tolerances, grade, preload and strength unqualified.',
        source_receipt={
            'current_parent': parent_ref,
            'replaced_ao_component': old_front_ref,
            'mating_rootback': old_back_ref,
            'failed_ao_assembly_imported': False,
        },
        task_id=TASK,
        status='PRIMARY_MINMODULE_CAD_DESIGN_CHANGE_NOT_RELEASE',
        whole_system_release=False,
    )
    bom0 = json.loads((PARENT.parent / 'BOM.json').read_text())
    for p in bom0.get('parts', []):
        if p.get('part_ID') == 'F0_ROOT_FRONT':
            p['STEP'] = refs['F0_ROOT_FRONT']
            p['manufacturing_status'] = 'NEW_NOMINAL_KEYED_CROSSHEAD; tolerances/material/capacity unqualified'
    dump(out / 'BOM.json', bom0)
    dump(out / 'product_BOM.json', dict(parts=[p for p in bom0['parts'] if p['role'] == 'product'],
                                        product_step=ref(out / 'ACTUAL_PRODUCT.step'), separate_from_fixture=True))
    dump(out / 'test_fixture_BOM.json', dict(parts=[p for p in bom0['parts'] if p['role'] != 'product'],
                                             fixture_step=ref(out / 'TEST_FIXTURE.step'), separate_from_product=True))
    new_d['BOM'] = ref(out / 'BOM.json')
    new_d['changed_CAD_files'] = [ref(out / n) for n in (
        'F0_ROOT_FRONT.step', 'ACTUAL_PRODUCT.step', 'TEST_FIXTURE.step', 'STAGE2_SPECIMEN.step')]
    new_d['checks'] = dict(
        new_rootfront_valid=BRepCheck_Analyzer(front).IsValid(),
        new_rootfront_one_solid=solid_count(front) == 1,
        product_fixture_parts_separate=(len(product_ids), len(fixture_ids)) == (89, 18),
        changed_root_pair_interference_free=(not exact),
        all_source_references_verified=True,
        nominal_complete_product_equilibrium=False,
        stage2_release=False,
    )
    dump(out / 'definition.json', new_d)
    cad_refs = [ref(p) for p in sorted(out.iterdir()) if p.suffix.lower() in ('.step', '.stl')]
    summary = dict(
        status='ACTUAL_P1_MINMODULE_KEYED_ROOT_CROSSHEAD_PRODUCT_AND_FIXTURE_REBUILT_NOT_RELEASE',
        task_id=TASK,
        candidate_reference=ref(out / 'definition.json'),
        parent_candidate=parent_ref,
        actual_new_CAD=cad_refs,
        parts=107, product_parts=89, test_fixture_parts=18,
        changed_part='F0_ROOT_FRONT',
        mechanism='new 3 mm finite Root crosshead with two M3 through connectors and a fitted female shoulder pocket around the independent P1 RootBack; component STEP product rebuilt without importing failed AO assembly; fixture BOM/STEP retained separately',
        old_AO_rootfront_source=old_front_ref,
        rootback_source=old_back_ref,
        new_rootfront_volume_mm3=float(volume(front)),
        parent_rootfront_volume_mm3=float(volume(read(REPO / old_front_ref['path']))),
        nominal_rootback_clearance_common_mm3=float(common(front, parts['F0_ROOT_BACK'])),
        rootback_mating_stock_removed_mm3=float(common(box(47.0, -20.0, -7.0, 3.0, 40.0, 17.0), parts['F0_ROOT_BACK'])),
        exact_changed_pair_queries=checked,
        exact_changed_pair_intersections=exact,
        sampled_rootfront_installation=assembly_samples,
        retained_functions=['replaceable keyed Root/cartridge', 'distal PET axial slide',
                            '3-Finger mounting extension', 'future layer-jamming interface'],
        nominal_full_assembly_clearance_pass=(not exact),
        assembly_order_samples_clear=all(not x['conflicts'] for x in assembly_samples),
        physical_mass_kg=None,
        actual_material_allowable=None,
        newly_qualified_system_gate_ids=[],
        whole_system_release=False,
        limitations=[
            'The rebuilt STEP is a real one-finger P1 product specimen from component STEP sources, not the failed AO assembly. Existing source components are reused only as individual parts; RootFront is newly modeled.',
            'RootBack shoulder uses a nominal zero-gap B-rep match. Manufacturing fit/tolerance, M3 material/engagement/preload, contact pressure, stiffness and strength are not qualified.',
            'The five side-approach offsets are sampled geometry checks, not continuous collision detection or tool-access certification.',
            'Loaded product demands must be recalculated against this CAD. No root/palm/fixture support distribution, physical mass/inertia, motor capability, protected peak or full system gate is certified.',
        ],
    )
    dump(out / 'summary.json', summary)
    print(json.dumps({k: summary[k] for k in ('status', 'checks', 'new_rootfront_volume_mm3',
          'nominal_rootback_clearance_common_mm3', 'exact_changed_pair_queries',
          'exact_changed_pair_intersections', 'sampled_rootfront_installation')}, separators=(',', ':')))
    return 0 if all(new_d['checks'].values()) else 2


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
