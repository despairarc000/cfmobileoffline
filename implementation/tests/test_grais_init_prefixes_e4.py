"""Synthetic ELF32 A32/T32 disassembly/refusal tests; not phone tests."""
import importlib.util
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_init_roots_e4 import AuditError, headers
from audit_grais_init_prefixes_e4 import audit, disassemble_prefix, trace_roots
from test_grais_init_roots_e4 import fixture

CAPSTONE = importlib.util.find_spec('capstone') is not None


def code_fixture():
    data = bytearray(fixture())
    # A32 BL from 0x1020 to 0x1030, followed by BX LR.
    struct.pack_into('<II', data, 0x220, 0xeb000002, 0xe12fff1e)
    # T32 BL from 0x1040 to 0x1044, followed by BX LR.
    data[0x240:0x246] = bytes.fromhex('00f000f87047')
    return bytes(data)


class TestInitPrefixes(unittest.TestCase):
    def test_unknown_native_sha_refused(self):
        with self.assertRaisesRegex(AuditError, 'unknown original native SHA'):
            audit(code_fixture())

    def test_invalid_mode_refused_before_decoder(self):
        loads, _ = headers(code_fixture())
        with self.assertRaisesRegex(AuditError, 'invalid instruction mode'):
            disassemble_prefix(code_fixture(), loads, 0x1020, 'MIPS')

    def test_unaligned_a32_refused(self):
        loads, _ = headers(code_fixture())
        with self.assertRaisesRegex(AuditError, 'misaligned'):
            disassemble_prefix(code_fixture(), loads, 0x1022, 'ARM')

    def test_unaligned_t32_refused(self):
        loads, _ = headers(code_fixture())
        with self.assertRaisesRegex(AuditError, 'misaligned'):
            disassemble_prefix(code_fixture(), loads, 0x1041, 'Thumb')

    def test_invalid_budgets_refused(self):
        loads, _ = headers(code_fixture())
        for n in (0, 65):
            with self.subTest(n=n), self.assertRaisesRegex(AuditError, 'invalid decode budget'):
                disassemble_prefix(code_fixture(), loads, 0x1020, 'ARM', max_insns=n)
        with self.assertRaisesRegex(AuditError, 'invalid decode budget'):
            disassemble_prefix(code_fixture(), loads, 0x1020, 'ARM', max_bytes=257)

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_a32_bl_and_return(self):
        data = code_fixture()
        loads, _ = headers(data)
        r = disassemble_prefix(data, loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 2)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(r['direct_and_indirect_calls'][0]['target_rva'], '0x1030')
        self.assertEqual(r['direct_and_indirect_calls'][0]['target_mode_hint'], 'ARM')

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_a32_conditional_bl_is_not_labeled_unconditional(self):
        data = bytearray(code_fixture())
        # BLNE +0 then BL +0 then BX LR. Both are syntactic callsites,
        # but only the second call is unconditional on the fall-through.
        struct.pack_into('<III', data, 0x220, 0x1b000000, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 3)
        self.assertEqual(len(r['direct_and_indirect_calls']), 2)
        self.assertEqual(
            [c['conditional_a32_execution'] for c in r['direct_and_indirect_calls']],
            [True, False],
        )
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(
            [c['linear_fallthrough_guarded'] for c in r['direct_and_indirect_calls']],
            [False, False],
        )

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_conditional_branch_guards_later_a32_callsite(self):
        data = bytearray(code_fixture())
        # BNE +0; BL +0; BX LR. BL is unconditional as an instruction,
        # but the straight-line path to it requires the branch not taken.
        struct.pack_into('<III', data, 0x220, 0x1a000000, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 3)
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)
        call = r['direct_and_indirect_calls'][0]
        self.assertFalse(call['conditional_a32_execution'])
        self.assertTrue(call['linear_fallthrough_guarded'])
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_t32_bl_and_return(self):
        data = code_fixture()
        loads, _ = headers(data)
        r = disassemble_prefix(data, loads, 0x1040, 'Thumb')
        self.assertEqual(r['instruction_count'], 2)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(r['direct_and_indirect_calls'][0]['target_rva'], '0x1044')
        self.assertEqual(r['direct_and_indirect_calls'][0]['target_mode_hint'], 'Thumb')

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_indirect_call_never_fabricates_target(self):
        data = bytearray(code_fixture())
        struct.pack_into('<I', data, 0x220, 0xe12fff33)  # BLX r3
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)
        self.assertFalse(r['direct_and_indirect_calls'][0]['direct'])
        self.assertIsNone(r['direct_and_indirect_calls'][0]['target_rva'])

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_budget_does_not_follow_call(self):
        data = code_fixture()
        loads, _ = headers(data)
        r = disassemble_prefix(data, loads, 0x1020, 'ARM', max_insns=1)
        self.assertEqual(r['instruction_count'], 1)
        self.assertEqual(r['stop_reason'], 'instruction_budget')
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_unmapped_executable_entry_refused(self):
        data = code_fixture()
        loads, _ = headers(data)
        with self.assertRaisesRegex(AuditError, 'not uniquely executable'):
            disassemble_prefix(data, loads, 0x3000, 'ARM')

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_synthetic_init_roots_preserve_mode_hints(self):
        r = trace_roots(code_fixture())
        self.assertEqual(r['root_count'], 3)  # DT_INIT plus two init-array entries
        self.assertEqual([x['mode'] for x in r['roots']], ['ARM', 'ARM', 'Thumb'])
        self.assertFalse(r['complete_cfg_verified'])
        self.assertFalse(r['registration_argument_flow_confirmed'])
        self.assertFalse(r['native_or_apk_modified'])


    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_ldr_pc_stops_before_unreachable_call(self):
        data = bytearray(code_fixture())
        # LDR PC, [PC] is an indirect transfer; the following BL is not
        # contiguous fall-through and must not be reported as such.
        struct.pack_into('<III', data, 0x220, 0xe59ff000, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 1)
        self.assertEqual(r['stop_reason'], 'pc_write_or_indirect_transfer')
        self.assertFalse(r['direct_and_indirect_calls'])

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_add_pc_stops_before_unreachable_call(self):
        data = bytearray(code_fixture())
        struct.pack_into('<III', data, 0x220, 0xe28ff004, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 1)
        self.assertEqual(r['stop_reason'], 'pc_write_or_indirect_transfer')
        self.assertFalse(r['direct_and_indirect_calls'])

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_pc_read_does_not_terminate_prefix(self):
        data = bytearray(code_fixture())
        # STR R0, [PC] reads PC as an address base but does not write PC.
        struct.pack_into('<II', data, 0x220, 0xe58f0000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 2)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_conditional_branch_keeps_linear_fallthrough(self):
        data = bytearray(code_fixture())
        # BNE is not unconditional: record its target and the next instruction.
        struct.pack_into('<II', data, 0x220, 0x1a000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 2)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(len(r['branches_not_followed']), 1)


    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_conditional_a32_ldr_pc_preserves_not_taken_fallthrough(self):
        data = bytearray(code_fixture())
        # LDRNE PC, [PC] transfers control only when NE is true.
        # The following BL is reachable when NE is false.
        struct.pack_into('<III', data, 0x220, 0x159ff000, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 3)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)
        self.assertTrue(r['direct_and_indirect_calls'][0]['linear_fallthrough_guarded'])
        self.assertTrue(any(b['site_rva'] == '0x1020'
                            for b in r['branches_not_followed']))

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_conditional_a32_mov_pc_preserves_not_taken_fallthrough(self):
        data = bytearray(code_fixture())
        # MOVNE PC, LR is conditional even if classified as a return.
        struct.pack_into('<III', data, 0x220, 0x11a0f00e, 0xeb000000, 0xe12fff1e)
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1020, 'ARM')
        self.assertEqual(r['instruction_count'], 3)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)
        self.assertTrue(any(b['site_rva'] == '0x1020'
                            for b in r['branches_not_followed']))

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_thumb_it_stops_before_predicated_call(self):
        data = bytearray(code_fixture())
        # Thumb IT EQ (08 bf) predicates the following BL. Its execution
        # cannot be inferred by a linear decoder without IT-state tracking.
        data[0x240:0x248] = bytes.fromhex('08bf00f000f87047')
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1040, 'Thumb')
        self.assertEqual(r['instruction_count'], 1)
        self.assertEqual(r['stop_reason'], 'thumb_it_state_not_tracked')
        self.assertFalse(r['direct_and_indirect_calls'])

    @unittest.skipUnless(CAPSTONE, 'Capstone unavailable locally; CI installs pinned dependency')
    def test_thumb_nop_is_not_it(self):
        data = bytearray(code_fixture())
        data[0x240:0x248] = bytes.fromhex('00bf00f000f87047')
        loads, _ = headers(data)
        r = disassemble_prefix(bytes(data), loads, 0x1040, 'Thumb')
        self.assertEqual(r['instruction_count'], 3)
        self.assertEqual(r['stop_reason'], 'return_or_indirect_transfer')
        self.assertEqual(len(r['direct_and_indirect_calls']), 1)


if __name__ == '__main__':
    unittest.main()
