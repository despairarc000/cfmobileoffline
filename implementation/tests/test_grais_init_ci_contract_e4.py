"""Dependency-free guard against E4 init-prefix CI stop-reason drift.

This checks source/report vocabulary, not instruction decoding, the original
ELF, or Android behavior. It intentionally requires no Capstone or vendor data.
"""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCANNER = ROOT / "knowledge-system/evidence/diagnostics/audit_grais_init_prefixes_e4.py"
WORKFLOW = ROOT / ".github/workflows/e4-readonly-replay.yml"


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
            r"assert all\\(x\\['stop_reason'\\] in \\((.*?)\\) for x in r\\['roots'\\]\\)",
            workflow, re.S,
        )
        self.assertIsNotNone(match, "CI original-root stop-reason gate missing")
        accepted = set(re.findall(r"'([a-z_]+)'", match.group(1)))
        self.assertEqual(accepted, emitted,
                         "CI must accept every scanner stop reason, and no unknown ones")


if __name__ == "__main__":
    unittest.main()
