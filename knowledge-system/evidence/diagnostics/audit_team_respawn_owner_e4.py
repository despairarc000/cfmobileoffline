#!/usr/bin/env python3
"""Fail-closed, read-only audit of *catalogued* TD/AIHP respawn call edges.

This consumes recovered static metadata, NOT original ARM bytes, runtime callbacks,
Unity object identities or Android gameplay evidence.
"""
import argparse
import json
from pathlib import Path

NATIVE_SHA256 = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
METADATA_SHA256 = 'cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36'

# (class, source-method RVA, original callsite RVA, destination RVA)
EDGES = (
    ('AIHP', '0x77df24', '0x77df94', '0x77e004'),  # Update -> zes
    ('AIHP', '0x77df24', '0x77dfd0', '0x77e108'),  # Update -> tus
    ('AIHP.<s1>d__19', '0x59e3b8', '0x59e6c8', '0x4fb550'),  # s1 -> TD.grup
    ('AIHP.<s1>d__19', '0x59e3b8', '0x59e764', '0x4fb774'),  # s1 -> TD.blup
    ('TD', '0x4fb550', '0x4fb754', '0x4fafe0'),  # grup -> grss
    ('TD', '0x4fb774', '0x4fb978', '0x4fb298'),  # blup -> blss
)
# Exact recovered signatures: changes in argument order/count or return type
# must invalidate the respawn-owner contract before any ABI/hook inference.
METHODS = (
    ('AIHP', '0x77df24', 'private void Update() { }'),
    ('AIHP', '0x77e004', 'private void zes() { }'),
    ('AIHP', '0x77e108', 'private void tus() { }'),
    ('AIHP', '0x77e288', 'private IEnumerator s1() { }'),
    ('AIHP.<s1>d__19', '0x59e3b8', 'private bool MoveNext() { }'),
    ('TD', '0x4fb550', 'public void grup(int id, int sd, int sid) { }'),
    ('TD', '0x4fb774', 'public void blup(int id, int sd, int sid) { }'),
    ('TD', '0x4fafe0', 'private void grss(GameObject s, int id, bool se, int sd, int sid) { }'),
    ('TD', '0x4fb298', 'private void blss(GameObject s, int id, bool se, int sd, int sid) { }'),
)

FIELDS = {
    'AIHP': ('public int id; // 0x18', 'public int ids; // 0x1C', 'private TD td; // 0x20'),
    'AIHP.<s1>d__19': ('public AIHP <>4__this; // 0x10', 'private int <ids>5__2; // 0x14'),
    'TD': ('public bool jm; // 0xA4',),
    'GRais': ('private AIHP AIHP; // 0x50', 'private fdis fdis; // 0x4C', 'public int id; // 0x88'),
}


def audit(catalog):
    if not isinstance(catalog, dict):
        raise ValueError('expected catalog object')
    if catalog.get('source_native_sha256') != NATIVE_SHA256 or catalog.get('source_metadata_sha256') != METADATA_SHA256:
        raise ValueError('source native/metadata identity mismatch')
    records = catalog.get('classes')
    if not isinstance(records, list):
        raise ValueError('missing class catalog')
    names = [c.get('class') for c in records if isinstance(c, dict)]
    if len(names) != len(records) or len(set(names)) != len(names):
        raise ValueError('malformed or duplicated class records')
    classes = {c['class']: c for c in records}
    methods = {}
    for cls, required in FIELDS.items():
        rec = classes.get(cls)
        if not isinstance(rec, dict):
            raise ValueError('missing class: ' + cls)
        fields = rec.get('fields_generated_metadata')
        if not isinstance(fields, list) or any(f not in fields for f in required):
            raise ValueError('missing expected generated field in ' + cls)
        items = rec.get('methods')
        if not isinstance(items, list):
            raise ValueError('missing methods for ' + cls)
        seen = set()
        for m in items:
            if not isinstance(m, dict) or not isinstance(m.get('rva'), str) or m['rva'] in seen:
                raise ValueError('duplicate or malformed method RVA in ' + cls)
            seen.add(m['rva'])
            methods[(cls, m['rva'])] = m
    for cls, rva, signature in METHODS:
        m = methods.get((cls, rva))
        if not m or m.get('declaration') != signature:
            raise ValueError('missing expected method: ' + cls + ' ' + rva)
    checked = []
    for cls, rva, site, target in EDGES:
        m = methods.get((cls, rva))
        if not m or [site, target, 'call'] not in m.get('named_direct_edges', []):
            raise ValueError('missing exact direct edge: ' + cls + ' ' + site + ' -> ' + target)
        checked.append({'class': cls, 'source_method_rva': rva, 'callsite_rva': site, 'target_rva': target})
    return {
        'source_native_sha256': NATIVE_SHA256,
        'source_metadata_sha256': METADATA_SHA256,
        'evidence_level': 'recovered-static-function-catalog-only',
        'direct_edges_checked': checked,
        'edge_count': len(checked),
        'field_classes_checked': sorted(FIELDS),
        'aihp_coroutine_to_td_respawn_routes_catalogued': True,
        'jm_branch_original_arm_verified_by_this_audit': False,
        'callback_invocation_timing_verified': False,
        'stable_target_identity_across_respawn_verified': False,
        'fdis_invalidation_callback_mapped': False,
        'android_gameplay_verified': False,
        'native_or_apk_modified': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog', type=Path)
    parser.add_argument('--output', type=Path, help='optional new report file; refuses overwrite')
    args = parser.parse_args()
    report = audit(json.loads(args.catalog.read_text(encoding='utf-8')))
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            f.write(rendered)
    else:
        print(rendered, end='')


if __name__ == '__main__':
    main()
