#!/usr/bin/env python3
"""Check phase and verb compatibility for the local GML integration snapshot."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "gml"
system = json.loads((ROOT / "core" / "system-message.v1.json").read_text(encoding="utf-8"))
relational = json.loads((ROOT / "core" / "relational-ops.v1.1.json").read_text(encoding="utf-8"))
gml = (ROOT / "ccc4-tensor.gml").read_text(encoding="utf-8")
phase = (ROOT / "core" / "phase-cycle.gml").read_text(encoding="utf-8")

system_phases = set()
for legend in system.get("phase_legend", []):
    system_phases.update(legend)
if not system_phases:
    system_phases = set(re.findall(r'"(@(?:Pop|Yax|Sek))"\s*:', json.dumps(system)))

rel_phases = set()
for value in relational.get("verbs", {}).values():
    rel_phases.update(value.get("phase_prior", {}))
cycle_phases = {"@" + x for x in re.findall(r'phase "(Pop|Yax|Sek)"', phase)}
gml_verbs = set(re.findall(r'verb "([^"]+)"', gml))
rel_verbs = set(relational.get("verbs", {}))
gml_mappings = [value.get("gml_verb") for value in relational.get("verbs", {}).values() if value.get("gml_verb")]

print(f"system phases: {sorted(system_phases)}")
print(f"relational phases: {sorted(rel_phases)}")
print(f"cycle phases: {sorted(cycle_phases)}")
print(f"relational verbs: {sorted(rel_verbs)}")
print(f"GML edge verbs: {sorted(gml_verbs)}")

errors = []
if system_phases != rel_phases:
    errors.append("system-message and relational-ops phase tags differ")
if system_phases != cycle_phases:
    errors.append("system-message phase tags differ from phase-cycle vocabulary")
if "@related_to" in gml_verbs and "a_b" not in rel_verbs:
    errors.append("GML @related_to has no declared relational a_b mapping")
if relational.get("verbs", {}).get("a_b", {}).get("gml_verb") != "@related_to":
    errors.append("relational a_b must declare the GML @related_to mapping")
if len(gml_mappings) != len(set(gml_mappings)):
    errors.append("each gml_verb must map to exactly one relational verb")
if not gml_verbs.issubset(set(gml_mappings)):
    errors.append("every GML edge verb must have a relational mapping")
if errors:
    print("MISMATCH:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print("OK: GML integration phase and verb bindings are consistent")
