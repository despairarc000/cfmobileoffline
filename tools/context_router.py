#!/usr/bin/env python3
"""Small Git-native context router and evidence-graph validator.

Usage from repo root:
  python3 tools/context_router.py --list
  python3 tools/context_router.py navigation
  python3 tools/context_router.py --validate
No network or private binary data is needed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ROUTES_PATH = ROOT / "knowledge" / "ROUTES.json"
GRAPH_PATH = ROOT / "knowledge" / "GRAPH.json"
UNSAFE_NAMES = {
    "il2cpp.h", "script.json", "libil2cpp.so", "global-metadata.dat",
}
UNSAFE_SUFFIXES = (".apk", ".aab", ".obb", ".so", ".dll", ".keystore", ".jks")
ALLOWED_CONFIDENCE = {
    "high-static", "mapped-static", "verified-source", "inferred", "hypothesis",
    "planned", "prepared-not-run", "validated-on-device",
}


def relative_file(raw: str) -> Path:
    """Validate repository-relative evidence paths without following escapes."""
    if not isinstance(raw, str) or not raw:
        raise ValueError("empty evidence file path")
    relative = Path(raw)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"evidence path escapes repository: {raw}")
    if relative.name.lower() in UNSAFE_NAMES or relative.suffix.lower() in UNSAFE_SUFFIXES:
        raise ValueError(f"proprietary/credential payload cannot be routed: {raw}")
    actual = (ROOT / relative).resolve()
    if not actual.is_relative_to(ROOT.resolve()):
        raise ValueError(f"resolved evidence path escapes repository: {raw}")
    return actual


def load_routes() -> dict:
    data = json.loads(ROUTES_PATH.read_text(encoding="utf8"))
    if data.get("schema_version") != 1 or not isinstance(data.get("topics"), dict):
        raise ValueError("invalid ROUTES.json schema")
    return data["topics"]


def load_graph() -> dict:
    data = json.loads(GRAPH_PATH.read_text(encoding="utf8"))
    if data.get("schema_version") != 1 or not isinstance(data.get("nodes"), list) or not isinstance(data.get("edges"), list):
        raise ValueError("invalid GRAPH.json schema")
    return data


def validate() -> list[str]:
    problems = []
    try:
        topics = load_routes()
        graph = load_graph()
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return [f"cannot read knowledge manifests: {exc}"]
    if not topics:
        problems.append("no context topics")
    for topic, route in topics.items():
        files = route.get("files") if isinstance(route, dict) else None
        if not isinstance(files, list) or not files:
            problems.append(f"topic {topic} has no files")
            continue
        for name in files:
            try:
                path = relative_file(name)
                if not path.is_file():
                    problems.append(f"missing topic file for {topic}: {name}")
            except (ValueError, OSError) as exc:
                problems.append(str(exc))
    ids = set()
    for node in graph["nodes"]:
        if not isinstance(node, dict) or not isinstance(node.get("id"), str) or not node["id"]:
            problems.append("graph has malformed node")
            continue
        if node["id"] in ids:
            problems.append(f"duplicate node: {node['id']}")
        ids.add(node["id"])
        if node.get("confidence") not in ALLOWED_CONFIDENCE:
            problems.append(f"invalid confidence label for {node['id']}")
        for name in node.get("evidence", []):
            try:
                if not relative_file(name).is_file():
                    problems.append(f"missing node evidence: {node['id']} -> {name}")
            except (ValueError, OSError) as exc:
                problems.append(str(exc))
    for edge in graph["edges"]:
        if not isinstance(edge, dict):
            problems.append("graph has malformed edge")
            continue
        a, b = edge.get("from"), edge.get("to")
        if a not in ids or b not in ids:
            problems.append(f"edge has missing endpoint: {a} -> {b}")
        if edge.get("confidence") not in ALLOWED_CONFIDENCE:
            problems.append(f"invalid edge confidence: {a} -> {b}")
        if not edge.get("evidence"):
            problems.append(f"unattributed edge: {a} -> {b}")
        for name in edge.get("evidence", []):
            try:
                if not relative_file(name).is_file():
                    problems.append(f"missing edge evidence: {a}->{b} {name}")
            except (ValueError, OSError) as exc:
                problems.append(str(exc))
    return problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="?", help="print source list for one topic")
    parser.add_argument("--list", action="store_true", help="list available topics")
    parser.add_argument("--validate", action="store_true", help="check source manifests and graph")
    args = parser.parse_args(argv)
    if args.validate:
        problems = validate()
        if problems:
            for p in problems:
                print(f"FAIL: {p}", file=sys.stderr)
            return 1
        graph = load_graph()
        print(f"Knowledge routes valid: {len(load_routes())} topics, "
              f"{len(graph['nodes'])} graph nodes, {len(graph['edges'])} edges")
        return 0
    topics = load_routes()
    if args.list:
        for name, spec in topics.items():
            print(f"{name:12} {spec.get('description', '')}")
        return 0
    if args.topic not in topics:
        print(f"Unknown topic: {args.topic!r}. Use --list.", file=sys.stderr)
        return 2
    print(f"Context topic: {args.topic} — {topics[args.topic].get('description', '')}")
    for name in topics[args.topic]["files"]:
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
