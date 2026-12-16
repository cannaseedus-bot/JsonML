#!/usr/bin/env python3
"""Validate the merged JsonML fixture, specification, and grammar artifacts."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "examples.jsonl"
SPEC = ROOT / "spec" / "JSONML.SPEC.md"
GRAMMAR = ROOT / "grammar" / "JSONML.GRAMMAR.ebnf"
OUTCOME_KEYS = {
    "expect_output",
    "expect_abort",
    "expect_mutation",
    "expect_spec_error",
    "expect_component",
    "expect_assert",
}


def test_jsonml_fixture_is_well_formed():
    rows = [json.loads(line) for line in FIXTURE.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 70
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    assert all(isinstance(row.get("input"), str) for row in rows)
    outcomes = [OUTCOME_KEYS.intersection(row) for row in rows]
    assert all(outcome for outcome in outcomes)
    assert all(len(outcome) <= 2 for outcome in outcomes)
    assert all(len(outcome) == 1 or outcome == {"expect_output", "expect_mutation"} for outcome in outcomes)


def test_spec_and_grammar_cover_merged_domains():
    spec = SPEC.read_text(encoding="utf-8")
    grammar = GRAMMAR.read_text(encoding="utf-8")
    for section in range(1, 19):
        assert f"## {section}." in spec
    for token in ("axis_x", "axis_y", "axis_z", "UNARY_OP", "BINARY_OP", "weight", "@invoke", "@ast"):
        assert token in grammar
    for token in ("Chat DAG", "embedding triangle", "graph.entropy", "as_is"):
        assert token in spec
