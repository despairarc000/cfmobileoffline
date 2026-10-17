"""Prevent research from quietly claiming native implementation without evidence."""
import importlib.util
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("evidence_audit", ROOT / "tools" / "research_evidence_audit.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class ResearchEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = AUDIT.collect()
        self.methods = {m["name"]: m for m in self.data["methods"]}

    def test_source_landmark_validation(self):
        self.assertEqual(AUDIT.validate(), [])

    def test_update_metadata_does_not_claim_missing_disassembly(self):
        self.assertTrue(self.methods["grAI.Update"]["metadata_method_found"])
        self.assertFalse(self.methods["grAI.Update"]["arm_entry_present_in_partial_extract"])

    def test_wander_has_corresponding_native_arm_entry(self):
        self.assertTrue(self.methods["grAI.NewDestination"]["metadata_method_found"])
        self.assertTrue(self.methods["grAI.NewDestination"]["arm_entry_present_in_partial_extract"])

    def test_spawn_metadata_is_not_claimed_as_disassembled_or_live(self):
        for name in ("BP.AddAI", "BP.grss"):
            self.assertTrue(self.methods[name]["metadata_method_found"])
            self.assertFalse(self.methods[name]["arm_entry_present_in_partial_extract"])

    def test_specific_known_landmarks_present(self):
        self.assertEqual(len(self.data["landmarks"]), 3)
        self.assertTrue(all(i["present"] and i["expected_mnemonic_or_target_present"]
                            for i in self.data["landmarks"]))

    def test_missing_evidence_maintained(self):
        self.assertIn("jiaodu rotation and muzzle behavior", self.data["critical_missing_evidence"])
        self.assertIn("coroutine iterator MoveNext control flow", self.data["critical_missing_evidence"])

    def test_new_frida_script_uses_current_module_api_and_no_behavior_write(self):
        script = (ROOT / "tools" / "frida_trace_grai_movement_v2.js").read_text()
        self.assertIn("Process.attachModuleObserver", script)
        self.assertNotIn("Module.findBaseAddress(", script)
        for forbidden in ("Memory.write", "retval.replace(", ".writeU32(", "Interceptor.replace("):
            self.assertNotIn(forbidden, script)
        self.assertIn("MAX_LOG_EVENTS", script)
        self.assertIn("MAX_IDENTITIES", script)

    def test_research_docs_distinguish_native_and_python(self):
        for name in ("BOT_RESEARCH_2026-10-18.md", "BEHAVIOR_ARCHITECTURE.md",
                     "NATIVE_IMPLEMENTATION_OPTIONS.md", "EXPERIMENT_AND_ACCEPTANCE.md"):
            path = ROOT / "research" / name
            self.assertTrue(path.is_file())
            text = path.read_text()
            self.assertIn("not", text.lower())
            self.assertIn("bot", text.lower())

    def test_json_audit_exit_code(self):
        self.assertEqual(AUDIT.main(["--validate"]), 0)


if __name__ == "__main__":
    unittest.main()
