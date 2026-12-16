#!/usr/bin/env python3
"""Validate the declarative SAB six-fold topology."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GML_PATH = ROOT / "gml" / "sab-v1.gml"
RELATIONAL_OPS_PATH = ROOT / "gml" / "core" / "relational-ops.v2.json"
EXPECTED_FOLDS = [("Pop", 0.0), ("Wo", 1/3), ("Yax", 2/3), ("Sek", 1.0), ("Chen", 4/3), ("Xul", 5/3)]
EXPECTED_TRANSITIONS = [("Pop", "Wo"), ("Wo", "Yax"), ("Yax", "Sek"), ("Sek", "Chen"), ("Chen", "Xul"), ("Xul", "Pop")]
EXPECTED_TAGS = {name: "@" + name for name, _ in EXPECTED_FOLDS}

def parse_gml(text):
    nodes = {}
    node_re = re.compile(r'node\s*\[\s*id\s+(\d+)\s+label\s+"([^"]*)"\s+role\s+"([^"]*)"\s+phase\s+([\d.]+)\s+phase_tag\s+"([^"]*)"\s+operator\s+"([^"]*)"')
    for m in node_re.finditer(text):
        nodes[int(m.group(1))] = {"label": m.group(2), "role": m.group(3), "phase": float(m.group(4)), "phase_tag": m.group(5), "operator": m.group(6)}
    edges = []
    edge_re = re.compile(r'edge\s*\[\s*source\s+(\d+)\s+target\s+(\d+)\s+label\s+"([^"]*)"\s+verb\s+"([^"]*)"\s+edge_role\s+"([^"]*)"\s+gate\s+"([^"]*)"')
    for m in edge_re.finditer(text):
        edges.append({"source": int(m.group(1)), "target": int(m.group(2)), "label": m.group(3), "verb": m.group(4), "edge_role": m.group(5), "gate": m.group(6)})
    return nodes, edges

def main():
    if not GML_PATH.exists():
        print(f"ERROR: {GML_PATH} not found", file=sys.stderr); return 2
    nodes, edges = parse_gml(GML_PATH.read_text(encoding="utf-8"))
    failures = []
    labels = {i: n["label"] for i, n in nodes.items()}
    if len(nodes) != 6: failures.append(f"expected 6 nodes, got {len(nodes)}")
    for i, (label, phase) in enumerate(EXPECTED_FOLDS):
        n = nodes.get(i)
        if not n: failures.append(f"missing node {i} ({label})"); continue
        if n["label"] != label: failures.append(f"node {i} label mismatch")
        if abs(n["phase"] - phase) > 1e-3: failures.append(f"node {label} phase mismatch")
        if n["phase_tag"] != EXPECTED_TAGS[label]: failures.append(f"node {label} phase_tag mismatch")
    actual = [(labels.get(e["source"]), labels.get(e["target"])) for e in edges]
    if actual != EXPECTED_TRANSITIONS: failures.append(f"transition mismatch: {actual}")
    for e in edges:
        if e["verb"] != "@related_to": failures.append(f"edge {e['label']} verb mismatch")
        if e["gate"] != "xcfe_legal": failures.append(f"edge {e['label']} gate mismatch")
    if not RELATIONAL_OPS_PATH.exists():
        failures.append(f"relational-ops file not found: {RELATIONAL_OPS_PATH}")
    else:
        ops = json.loads(RELATIONAL_OPS_PATH.read_text(encoding="utf-8"))
        resolved = next((name for name, value in ops.get("verbs", {}).items() if value.get("gml_verb") == "@related_to"), None)
        if resolved != "a_b": failures.append(f"@related_to resolves to {resolved!r}, expected 'a_b'")
        extensions = ops.get("sab_phase_extensions", {})
        for label in ("Wo", "Chen", "Xul"):
            if "@" + label not in extensions:
                failures.append(f"SAB phase extension @{label} is not declared in relational-ops.v2")
    if failures:
        print("FAIL: SAB runtime test")
        for failure in failures: print(f"  - {failure}")
        return 1
    print("OK: SAB runtime test")
    print("  folds: 6  edges: 6")
    print("  transition cycle: Pop -> Wo -> Yax -> Sek -> Chen -> Xul -> Pop")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
