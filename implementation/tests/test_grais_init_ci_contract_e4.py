"""Dependency-free guard against E4 init-prefix CI stop-reason drift.

This checks source/report vocabulary, not instruction decoding, the original
ELF, or Android behavior. It intentionally requires no Capstone or vendor data.
"""
import ast
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCANNER = ROOT / "knowledge-system/evidence/diagnostics/audit_grais_init_prefixes_e4.py"
WORKFLOW = ROOT / ".github/workflows/e4-readonly-replay.yml"
sys.path.insert(0, str(ROOT / "knowledge-system/evidence/diagnostics"))
from audit_grais_init_prefixes_e4 import (
    thumb_it_unmodeled, a32_condition_is_predicated, conditional_jump_fallthrough,
)


class TestE4InitPrefixCIContract(unittest.TestCase):
    def test_workflow_accepts_exactly_scanner_stop_reasons(self):
        tree = ast.parse(SCANNER.read_text(encoding="utf-8"))
        decoder = next(
            n for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and n.name == "disassemble_prefix"
        )
        emitted = set()
        for node in ast.walk(decoder):
            if not isinstance(node, ast.Assign):
                continue
            if not any(isinstance(target, ast.Name) and target.id == "stop"
                       for target in node.targets):
                continue
            self.assertIsInstance(node.value, ast.Constant,
                                  "stop reason must remain statically auditable")
            self.assertIsInstance(node.value.value, str)
            emitted.add(node.value.value)
        self.assertTrue(emitted, "no scanner stop reasons discovered")

        workflow = WORKFLOW.read_text(encoding="utf-8")
        match = re.search(
            r"assert all\(x\['stop_reason'\] in \((.*?)\) for x in r\['roots'\]\)",
            workflow, re.S,
        )
        self.assertIsNotNone(match, "CI original-root stop-reason gate missing")
        accepted = set(re.findall(r"'([a-z_]+)'", match.group(1)))
        self.assertEqual(accepted, emitted,
                         "CI must accept every scanner stop reason, and no unknown ones")

    def test_a32_call_predication_vocabulary_without_capstone(self):
        # These synthetic codes model INVALID=0, AL=15 and NE=2. This
        # verifies classification only, not actual Capstone decoding.
        invalid, always, ne = 0, 15, 2
        self.assertTrue(a32_condition_is_predicated('ARM', ne, always, invalid))
        self.assertFalse(a32_condition_is_predicated('ARM', always, always, invalid))
        self.assertFalse(a32_condition_is_predicated('ARM', invalid, always, invalid))
        self.assertFalse(a32_condition_is_predicated('Thumb', ne, always, invalid))


    def test_conditional_jump_fallthrough_vocabulary_without_capstone(self):
        # These are mnemonic/condition fixtures, not decoded ARM instructions.
        cases = [
            ('ARM', 'bne', 2, True, True),
            ('ARM', 'b', 15, True, False),
            ('ARM', 'blne', 2, False, False),
            ('Thumb', 'bne.w', 0, True, True),
            ('Thumb', 'cbz', 0, True, True),
            ('Thumb', 'cbnz', 0, True, True),
            ('Thumb', 'b.w', 0, True, False),
            ('Thumb', 'bl', 0, False, False),
            ('Thumb', 'it', 0, False, False),
        ]
        for mode, mnemonic, cc, is_jump, expected in cases:
            with self.subTest(mode=mode, mnemonic=mnemonic):
                self.assertEqual(
                    conditional_jump_fallthrough(
                        mode, mnemonic, cc, 15, 0, is_jump), expected)

    def test_thumb_it_vocabulary_refusal_without_capstone(self):
        for mnemonic in ("it", "itt", "ite", "ittt", "itet",
                         "itee", "itttt", "iteee"):
            with self.subTest(mnemonic=mnemonic):
                self.assertTrue(thumb_it_unmodeled("Thumb", mnemonic))
        for mode, mnemonic in (("ARM", "it"), ("Thumb", "bl"),
                               ("Thumb", "item"), ("Thumb", "ittttt"),
                               ("Thumb", "mov"), ("Thumb", "iteq"),
                               ("Thumb", "nop")):
            with self.subTest(mode=mode, mnemonic=mnemonic):
                self.assertFalse(thumb_it_unmodeled(mode, mnemonic))


if __name__ == "__main__":
    unittest.main()
