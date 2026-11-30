"""Recompute conditional P1 load cuts on the new keyed-root CAD revision.

The stored finite cable/contact state is an input, not a new equilibrium claim.
All changed-part mass geometry is recalculated from the new RootFront B-rep.
"""
import json, shutil, sys
from pathlib import Path

import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from baseline_registry import ROOT, REPO, ref, dump, sha
from primary_islands92c import stop
sys.path.insert(0, str((REPO / 'product_prototype/stage1_manufacturing/scripts').resolve()))
from incremental_stage1 import read

TASK = 'goal_primary_module'
TAG = 'primaryP1_module118b_loadchain_input2'
PARENT = ROOT / 'cad/exports/primaryP1_minmodule118b/definition.json'
BASE_MASS = ROOT / 'validation/integrated/primaryP1_guidemass113a/mass_ledger.json'


def shape_properties(path):
    s = read(path)
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, g)
    c = g.CentreOfMass()
    return s, float(g.Mass()), [float(c.X()), float(c.Y()), float(c.Z())]


def main(tag=TAG, rodsource='primaryP1_guideinterval115g',
         finite_source='primaryP1_guideinterval115g',
         loaded_source='primaryP1_guideintervalloaded115g'):
    stop()
    out = ROOT / 'validation/integrated' / tag
    out.mkdir(exist_ok=False)
    shutil.copyfile(__file__, out / 'producer.py')
    d = json.loads(PARENT.read_text())
    assert all(ref(REPO / v['path']) == v for v in d['part_references'].values())
    source_mass = json.loads(BASE_MASS.read_text())
    ledger_doc = json.loads(json.dumps(source_mass))
    row = next(x for x in ledger_doc['parts'] if x['part_ID'] == 'F0_ROOT_FRONT')
    front_path = REPO / d['part_references']['F0_ROOT_FRONT']['path']
    front, vol, centroid = shape_properties(front_path)
    old_density = float(row['conditional_density_kg_m3'])
    row['STEP'] = d['part_references']['F0_ROOT_FRONT']
    row['volume_mm3'] = vol
    row['centroid_mm'] = centroid
    row['conditional_mass_kg'] = old_density * vol * 1e-9
    row['physical_mass_kg'] = None
    row['physical_centroid_mm'] = None
    row['physical_inertia_kg_m2'] = None
    row['mass_basis'] = 'New RootFront B-rep volume and centroid; 7900 kg/m3 retained only as inherited conditional metal sensitivity; actual grade and physical mass unknown'
    dump(out / 'mass_ledger.json', ledger_doc)
    ledger = ledger_doc['parts']

    # Derive the established load-cut calculation against the new definition
    # and recalculated mass ledger. Preserve the parent solver state as an
    # explicit conditional source and do not claim it converged for this CAD.
    src = ROOT / 'validation/integrated' / rodsource
    r = json.loads((src / 'cases.json').read_text())[0]
    c = json.loads((src / 'carrier.json').read_text())
    fsrc = ROOT / 'validation/integrated' / finite_source
    fp = fsrc / ('field.json' if (fsrc / 'field.json').exists() else 'finite_cable_field.json')
    f = json.loads(fp.read_text())
    dp = ROOT / 'validation/integrated' / loaded_source / 'loaded_definition.json'
    der = json.loads(dp.read_text())['part_derivation']
    qp = ROOT / 'validation/integrated/primaryP1_materialgravity110a/quadratures.json'
    quad = json.loads(qp.read_text())['levels'][r['gravity_bins']]
    assert all(a['STEP'] == d['part_references'][a['part_ID']] for a in ledger)
    assert len(ledger) == len(d['part_references']) == 107

    # Reuse the already reviewed whole-cable / root / motor cut equations.
    # This source is deliberately retained as conditional, not relabelled PASS.
    source_script = (REPO / 'product_prototype/stage12_integrated/scripts/primary_guide_loadchain114c.py').read_text()
    source_path = REPO / 'product_prototype/stage12_integrated/scripts/primary_guide_loadchain114c.py'
    dump(out / 'source_receipt.json', dict(
        source_script=ref(source_path), source_cable=ref(fp), source_rod=ref(src / 'cases.json'),
        source_carrier=ref(src / 'carrier.json'), source_loaded_definition=ref(dp),
        new_candidate=ref(PARENT), new_mass_ledger=ref(out / 'mass_ledger.json'),
        stored_contact_solver_status=r.get('solver_status', r.get('status', 'see source case record')),
        contact_equilibrium_transferred=False,
    ))

    # Run the original equations in a bounded child after this data preparation.
    # Use its exact producer as a local helper, with only candidate and mass
    # paths redirected; no system thresholds or source calculations change.
    helper = out / 'run_loadchain.py'
    text = source_script
    text = text.replace("TASK='goal_primary_guide113e_fixed_command_radial_takeup_two_Rail_contacts_and_finite_cable114'", "TASK='goal_primary_module'")
    text = text.replace("cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text())", "cp=ROOT/'cad/exports/primaryP1_minmodule118b/definition.json';D=json.loads(cp.read_text())")
    text = text.replace("lp=ROOT/'validation/integrated/primaryP1_guidemass113a/mass_ledger.json';ledger=json.loads(lp.read_text())['parts']", "lp=ROOT/'validation/integrated/primaryP1_module118b_loadchain_input2/mass_ledger.json';ledger=json.loads(lp.read_text())['parts']")
    helper.write_text(text)
    print(json.dumps(dict(status='LOADCHAIN_INPUTS_PREPARED', candidate=ref(PARENT),
                          new_rootfront_volume_mm3=vol, conditional_density_kg_m3=old_density,
                          rootfront_conditional_mass_kg=row['conditional_mass_kg'],
                          loadchain_helper=str(helper.relative_to(REPO)),
                          inherited_contact_field=str(fp.relative_to(REPO)),
                          inherited_contact_equilibrium_recomputed=False)))
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
