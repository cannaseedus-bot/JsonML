#!/usr/bin/env python3
"""Validate the JSONL grammar semantic-engine projection against SAB phases."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "gml" / "contracts" / "jsonl-semantic-engine.v1.json"
EXPECTED_PHASES = ["Pop", "Wo", "Yax", "Sek", "Chen", "Xul"]


def test_jsonl_semantic_engine_contract():
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    grammar = contract["memory_system"]["grammar"]
    assert [rule["operation"] for rule in grammar] == ["subtract", "add", "chain"]
    assert contract["execution_lanes"] == [{
        "id": "0x45",
        "type": "jsonl_grammar",
        "pipeline": ["PATTERN_MATCH", "SEMANTIC_FOLD", "OPERATION_DISPATCH"],
        "authority": "host_authorized",
    }]
    program = contract["micronaut"]["kuhul_program"]
    assert [step["phase"] for step in program] == EXPECTED_PHASES
    assert program[2]["actions"] == ["pattern_match", "extract_quantities"]
    assert program[3]["actions"] == ["apply_operation", "chain_resolution"]
    assert contract["micronaut"]["transition_gate"] == "xcfe_legal"
    assert contract["compatibility"]["normalized_from"] == "Ch'en"

