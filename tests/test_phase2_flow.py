"""Synthetic tests for SHA-gated read-only Phase 2 ARM32 branch inference."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "termux"))
import phase1_probe
import phase2_flow


def tiny_elf(instruction_at: dict[int, int] | None = None) -> bytes:
    image = bytearray(0x1300)
    image[:4] = b"\x7fELF"
    image[4:7] = bytes((1, 1, 1))
    struct.pack_into("<HHIIIIIHHHHHH", image, 16,
                     3, 40, 1, 0, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    struct.pack_into("<IIIIIIII", image, 52,
                     1, 0x100, 0x1000, 0, 0x1100, 0x1100, 5, 0x1000)
    default = {
        0x1010: 0xE3A00000,  # mov r0,#0
        0x1014: 0xEB00001D,  # bl 0x1090
        0x1018: 0xE8BD8010,  # pop {r4,pc}
        0x1100: 0xE8BD8010,
    }
    default.update(instruction_at or {})
    for site, word in default.items():
        struct.pack_into("<I", image, 0x100 + site - 0x1000, word)
    return bytes(image)


class Phase2FlowTests(unittest.TestCase):
    def test_arm_bl_pc_plus_8(self):
        call = phase2_flow.decode_arm_branch(0xEB00001D, 0x1014)
        self.assertEqual(call, {"kind": "BL", "condition": "al", "target": 0x1090})

    def test_arm_backwards_signed_branch(self):
        # b 0x1010 from 0x1018 -> immediate = -4
        call = phase2_flow.decode_arm_branch(0xEAFFFFFC, 0x1018)
        self.assertEqual(call["target"], 0x1010)

    def test_conditional_arm_branch(self):
        branch = phase2_flow.decode_arm_branch(0x0A000002, 0x1010)
        self.assertEqual(branch["condition"], "eq")
        self.assertEqual(branch["kind"], "B")
        self.assertEqual(branch["target"], 0x1020)

    def test_thumb_blx_unconditional_ignored(self):
        self.assertIsNone(phase2_flow.decode_arm_branch(0xFA000000, 0x1010))
        self.assertIsNone(phase2_flow.decode_arm_branch(0xE3A00000, 0x1010))

    def test_common_returns_stop_unconditional_flow(self):
        self.assertTrue(phase2_flow.is_return(0xE8BD8FF0))
        self.assertTrue(phase2_flow.is_return(0xE12FFF1E))
        self.assertFalse(phase2_flow.is_return(0xE92D4FF0))

    def test_branch_over_decoy_call_not_reachable(self):
        image = tiny_elf({0x1010: 0xEA000001})
        words = phase2_flow.load_words(
            image, phase1_probe.parse_elf32_arm(image), 0x1010, 0x1050)
        nodes = phase2_flow.reachable_arm_words(words, 0x1010)
        self.assertIn(0x1010, nodes)
        self.assertIn(0x101C, nodes)
        self.assertNotIn(0x1014, nodes)
        result = phase2_flow.summarize_method(words, 0x1010)
        self.assertEqual(result["direct_bl_sites_reachable"], 0)

    def test_conditional_forward_guard_near_call(self):
        image = tiny_elf({0x1010: 0x0A000002})  # beq 0x1020, skips BL 0x1014
        words = phase2_flow.load_words(
            image, phase1_probe.parse_elf32_arm(image), 0x1010, 0x1050)
        reachable = phase2_flow.reachable_arm_words(words, 0x1010)
        result = phase2_flow.call_context(
            words, reachable, 0x1014, 0x1090, "mock.Update -> mock.Target")
        self.assertTrue(result["reachable_in_simplified_A32_graph"])
        self.assertEqual(result["nearby_forward_conditionals"][0]["condition"], "eq")
        self.assertEqual(
            result["nearby_forward_conditionals"][0]["skip_destination"], "0x00001020")

    def test_wrong_known_call_target_fails_closed(self):
        image = tiny_elf()
        words = phase2_flow.load_words(
            image, phase1_probe.parse_elf32_arm(image), 0x1010, 0x1050)
        with self.assertRaises(phase1_probe.ProbeError):
            phase2_flow.call_context(
                words, set(words), 0x1014, 0x1234, "expected_target")

    def test_native_sha_refusal_without_known_addresses(self):
        image = tiny_elf()
        report = phase2_flow.analyze_native(image, hashlib.sha256(image).hexdigest())
        self.assertEqual(report["status"], "refused_unknown_native_build")
        self.assertNotIn("known_calls", report)

    def test_synthetic_known_build_call_context_and_no_source_bytes(self):
        image = tiny_elf()
        sha = hashlib.sha256(image).hexdigest()
        bounds = {"mock.Update": (0x1010, 0x1050), "grAI.raw": (0x1100, 0x1180)}
        calls = {("mock.Update", 0x1014): ("mock.Target", 0x1090)}
        with mock.patch.object(phase1_probe, "ORIGINAL_SHA", sha), \
             mock.patch.object(phase2_flow, "BOUNDS", bounds), \
             mock.patch.object(phase2_flow, "FIELD_SCAN_BOUNDS", {"mock.Update": (0x1010, 0x1050)}), \
             mock.patch.object(phase2_flow, "KNOWN_CALLS", calls):
            report = phase2_flow.analyze_native(image, sha)
        self.assertEqual(report["status"], "read_only_static_A32_control_flow_v1")
        self.assertTrue(report["known_calls"][0]["reachable_in_simplified_A32_graph"])
        self.assertFalse(report["raw_angle_gate"]["verified"])
        self.assertFalse(report["apk_modified"])
        self.assertFalse(report["live_game_traced"])
        self.assertNotIn("native_bytes", str(phase2_flow.bridge_summary(report)))

    def test_angle_guard_requires_all_instruction_matches_and_degrees(self):
        words = dict(phase2_flow.EXPECTED_RAW_ANGLE_WORDS)
        words[0xCCA5A8] = 0x42652EE1
        words[0xCCA5AC] = 0x42B40000
        result = phase2_flow.angle_gate_evidence(words)
        self.assertTrue(result["verified"])
        self.assertEqual(result["candidate_angle_threshold_degrees"], 90.0)
        self.assertAlmostEqual(result["degree_conversion_constant"], 57.29578, places=4)
        words[0xCCA58C] = 0xE3A00000  # unguarded mov, not movhi
        self.assertFalse(phase2_flow.angle_gate_evidence(words)["verified"])

    def test_angle_guard_rejects_other_literal(self):
        words = dict(phase2_flow.EXPECTED_RAW_ANGLE_WORDS)
        words[0xCCA5A8] = 0x42652EE1
        words[0xCCA5AC] = 0x42F00000
        self.assertEqual(
            phase2_flow.angle_gate_evidence(words)["reason"], "literal_value_mismatch")

    def test_boundary_guard_bars_overlarge_scan(self):
        image = tiny_elf()
        segments = phase1_probe.parse_elf32_arm(image)
        with self.assertRaises(phase1_probe.ProbeError):
            phase2_flow.load_words(image, segments, 0x1010, 0x3000)
        with self.assertRaises(phase1_probe.ProbeError):
            phase2_flow.load_words(image, segments, 0x1011, 0x1019)

    def test_immediate_cmp_flags_are_decoded_without_native_bytes(self):
        result = phase2_flow.decode_flags_producer(0xE3500001, 0x1004)
        self.assertEqual(result["op"], "cmp")
        self.assertEqual(result["lhs"], "r0")
        self.assertEqual(result["rhs"], "#1")
        self.assertEqual(result["condition"], "al")
        self.assertNotIn("opcode", result)

    def test_vfp_flags_transfer_is_conservatively_identified(self):
        flags = phase2_flow.decode_flags_producer(0xEEF1FA10, 0x1010)
        self.assertEqual(flags["op"], "vmrs")
        self.assertIn("unknown", flags["meaning"])

    def test_decode_immediate_loads_not_other_instructions(self):
        result = phase2_flow.decode_immediate_load(0xE5D43025, 0x1000)
        self.assertEqual(result["op"], "ldrb")
        self.assertEqual(result["base"], "r4")
        self.assertEqual(result["dst"], "r3")
        self.assertEqual(result["byte_offset"], 37)
        self.assertIsNone(phase2_flow.decode_immediate_load(0xE3500000, 0x1004))

    def test_guard_reports_lexical_flags_without_claiming_ownership(self):
        words = {
            0x100C: 0xE5940014,  # ldr r0, [r4,#20]
            0x1010: 0xE3500000,  # cmp r0, #0
            0x1014: 0x0A000001,  # beq 0x1020
        }
        hint = phase2_flow.guard_operand_hints(words, 0x1014, "eq", 0x1020)
        self.assertEqual(hint["nearest_linear_flag_source"]["op"], "cmp")
        self.assertEqual(hint["nearby_immediate_loads"][0]["byte_offset"], 20)
        self.assertIn("NOT proven", hint["scope"])
        self.assertNotIn("apk_bytes", str(hint))

    def test_known_branch_mismatch_refuses_unsafe_inference(self):
        words = {0x1014: 0x0A000001}
        with self.assertRaises(phase1_probe.ProbeError):
            phase2_flow.guard_operand_hints(words, 0x1014, "le", 0x1020)

    def test_phase2_issue_summary_has_short_flag_hints(self):
        report = {
            "status": "read_only_static_A32_control_flow_v1",
            "native_sha256": "sha-example",
            "known_calls": [],
            "guard_operand_hints": [{"site": "0x00001014", "nearest_linear_flag_source": None}],
            "instance_register_hint": {"candidate_r10_is_this": False},
            "field_access_map": {"checked_methods": 1, "candidate_hits": 0, "methods_with_hits": []},
            "write_value_hints": {"candidate_write_count": 0, "writes": []},
            "raw_angle_gate": {"verified": True},
            "limitations": "syntactic only",
        }
        summary = phase2_flow.bridge_summary(report)
        self.assertEqual(summary["analyzer_revision"], "write-context-v5")
        self.assertEqual(summary["write_value_hints"]["candidate_write_count"], 0)
        self.assertNotIn("field_access_map", summary)
        self.assertNotIn("instance_register_hint", summary)
        self.assertNotIn("method_summary", summary)

    def test_r10_mov_from_instance_register_is_recognized(self):
        hit = phase2_flow.a32_r10_writer(0xE1A0A000, 0x1014)
        self.assertEqual(hit["kind"], "mov_register")
        self.assertEqual(hit["source"], "r0")
        self.assertIsNone(phase2_flow.a32_r10_writer(0xE5900024, 0x1018))

    def test_r10_later_load_invalidates_unique_this_candidate(self):
        first = phase2_flow.BOUNDS["grAI.Update"][0]
        contents = {
            first: 0xE1A0A000,       # mov r10, r0 (this)
            first + 4: 0xE59FA024,  # ldr r10, [pc,#36] (overwrites)
            first + 8: 0xE8BD8010,  # return
        }
        hint = phase2_flow.grAI_instance_register_hint(contents)
        self.assertFalse(hint["candidate_r10_is_this"])
        self.assertEqual(len(hint["candidate_writes_until_second_byte_test"]), 2)

    def test_single_early_r10_copy_is_plausible_not_proven(self):
        first = phase2_flow.BOUNDS["grAI.Update"][0]
        contents = {
            first: 0xE1A0A000,      # mov r10,r0 (entry this)
            first + 4: 0xE5DA0024,  # ldrb r0,[r10,#36]
            first + 8: 0xE8BD8010,
        }
        hint = phase2_flow.grAI_instance_register_hint(contents)
        self.assertTrue(hint["candidate_r10_is_this"])
        self.assertEqual(
            [field["field"] for field in hint["candidate_fields_if_this"]],
            ["grAI.act", "grAI.zhu"])
        self.assertIn("No full", hint["limitations"])

    def test_r10_provenance_no_entry_copy_remains_unknown(self):
        first = phase2_flow.BOUNDS["grAI.Update"][0]
        contents = {first: 0xE5DA0024, first + 4: 0xE8BD8010}
        hint = phase2_flow.grAI_instance_register_hint(contents)
        self.assertFalse(hint["candidate_r10_is_this"])
        self.assertIsNone(hint["early_move_from_r0"])

    def test_byte_read_and_write_decode_for_two_exact_metadata_offsets(self):
        hit = phase2_flow.decode_a32_byte_field_access(0xE5DA0024, 0x1010)
        self.assertEqual(hit["access"], "read")
        self.assertEqual(hit["field_if_base_is_grAI"], "grAI.act")
        self.assertEqual(hit["base_register"], "r10")
        write = phase2_flow.decode_a32_byte_field_access(0xE5CA0054, 0x1014)
        self.assertEqual(write["access"], "write")
        self.assertEqual(write["field_if_base_is_grAI"], "grAI.zhu")
        self.assertEqual(write["value_register"], "r0")

    def test_byte_access_refuses_str_word_or_different_field(self):
        for word in (0xE58A0024, 0xE5CA0044, 0xE7CA0054, 0xE5AA0054):
            self.assertIsNone(phase2_flow.decode_a32_byte_field_access(word, 0x1010))

    def test_synthetic_field_scan_preserves_method_labels(self):
        image = tiny_elf({
            0x1010: 0xE5DA0024,  # ldrb r0,[r10,#0x24]
            0x1014: 0xE5CA0054,  # strb r0,[r10,#0x54]
            0x1018: 0xE8BD8010,  # return
        })
        with mock.patch.object(phase2_flow, "FIELD_SCAN_BOUNDS",
                               {"grAI.Update": (0x1010, 0x1050)}):
            result = phase2_flow.candidate_field_accesses(
                image, phase1_probe.parse_elf32_arm(image))
        self.assertEqual(result["candidate_hits"], 2)
        self.assertEqual(result["methods_with_hits"][0]["candidate_write_count"], 1)
        self.assertEqual(result["methods_with_hits"][0]["candidate_read_count"], 1)
        self.assertEqual(
            result["methods_with_hits"][0]["samples"][1]["instance_base"],
            "consistent_with_phase22_r10_copy")
        self.assertIn("unverified", result["limitations"])

    def test_static_field_scan_rejects_unknown_sha_before_mapping(self):
        image = tiny_elf()
        report = phase2_flow.analyze_native(image, hashlib.sha256(image).hexdigest())
        self.assertEqual(report["status"], "refused_unknown_native_build")
        self.assertNotIn("field_access_map", report)

    def test_mov_immediate_decode_exact_target_register(self):
        value = phase2_flow.decode_mov_immediate(0xE3A00000, 0x1010, "r0")
        self.assertEqual(value["immediate"], 0)
        self.assertEqual(value["condition"], "al")
        self.assertIsNone(phase2_flow.decode_mov_immediate(
            0xE3A00000, 0x1010, "r4"))

    def test_r6_this_instance_copy_decoder(self):
        h = phase2_flow.register_writer_hint(0xE1A06000, 0x1010, 6)
        self.assertEqual(h["kind"], "mov_register")
        self.assertEqual(h["source"], "r0")
        self.assertIsNone(
            phase2_flow.register_writer_hint(0xE5C60024, 0x1014, 6))

    def test_exact_false_write_in_kidd_pattern_synthetic(self):
        source = tiny_elf({
            0x1010: 0xE1A06000,  # mov r6,r0
            0x1014: 0xE3A00000,  # mov r0,#0
            0x1018: 0xE5C60024,  # strb r0,[r6,#0x24]
            0x101C: 0xE8BD8010,  # pop {r4,pc}
        })
        with mock.patch.object(phase2_flow, "FIELD_SCAN_BOUNDS",
                               {"grAI.kidd": (0x1010, 0x1050)}):
            result = phase2_flow.field_writes_with_context(
                source, phase1_probe.parse_elf32_arm(source))
        self.assertEqual(result["candidate_write_count"], 1)
        write = result["writes"][0]
        self.assertEqual(write["field_if_instance"], "grAI.act")
        self.assertEqual(write["immediately_preceding_mov_immediate"]["immediate"], 0)
        self.assertEqual(write["early_base_copy_from_r0"]["source"], "r0")
        self.assertEqual(write["base_hint"],
                         "candidate_instance_copy_stable_under_partial_decoder")

    def test_overwritten_pointer_remains_unverified_in_writer_result(self):
        source = tiny_elf({
            0x1010: 0xE1A06000,  # mov r6,r0
            0x1014: 0xE5966010,  # ldr r6,[r6,#16] overwrites pointer
            0x1018: 0xE3A00001,  # mov r0,#1
            0x101C: 0xE5C60024,  # strb r0,[r6,#0x24]
            0x1020: 0xE8BD8010,
        })
        with mock.patch.object(phase2_flow, "FIELD_SCAN_BOUNDS",
                               {"grAI.kidd": (0x1010, 0x1050)}):
            out = phase2_flow.field_writes_with_context(
                source, phase1_probe.parse_elf32_arm(source))
        self.assertEqual(out["writes"][0]["base_hint"], "base_identity_unverified")
        self.assertEqual(out["writes"][0]["identified_base_writes_before_site"], 2)

    def test_ordinary_arm_mnemonic_words_not_returned_from_issue_payload(self):
        report = {"status": "read_only_static_A32_control_flow_v1",
                  "native_sha256": "synthetic",
                  "limitations": "static only",
                  "write_value_hints": {
                      "candidate_write_count": 1,
                      "writes": [{"site": "0x00001018", "field_if_instance": "grAI.act"}],
                  }}
        summary = phase2_flow.bridge_summary(report)
        self.assertEqual(summary["analyzer_revision"], "write-context-v5")
        self.assertEqual(len(summary["write_value_hints"]["writes"]), 1)
        self.assertNotIn("native_bytes", str(summary))
        self.assertFalse(summary["live_game_traced"])

    def test_local_zip_remains_unchanged_after_analysis(self):
        image = tiny_elf()
        with tempfile.TemporaryDirectory() as td:
            apk = Path(td) / "fixture.apk"
            with zipfile.ZipFile(apk, "w") as z:
                z.writestr(phase1_probe.LIBRARY, image)
                z.writestr("other.bin", b"PRIVATE_DO_NOT_UPLOAD")
            original = apk.read_bytes()
            report = phase2_flow.read_local_apk(apk)
            self.assertEqual(report["status"], "refused_unknown_native_build")
            self.assertEqual(apk.read_bytes(), original)
            self.assertNotIn("PRIVATE_DO_NOT_UPLOAD", str(report))


if __name__ == "__main__":
    unittest.main()
