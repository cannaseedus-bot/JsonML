#!/usr/bin/env python3
"""Validate the merged JsonML fixture, specification, and grammar artifacts."""
import json
import math
from pathlib import Path

import pytest

from jsonml_replay import AssertionAbort, check_replay, cosine, lower_replay, require_type


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "examples.jsonl"
SPEC = ROOT / "spec" / "JSONML.SPEC.md"
GRAMMAR = ROOT / "grammar" / "JSONML.GRAMMAR.ebnf"
REPLAY_DOMAINS = ROOT / "gml" / "contracts" / "jsonml-replay-tools.v1.json"
OUTCOME_KEYS = {
    "expect_output",
    "expect_abort",
    "expect_mutation",
    "expect_spec_error",
    "expect_component",
    "expect_assert",
    "expect_type",
}


def test_jsonml_fixture_is_well_formed():
    rows = [json.loads(line) for line in FIXTURE.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 75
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
    for section in range(1, 25):
        assert f"## {section}." in spec
    for token in ("axis_x", "axis_y", "axis_z", "UNARY_OP", "BINARY_OP", "weight", "@invoke", "@ast", "<embed>", "<model>", "Vector",
                  "frame_decl", "well_decl", "example_decl", "field_type_decl", "frame_route", "example_result"):
        assert token in grammar
    for token in ("Chat DAG", "embedding triangle", "graph.entropy", "as_is", "Model replay tags",
                  "analogyFrame", "trigger_phase", "matched_example", "calibration-band", "three-arm"):
        assert token in spec


def test_replay_domains_declare_typed_tools():
    domains = json.loads(REPLAY_DOMAINS.read_text(encoding="utf-8"))["domains"]
    assert domains == [
        {"id": "gemma2", "tools": ["<embed>"], "kind": "embedding_replay", "deterministic": True, "out": "Vector"},
        {"id": "llm", "tools": ["<model>"], "kind": "llm_replay", "deterministic": False, "out": "string", "gate": "@assert"},
    ]
    rows = [json.loads(line) for line in FIXTURE.read_text(encoding="utf-8").splitlines() if line.strip()]
    embed = next(row for row in rows if row["id"] == "embed.gemma2.deterministic")
    seeded = next(row for row in rows if row["id"] == "model.llm.seeded")
    unseeded = next(row for row in rows if row["id"] == "model.llm.unseeded")
    assert embed["expect_deterministic"] is True
    assert seeded["expect_deterministic"] is True
    assert unseeded["expect_deterministic"] is False


@pytest.fixture
def cases():
    return {row["id"]: row for row in map(json.loads, FIXTURE.read_text(encoding="utf-8").splitlines())}


def test_embedding_lookup_and_explicit_cosine(cases):
    row = cases["embed.gemma2.deterministic"]
    calls = []
    # Analytical unit vectors exercise the fixture without calling a live model.
    vectors = {"hello": [0.0, 1.0], "cat": [1.0, 0.0], "dog": [0.42, math.sqrt(1-0.42**2)]}

    def lookup(route, args):
        assert route == "tool://gemma2/embed"
        calls.append(args["input"])
        return vectors[args["input"]]

    def embed(text):
        return check_replay("<embed>", {"input": text, "model": "gemma2"}, lookup,
                            expect_deterministic=row["expect_deterministic"])

    require_type(embed("hello"), row["expect_type"])
    assert calls == ["hello", "hello"]
    similarity = cases["embed.similarity"]
    _, a, b = similarity["input"].split()
    assert cosine(embed(a), embed(b)) == pytest.approx(float(similarity["expect_output"]))


@pytest.mark.parametrize("case_id", ["model.llm.seeded", "model.llm.unseeded", "model.llm.assert.fail"])
def test_completion_fixture(cases, case_id):
    row = cases[case_id]
    context = row.get("context", {})
    args = {"input": row["input"].split(" ", 1)[1], "model": "llm", "schema": "explanation"}
    if "seed" in context:
        args["seed"] = context["seed"]
    events = []

    def complete(route, bound):
        assert route == "tool://llm/model" and bound == args
        events.append("call")
        return context.get("answer", "...")

    def gate(answer, schema):
        events.append("assert")
        return schema == "explanation" and answer == "..."

    def replay():
        return check_replay("<model>", args, complete, assertion=gate,
                            expect_deterministic=row.get("expect_deterministic"))

    if row.get("expect_abort"):
        with pytest.raises(AssertionAbort):
            replay()
        assert events == ["call", "assert"]
    elif "expect_output" in row:
        assert ["Explanation: " + replay()] == row["expect_output"]
        assert events == ["call", "assert"] * 2
    else:
        replay()
        assert row["expect_assert"] == "pass" and events == ["call", "assert"]


def test_gate_cannot_be_bypassed():
    args = {"model": "llm", "input": "question"}
    with pytest.raises(AssertionAbort):
        check_replay("<model>", args, lambda *_: pytest.fail("ungated call"))
    with pytest.raises(AssertionAbort):
        check_replay("<model>", args, lambda *_: "answer", assertion=lambda *_: "false")
    with pytest.raises(ValueError, match="determinism"):
        check_replay("<model>", args, lambda *_: "answer", expect_deterministic=True)


def test_replay_mismatch_including_zero_seed():
    outputs = iter(["one", "two"])
    with pytest.raises(ValueError, match="replay mismatch"):
        check_replay("<model>", {"model": "llm", "input": "q", "seed": 0},
                     lambda *_: next(outputs), assertion=lambda *_: True, expect_deterministic=True)
    vectors = iter([[1.0], [2.0]])
    with pytest.raises(ValueError, match="replay mismatch"):
        check_replay("<embed>", {"model": "gemma2", "input": "q", "cache": False},
                     lambda *_: next(vectors))


@pytest.mark.parametrize("bad", ["claim", [True], [], [math.nan], [math.inf], [0], [1, 2]])
def test_cosine_rejects_invalid_operands(bad):
    with pytest.raises(ValueError):
        cosine([1], bad)


def test_boundary_type_and_domain_errors():
    with pytest.raises(ValueError):
        require_type([1.0], "string")
    with pytest.raises(ValueError):
        check_replay("<model>", {"model": "llm", "input": "q"}, lambda *_: [1.0],
                     assertion=lambda *_: pytest.fail("invalid type reached gate"))
    for tag, args in [
        ("<embed>", {"model": "llm"}),
        ("<embed>", {"model": "gemma2", "cache": 1}),
        ("<model>", {"model": "llm", "seed": True}),
        ("<model>", {"model": "llm", "seed": float("inf")}),
        ("<model>", {"model": "llm", "cache": False}),
    ]:
        with pytest.raises(ValueError):
            lower_replay(tag, {"input": "q", **args})


def test_rest_catalog():
    routes = [json.loads(line)["@route"] for line in
              (ROOT / "routes.jsonl").read_text(encoding="utf8").splitlines()]
    assert len(routes) == len({r["id"] for r in routes}) == 22
    assert len({(r["method"], r["path"]) for r in routes}) == 22
    assert {r["method"] for r in routes} == {"LIST", "GET", "POST", "PUT", "DELETE"}
    grammar = GRAMMAR.read_text(encoding="utf8")
    for r in routes:
        assert r["path"].startswith("/")
        assert all(json.dumps(t) in grammar for t in r["sig"].values())
    assert '"methods"' in grammar and "path_part" in grammar
