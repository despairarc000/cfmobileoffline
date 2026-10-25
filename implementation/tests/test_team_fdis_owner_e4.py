"""Fail-closed TD/GRais/fdis original-evidence tests. No game binary mutation."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "knowledge-system/evidence/diagnostics/audit_team_fdis_owner_e4.py"
CATALOG = ROOT / "knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json"
WIRING = ROOT / "knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json"
spec = importlib.util.spec_from_file_location("audit_team_fdis_owner_e4", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TestTeamFdisOwnerGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.wiring = json.loads(WIRING.read_text(encoding="utf-8"))

    def setUp(self):
        self.c = copy.deepcopy(self.catalog)
        self.w = copy.deepcopy(self.wiring)
        self.td = next(m for m in self.w["manager_wiring"] if m["manager"] == "TD")
        self.prefab = self.td["prefab_registries"]["grs"][0]

    def assert_refused(self, phrase):
        with self.assertRaisesRegex(module.AuditError, phrase):
            module.audit(self.c, self.w)

    def test_exact_original_evidence_passes_with_runtime_limits(self):
        r = module.audit(self.c, self.w)
        self.assertEqual(r["verified_prefab_owners"], 20)
        self.assertEqual(r["gr_prefabs"], 10)
        self.assertEqual(r["bl_prefabs"], 10)
        self.assertFalse(r["runtime_pointer_equality_verified"])
        self.assertFalse(r["shanxi_controller_execution_verified"])
        self.assertFalse(r["per_spawn_epoch_or_position_capture_verified"])
        self.assertFalse(r["native_or_apk_modified"])

    def test_wrong_original_native_refused(self):
        self.c["source_native_sha256"] = "0" * 64
        self.assert_refused("native hash mismatch")

    def test_wrong_metadata_refused(self):
        self.w["metadata_sha256"] = "0" * 64
        self.assert_refused("metadata hash mismatch")

    def test_wrong_bundle_refused(self):
        self.w["bundle_sha256"] = "0" * 64
        self.assert_refused("bundle hash mismatch")

    def test_changed_grais_fdis_field_offset_refused(self):
        g = next(c for c in self.c["classes"] if c["class"] == "GRais")
        g["fields_generated_metadata"].remove("private fdis fdis; // 0x4C")
        g["fields_generated_metadata"].append("private fdis fdis; // 0x50")
        self.assert_refused("GRais missing/changed recovered field")

    def test_changed_aihp_fdis_field_refused(self):
        g = next(c for c in self.c["classes"] if c["class"] == "AIHP")
        g["fields_generated_metadata"].remove("public fdis fdis; // 0x30")
        self.assert_refused("AIHP missing/changed recovered field")

    def test_missing_fdis_component_refused(self):
        self.prefab["application_components"] = [
            c for c in self.prefab["application_components"] if c["class"] != "fdis"
        ]
        self.assert_refused("expected one enabled fdis")

    def test_disabled_fdis_component_refused(self):
        next(c for c in self.prefab["application_components"] if c["class"] == "fdis")["enabled"] = False
        self.assert_refused("expected one enabled fdis")

    def test_duplicate_fdis_component_refused(self):
        fdis = next(c for c in self.prefab["application_components"] if c["class"] == "fdis")
        clone = copy.deepcopy(fdis)
        clone["component_id"] += 1000000
        self.prefab["application_components"].append(clone)
        self.assert_refused("expected one enabled fdis")

    def test_duplicate_component_identity_refused(self):
        other = self.td["prefab_registries"]["grs"][1]
        other["application_components"][0]["component_id"] = self.prefab["application_components"][0]["component_id"]
        self.assert_refused("duplicate component identity")

    def test_wrong_prefab_count_refused(self):
        self.td["prefab_registries"]["grs"].pop()
        self.assert_refused("registry sizes changed")

    def test_enabled_sbot_refused(self):
        sbot = next(c for c in self.prefab["application_components"] if c["class"] == "sbot")
        sbot["enabled"] = True
        self.assert_refused("unexpected enabled sbot")

    def test_changed_original_tail_edge_refused(self):
        fdis = next(c for c in self.c["classes"] if c["class"] == "fdis")
        updates = next(m for m in fdis["methods"] if m["rva"] == "0x9fd778")
        updates["named_direct_edges"].clear()
        self.assert_refused("tail-branches")

    def test_controller_default_mismatch_refused(self):
        default = next(d for d in self.w["controller_defaults"] if d["class"] == "GRais")
        default["component_id"] += 1000000
        self.assert_refused("controller defaults differ")

    def test_agent_settings_mismatch_refused(self):
        self.w["team_agent_and_animator_settings"][0]["component_id"] += 1000000
        self.assert_refused("agent settings differ")


if __name__ == "__main__":
    unittest.main()
