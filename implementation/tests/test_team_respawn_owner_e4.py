"""Synthetic refusal tests for the catalog-only TD/AIHP E4 ownership audit."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[2] / 'knowledge-system' / 'evidence'
          / 'diagnostics' / 'audit_team_respawn_owner_e4.py')
spec = importlib.util.spec_from_file_location('team_respawn_owner_e4', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    names = set(module.FIELDS)
    c = {'source_native_sha256': module.NATIVE_SHA256,
         'source_metadata_sha256': module.METADATA_SHA256, 'classes': []}
    for cls in sorted(names):
        methods = {}
        for cl, rva, signature in module.METHODS:
            if cl == cls:
                methods[rva] = {'rva': rva, 'declaration': signature, 'named_direct_edges': []}
        for cl, rva, site, target in module.EDGES:
            if cl == cls:
                methods.setdefault(rva, {'rva': rva, 'declaration': 'void Update()', 'named_direct_edges': []})
                methods[rva]['named_direct_edges'].append([site, target, 'call'])
        c['classes'].append({'class': cls, 'fields_generated_metadata': list(module.FIELDS[cls]),
                             'methods': list(methods.values())})
    return c


class RespawnOwnerAudit(unittest.TestCase):
    def test_exact_fixture(self):
        r = module.audit(fixture())
        self.assertEqual(r['edge_count'], 6)
        self.assertFalse(r['stable_target_identity_across_respawn_verified'])
        self.assertFalse(r['fdis_invalidation_callback_mapped'])
        self.assertFalse(r['android_gameplay_verified'])

    def test_wrong_native(self):
        c = fixture(); c['source_native_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'identity'): module.audit(c)

    def test_wrong_metadata(self):
        c = fixture(); c['source_metadata_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'identity'): module.audit(c)

    def test_missing_respawn_edge(self):
        c = fixture(); iterator = next(x for x in c['classes'] if x['class'] == 'AIHP.<s1>d__19')
        iterator['methods'][0]['named_direct_edges'] = []
        with self.assertRaisesRegex(ValueError, 'direct edge'): module.audit(c)

    def test_missing_identity_field(self):
        c = fixture(); owner = next(x for x in c['classes'] if x['class'] == 'AIHP')
        owner['fields_generated_metadata'].remove('public int ids; // 0x1C')
        with self.assertRaisesRegex(ValueError, 'field'): module.audit(c)

    def test_duplicate_class(self):
        c = fixture(); c['classes'].append(c['classes'][0])
        with self.assertRaisesRegex(ValueError, 'duplicated'): module.audit(c)

    def test_duplicate_method(self):
        c = fixture(); owner = next(x for x in c['classes'] if x['class'] == 'TD')
        owner['methods'].append(owner['methods'][0])
        with self.assertRaisesRegex(ValueError, 'duplicate'): module.audit(c)

    def test_wrong_coroutine_signature(self):
        c = fixture(); owner = next(x for x in c['classes'] if x['class'] == 'AIHP')
        m = next(m for m in owner['methods'] if m['rva'] == '0x77e288')
        m['declaration'] = 'void unrelated()'
        with self.assertRaisesRegex(ValueError, 'expected method'): module.audit(c)

    def test_changed_td_respawn_argument_contract(self):
        c = fixture(); td = next(x for x in c['classes'] if x['class'] == 'TD')
        m = next(x for x in td['methods'] if x['rva'] == '0x4fb550')
        m['declaration'] = 'public void grup(int id, int sd) { }'
        with self.assertRaisesRegex(ValueError, 'expected method'): module.audit(c)

    def test_changed_td_binder_argument_contract(self):
        c = fixture(); td = next(x for x in c['classes'] if x['class'] == 'TD')
        m = next(x for x in td['methods'] if x['rva'] == '0x4fb298')
        m['declaration'] = 'private void blss(GameObject s, int id, bool se, int sid) { }'
        with self.assertRaisesRegex(ValueError, 'expected method'): module.audit(c)

    def test_changed_aihp_update_signature(self):
        c = fixture(); owner = next(x for x in c['classes'] if x['class'] == 'AIHP')
        m = next(x for x in owner['methods'] if x['rva'] == '0x77df24')
        m['declaration'] = 'private bool Update() { }'
        with self.assertRaisesRegex(ValueError, 'expected method'): module.audit(c)

    def test_signature_prefix_not_enough(self):
        c = fixture(); owner = next(x for x in c['classes'] if x['class'] == 'AIHP')
        m = next(x for x in owner['methods'] if x['rva'] == '0x77e288')
        m['declaration'] += ' // unexpected suffix'
        with self.assertRaisesRegex(ValueError, 'expected method'): module.audit(c)

    def test_malformed_catalog(self):
        with self.assertRaisesRegex(ValueError, 'catalog object'): module.audit([])


if __name__ == '__main__': unittest.main()
