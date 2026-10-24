"""Pure-Python guards for E4 original ARM pair replay (synthetic fixtures only)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIAG = ROOT / 'knowledge-system/evidence/diagnostics'
sys.path.insert(0, str(DIAG))
from probe_grais_start_e4 import ProbeError
from replay_grais_start_cache_e4 import (SITES, CALL_TARGET, RETURN_VALUES,
                                         check_pair_bytes, validate_original)


class TestGraisStartCacheE4(unittest.TestCase):
    def pair(self, site):
        return struct.pack('<II', site[4], site[5])

    def test_all_three_exact_sites(self):
        self.assertEqual(len(SITES), 3)
        self.assertEqual([s[0] for s in SITES],
                         ['GRais.AIHP', 'GRais.cess', 'GRais.fdis'])
        for site in SITES:
            info = check_pair_bytes(self.pair(site), site)
            self.assertEqual(int(info['store_rva'], 16), site[2])
            self.assertEqual(int(info['call_target_rva'], 16), CALL_TARGET)

    def test_refuse_bl_target_tamper(self):
        site = SITES[2]
        changed = struct.pack('<II', site[4] ^ 1, site[5])
        with self.assertRaisesRegex(ProbeError, 'original BL/STR bytes changed'):
            check_pair_bytes(changed, site)

    def test_refuse_field_offset_tamper(self):
        site = SITES[2]
        changed = struct.pack('<II', site[4], site[5] ^ 4)
        with self.assertRaises(ProbeError):
            check_pair_bytes(changed, site)

    def test_refuse_base_register_tamper(self):
        site = SITES[2]
        changed = struct.pack('<II', site[4], site[5] ^ (1 << 16))
        with self.assertRaises(ProbeError):
            check_pair_bytes(changed, site)

    def test_refuse_conditional_store(self):
        site = SITES[2]
        changed = struct.pack('<II', site[4], site[5] ^ (1 << 28))
        with self.assertRaises(ProbeError):
            check_pair_bytes(changed, site)

    def test_refuse_truncated_or_extra_pair(self):
        site = SITES[2]
        for pair in (self.pair(site)[:-1], self.pair(site) + b'\0'):
            with self.assertRaisesRegex(ProbeError, 'expected two'):
                check_pair_bytes(pair, site)

    def test_refuse_unknown_whole_elf(self):
        with self.assertRaisesRegex(ProbeError, 'unknown original native SHA'):
            validate_original(self.pair(SITES[2]))

    def test_no_unicorn_required_for_static_tests(self):
        # An exact-byte match on synthetic fixtures is NOT a replay result.
        for site in SITES:
            self.assertEqual(len(self.pair(site)), 8)
        self.assertEqual(len(RETURN_VALUES), 3)


if __name__ == '__main__':
    unittest.main()
