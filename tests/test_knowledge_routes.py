"""Validate Git-native knowledge routing and graph integrity."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "context_router", ROOT / "tools" / "context_router.py"
)
ROUTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ROUTER)


class KnowledgeRoutingTests(unittest.TestCase):
    def test_all_routes_and_graph_evidence_resolve(self):
        self.assertEqual(ROUTER.validate(), [])

    def test_navigation_route_includes_research_and_prototype(self):
        route = ROUTER.load_routes()["navigation"]["files"]
        self.assertIn("knowledge/NAVIGATION.md", route)
        self.assertIn("analysis/grAI_key_methods_arm.txt", route)
        self.assertIn("experimental/navigation_guard.py", route)
        self.assertIn("tests/test_navigation_guard.py", route)

    def test_index_exists_and_root_agents_is_first(self):
        for topic in ROUTER.load_routes().values():
            self.assertEqual(topic["files"][0], "AGENTS.md")
        self.assertTrue((ROOT / "knowledge" / "INDEX.md").is_file())
        self.assertTrue((ROOT / "knowledge" / "CURRENT_STATE.md").is_file())

    def test_graph_relationships_preserve_uncertainty(self):
        graph = ROUTER.load_graph()
        edges = {(e["from"], e["to"]): e for e in graph["edges"]}
        update_to_wander = edges[("grAI.Update", "grAI.NewDestination")]
        # Termux Issue #11 supplied SHA-matched native ARM BL site evidence.
        # This elevates the STATIC relationship but does not prove live execution.
        self.assertEqual(update_to_wander["confidence"], "mapped-static")
        self.assertIn(
            "research/PHASE1_DEVICE_EVIDENCE_2026-10-18.md",
            update_to_wander["evidence"],
        )
        self.assertIn("runtime execution unverified", update_to_wander["relation"])
        self.assertEqual(
            edges[("grAI.NewDestination", "NavMeshAgent.SetDestination")]["confidence"],
            "high-static"
        )

    def test_no_extracted_native_or_old_large_dump_in_graph(self):
        graph = ROUTER.load_graph()
        paths = [
            p
            for obj in graph["nodes"] + graph["edges"]
            for p in obj.get("evidence", [])
        ]
        self.assertTrue(paths)
        for path in paths:
            self.assertTrue(ROUTER.relative_file(path).is_file())
            self.assertNotIn(Path(path).name, ROUTER.UNSAFE_NAMES)

    def test_unsafe_paths_are_not_routed(self):
        for raw in ("../secret", "/tmp/secret", "analysis/script.json",
                    "analysis/il2cpp.h", "lib/armeabi-v7a/libil2cpp.so",
                    "game.apk", "keys/test.keystore"):
            with self.assertRaises(ValueError):
                ROUTER.relative_file(raw)

    def test_unknown_topic_does_not_fallback_to_unsafe_content(self):
        self.assertEqual(ROUTER.main(["unknown"]), 2)
        self.assertEqual(ROUTER.main(["--validate"]), 0)


if __name__ == "__main__":
    unittest.main()
