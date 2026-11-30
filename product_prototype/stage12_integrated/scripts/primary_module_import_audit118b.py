"""Reimport the new one-finger product and separate fixture STEP assemblies."""
import itertools, json, sys
from pathlib import Path

from baseline_registry import ROOT, REPO, ref, dump
from primary_islands92c import stop
sys.path.insert(0, str((REPO / 'product_prototype/stage1_manufacturing/scripts').resolve()))
from incremental_stage1 import read, bounds, volume, solid_count, common, overlap

TAG = 'primaryP1_module118b_assembly_audit'
CANDIDATE = ROOT / 'cad/exports/primaryP1_minmodule118b/definition.json'


def main(tag=TAG):
    stop()
    out = ROOT / 'validation/integrated' / tag
    out.mkdir(exist_ok=False)
    d = json.loads(CANDIDATE.read_text())
    for p in d['part_references'].values():
        assert ref(REPO / p['path']) == p
    product = read(REPO / d['assembly']['product']['path'])
    fixture = read(REPO / d['assembly']['fixture']['path'])
    specimen = read(REPO / d['assembly']['stage2_specimen']['path'])
    products = [x for x in d['product_parts_ids']]
    fixtures = [x for x in d['fixture_parts_ids']]
    src_product_volume = sum(volume(read(REPO / d['part_references'][k]['path'])) for k in products)
    src_fixture_volume = sum(volume(read(REPO / d['part_references'][k]['path'])) for k in fixtures)
    src_specimen_volume = src_product_volume + src_fixture_volume
    v_product, v_fixture, v_specimen = volume(product), volume(fixture), volume(specimen)
    rel = lambda a, b: abs(a-b) / max(abs(b), 1e-30)

    # Actual product-to-fixture exact B-rep collision audit with broad-phase
    # filtering. This is an assembly screen, not continuous motion or strength.
    part_shapes = {k: read(REPO / d['part_references'][k]['path']) for k in products + fixtures}
    part_bounds = {k: bounds(v) for k, v in part_shapes.items()}
    cross = []
    exact = 0
    for a, b in itertools.product(products, fixtures):
        if not overlap(part_bounds[a], part_bounds[b]):
            continue
        stop()
        exact += 1
        q = common(part_shapes[a], part_shapes[b])
        if q > 1e-8:
            cross.append(dict(product_part=a, fixture_part=b, common_mm3=float(q)))
    checks = dict(
        product_step_reimported=solid_count(product) == len(products) == 89,
        fixture_step_reimported=solid_count(fixture) == len(fixtures) == 18,
        complete_specimen_step_reimported=solid_count(specimen) == len(products)+len(fixtures) == 107,
        product_volume_matches_component_sources=rel(v_product, src_product_volume) < 1e-9,
        fixture_volume_matches_component_sources=rel(v_fixture, src_fixture_volume) < 1e-9,
        specimen_volume_matches_component_sources=rel(v_specimen, src_specimen_volume) < 1e-9,
        product_fixture_no_positive_volume_interference=not cross,
    )
    result = dict(
        status='ACTUAL_P1_MINMODULE_STEP_REIMPORT_AND_PRODUCT_FIXTURE_AUDIT',
        task_id='goal_primary_module', candidate_reference=ref(CANDIDATE),
        reopened_assemblies=[d['assembly']['product'], d['assembly']['fixture'], d['assembly']['stage2_specimen']],
        source_part_counts=dict(product=len(products), fixture=len(fixtures), complete=len(products)+len(fixtures)),
        source_component_volume_mm3=dict(product=src_product_volume, fixture=src_fixture_volume, complete=src_specimen_volume),
        reimported_volume_mm3=dict(product=v_product, fixture=v_fixture, complete=v_specimen),
        relative_volume_errors=dict(product=rel(v_product, src_product_volume), fixture=rel(v_fixture, src_fixture_volume), complete=rel(v_specimen, src_specimen_volume)),
        product_fixture_exact_pair_queries=exact,
        product_fixture_intersections=cross,
        checks=checks,
        newly_qualified_system_gate_ids=[], whole_system_release=False,
        scope='STEP source identity, reimported solid inventory, volume conservation and nominal product/fixture collision screen only; no tolerance, insertion CCD, material, strength or release claim',
    )
    dump(out / 'summary.json', result)
    print(json.dumps(result, separators=(',', ':')))
    return 0 if all(checks.values()) else 2


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
