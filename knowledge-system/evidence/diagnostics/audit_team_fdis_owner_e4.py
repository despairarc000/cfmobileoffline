#!/usr/bin/env python3
"""Read-only original-evidence gate for TD/GRais/fdis per-prefab ownership.

Static serialized component co-location and recovered field types are NOT
proof of pointer equality, execution in Shanxi, or runtime object lifetime.
This tool neither reads game process memory nor modifies native/APK bytes.
"""
import argparse
import json
from pathlib import Path

ORIGINAL_NATIVE = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
ORIGINAL_METADATA = "cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36"
ORIGINAL_BUNDLE = "3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530"
REQUIRED = ("GRais", "AIHP", "fdis", "cess", "pnst")
EXPECTED_FIELDS = {
    "GRais": ("private cess cess; // 0x48", "private fdis fdis; // 0x4C",
              "private AIHP AIHP; // 0x50"),
    "AIHP": ("public fdis fdis; // 0x30", "private TD td; // 0x20"),
    "fdis": ("public GameObject sde; // 0xC", "public bool se; // 0x1C",
             "public bool pl; // 0x1D", "public GameObject[] bls; // 0x14"),
}
EXPECTED_METHODS = {
    "GRais": ("0xd17f88", "0xd187b0"),
    "fdis": ("0x9fd704", "0x9fd778", "0x9fd8d0"),
    "AIHP": ("0x77df24",),
}


class AuditError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise AuditError(message)


def audit(catalog, wiring):
    """Fail closed on changed source identity, prefab wiring or recovered ABI."""
    require(catalog.get("source_native_sha256") == ORIGINAL_NATIVE,
            "catalog original native hash mismatch")
    require(catalog.get("source_metadata_sha256") == ORIGINAL_METADATA,
            "catalog metadata hash mismatch")
    require(wiring.get("metadata_sha256") == ORIGINAL_METADATA,
            "wiring metadata hash mismatch")
    require(wiring.get("bundle_sha256") == ORIGINAL_BUNDLE,
            "wiring bundle hash mismatch")

    classes = catalog.get("classes", [])
    require(isinstance(classes, list), "catalog classes missing")
    by_class = {x["class"]: x for x in classes}
    require(len(by_class) == len(classes), "duplicate class name in catalog")
    for name, fields in EXPECTED_FIELDS.items():
        require(name in by_class, f"missing class {name}")
        declared = by_class[name].get("fields_generated_metadata", [])
        for field in fields:
            require(field in declared, f"{name} missing/changed recovered field: {field}")
    for name, rvas in EXPECTED_METHODS.items():
        actual = {m["rva"] for m in by_class[name].get("methods", [])}
        require(set(rvas) <= actual, f"{name} method RVA mismatch")
    updates = next(m for m in by_class["fdis"]["methods"] if m["rva"] == "0x9fd778")
    require(["0x9fd8b0", "0x9fd8d0", "tail"] in updates["named_direct_edges"],
            "fdis.Updates no longer tail-branches to fdis.cha")

    managers = [m for m in wiring.get("manager_wiring", []) if m.get("manager") == "TD"]
    require(len(managers) == 1, "expected one TD manager record")
    td = managers[0]
    require(td.get("scene_records") == 37 and
            len(td.get("scene_record_locations", [])) == 37,
            "TD scene registry coverage changed")
    registries = td.get("prefab_registries", {})
    require(len(registries.get("grs", [])) == 10 and
            len(registries.get("bls", [])) == 10,
            "TD team prefab registry sizes changed")
    prefabs = registries["grs"] + registries["bls"]
    seen_objects, seen_components, grais_ids = set(), set(), set()
    for prefab in prefabs:
        owner = prefab.get("path_id")
        require(prefab.get("file") == "sharedassets3.assets" and
                isinstance(owner, int) and owner > 0 and owner not in seen_objects,
                "invalid/duplicate TD GameObject identity")
        seen_objects.add(owner)
        comps = prefab.get("application_components", [])
        for component in comps:
            cid = component.get("component_id")
            require(isinstance(cid, int) and cid > 0 and cid not in seen_components,
                    "invalid/duplicate component identity")
            seen_components.add(cid)
        for name in REQUIRED:
            matches = [c for c in comps if c.get("class") == name]
            require(len(matches) == 1 and matches[0].get("enabled") is True,
                    f"TD GameObject {owner}: expected one enabled {name}")
            if name == "GRais":
                grais_ids.add(matches[0]["component_id"])
        require(not any(c.get("class") == "sbot" and c.get("enabled") for c in comps),
                f"TD GameObject {owner}: unexpected enabled sbot")

    for name in REQUIRED:
        cls = by_class.get(name)
        require(cls is not None and cls.get("recovered_component_records") == 20
                and cls.get("enabled_component_records") == 20,
                f"recovered component count mismatch for {name}")
    defaults = [d for d in wiring.get("controller_defaults", []) if d.get("class") == "GRais"]
    require(len(defaults) == 20 and
            {d.get("component_id") for d in defaults} == grais_ids,
            "GRais controller defaults differ from TD prefab registry")
    agents = wiring.get("team_agent_and_animator_settings", [])
    require(len(agents) == 20 and
            {a.get("component_id") for a in agents} == grais_ids,
            "team agent settings differ from TD prefab registry")

    return {
        "evidence": "confirmed-static serialized prefab co-location and generated metadata",
        "native_sha256": ORIGINAL_NATIVE,
        "metadata_sha256": ORIGINAL_METADATA,
        "bundle_sha256": ORIGINAL_BUNDLE,
        "td_scene_records": 37,
        "gr_prefabs": 10,
        "bl_prefabs": 10,
        "verified_prefab_owners": len(seen_objects),
        "required_enabled_components_per_owner": list(REQUIRED),
        "fdis_updates_tail_calls_cha": True,
        "runtime_pointer_equality_verified": False,
        "shanxi_controller_execution_verified": False,
        "per_spawn_epoch_or_position_capture_verified": False,
        "native_or_apk_modified": False,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    p.add_argument("wiring", type=Path)
    args = p.parse_args()
    result = audit(json.loads(args.catalog.read_text()),
                   json.loads(args.wiring.read_text()))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
